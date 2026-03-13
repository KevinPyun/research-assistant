"""FastAPI application: Multi-Agent Research Assistant."""

import json
import uuid
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.database.db import init_db, get_db
from backend.database.models import User, QALog, Feedback, AgentConversation, UserPersona
from backend.auth.auth import (
    hash_password, verify_password, create_access_token, get_current_user
)
from backend.agents.kevin import KevinAgent
from backend.websocket.handler import manager
from backend.persona.builder import update_persona, get_persona_context


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="Research Assistant", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic Schemas ──

class UserCreate(BaseModel):
    username: str
    password: str
    display_name: str = ""

class ChatRequest(BaseModel):
    question: str
    session_id: str = ""

class FeedbackCreate(BaseModel):
    qa_log_id: int
    rating: int
    comment: str = ""
    selected_research_question: str = ""


# ── Auth Endpoints ──

@app.post("/api/auth/register")
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.username == data.username))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Username already exists")

    user = User(
        username=data.username,
        hashed_password=hash_password(data.password),
        display_name=data.display_name or data.username,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer", "user": {
        "id": user.id, "username": user.username, "display_name": user.display_name
    }}


@app.post("/api/auth/login")
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == form.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Incorrect username or password")

    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer", "user": {
        "id": user.id, "username": user.username, "display_name": user.display_name
    }}


@app.get("/api/auth/me")
async def get_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "username": user.username, "display_name": user.display_name}


# ── Chat Endpoints ──

@app.post("/api/chat")
async def chat(
    req: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session_id = req.session_id or str(uuid.uuid4())

    # Get persona context if available
    persona_ctx = await get_persona_context(user.id, db)

    # Run Kevin Agent in thread pool (blocking CLI calls)
    kevin = KevinAgent()
    loop = asyncio.get_event_loop()

    # Broadcast start event
    await manager.broadcast_all({
        "type": "orchestration_start",
        "session_id": session_id,
        "question": req.question,
        "user": user.display_name,
    })

    response = await loop.run_in_executor(
        None, kevin.query, req.question, persona_ctx
    )

    # Save to database
    qa_log = QALog(
        user_id=user.id,
        session_id=session_id,
        question=req.question,
        answer=response.content,
        agent_conversations=[log for log in kevin.get_all_logs()],
        sources=response.sources,
    )
    db.add(qa_log)

    # Save individual agent conversation entries
    for agent_logs in kevin.get_all_logs():
        for entry in agent_logs.get("log", []):
            conv = AgentConversation(
                session_id=session_id,
                agent_name=entry.get("agent", "unknown"),
                event_type=entry.get("event_type", "unknown"),
                content=entry.get("content", ""),
                metadata_=entry.get("metadata", {}),
            )
            db.add(conv)

    await db.commit()
    await db.refresh(qa_log)

    # Broadcast completion
    await manager.broadcast_all({
        "type": "orchestration_complete",
        "session_id": session_id,
        "qa_log_id": qa_log.id,
    })

    return {
        "id": qa_log.id,
        "session_id": session_id,
        "question": req.question,
        "answer": response.content,
        "sources": response.sources,
        "agent_logs": kevin.get_all_logs(),
    }


# ── Streaming Chat Endpoint (SSE) ──

@app.post("/api/chat/stream")
async def chat_stream(
    req: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session_id = req.session_id or str(uuid.uuid4())
    persona_ctx = await get_persona_context(user.id, db)

    async def event_generator():
        kevin = KevinAgent()
        queue = asyncio.Queue()
        loop = asyncio.get_event_loop()

        def run_stream():
            for evt in kevin.query_stream(req.question, persona_ctx):
                loop.call_soon_threadsafe(queue.put_nowait, evt)
            loop.call_soon_threadsafe(queue.put_nowait, None)  # sentinel

        # Start the blocking generator in a background thread
        loop.run_in_executor(None, run_stream)

        final_answer = ""
        final_sources = []
        final_logs = []

        while True:
            evt = await queue.get()
            if evt is None:
                break

            event_type = evt["event"]
            data = evt["data"]

            if event_type == "done":
                final_answer = data["answer"]
                final_sources = data["sources"]
                final_logs = data["agent_logs"]

            sse_data = json.dumps({"event": event_type, **data}, ensure_ascii=False)
            yield f"data: {sse_data}\n\n"

        # Save to database
        qa_log = QALog(
            user_id=user.id,
            session_id=session_id,
            question=req.question,
            answer=final_answer,
            agent_conversations=final_logs,
            sources=final_sources,
        )
        db.add(qa_log)
        await db.commit()
        await db.refresh(qa_log)

        yield f"data: {json.dumps({'event': 'saved', 'qa_id': qa_log.id})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── History Endpoints ──

@app.get("/api/history")
async def get_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    result = await db.execute(
        select(QALog)
        .where(QALog.user_id == user.id)
        .order_by(QALog.created_at.desc())
        .limit(limit).offset(offset)
    )
    logs = result.scalars().all()
    return [{
        "id": log.id,
        "session_id": log.session_id,
        "question": log.question,
        "answer": log.answer[:500] if log.answer else "",
        "created_at": log.created_at.isoformat() if log.created_at else "",
    } for log in logs]


@app.get("/api/history/{qa_id}")
async def get_qa_detail(
    qa_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(QALog).where(QALog.id == qa_id, QALog.user_id == user.id)
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(404, "QA log not found")

    return {
        "id": log.id,
        "session_id": log.session_id,
        "question": log.question,
        "answer": log.answer,
        "sources": log.sources,
        "agent_conversations": log.agent_conversations,
        "created_at": log.created_at.isoformat() if log.created_at else "",
    }


# ── Feedback Endpoints ──

@app.post("/api/feedback")
async def submit_feedback(
    data: FeedbackCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    feedback = Feedback(
        user_id=user.id,
        qa_log_id=data.qa_log_id,
        rating=data.rating,
        comment=data.comment,
        selected_research_question=data.selected_research_question,
    )
    db.add(feedback)
    await db.commit()

    # Trigger persona update in background
    asyncio.create_task(_update_persona_bg(user.id))

    return {"status": "ok", "id": feedback.id}


async def _update_persona_bg(user_id: int):
    from backend.database.db import async_session
    async with async_session() as db:
        try:
            await update_persona(user_id, db)
        except Exception:
            pass


# ── Agent Log Endpoints ──

@app.get("/api/agent-logs/{session_id}")
async def get_agent_logs(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(AgentConversation)
        .where(AgentConversation.session_id == session_id)
        .order_by(AgentConversation.created_at)
    )
    logs = result.scalars().all()
    return [{
        "id": log.id,
        "agent_name": log.agent_name,
        "event_type": log.event_type,
        "content": log.content,
        "metadata": log.metadata_,
        "created_at": log.created_at.isoformat() if log.created_at else "",
    } for log in logs]


# ── WebSocket ──

@app.websocket("/ws/agent-conversation")
async def websocket_endpoint(websocket: WebSocket):
    session_id = websocket.query_params.get("session_id", "dashboard")
    await manager.connect(websocket, session_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Client can send ping/pong or session subscriptions
    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)


# ── Health ──

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


# ── Serve Frontend Static Files ──

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"

if FRONTEND_DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="static")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve the React SPA for all non-API routes."""
        file_path = FRONTEND_DIST / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")
