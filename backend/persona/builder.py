"""User persona builder based on feedback patterns."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.models import Feedback, QALog, UserPersona
from backend.agents.base import call_claude


async def update_persona(user_id: int, db: AsyncSession):
    """Analyze recent feedback to update user persona."""
    # Get recent positive feedback
    result = await db.execute(
        select(Feedback, QALog)
        .join(QALog, Feedback.qa_log_id == QALog.id)
        .where(Feedback.user_id == user_id, Feedback.rating >= 3)
        .order_by(Feedback.created_at.desc())
        .limit(20)
    )
    rows = result.all()

    if len(rows) < 3:
        return  # Not enough data

    liked_questions = [row.QALog.question for row in rows]
    liked_answers = [row.QALog.answer[:500] for row in rows if row.QALog.answer]
    comments = [row.Feedback.comment for row in rows if row.Feedback.comment]
    selected_rqs = [row.Feedback.selected_research_question for row in rows
                    if row.Feedback.selected_research_question]

    analysis_prompt = f"""Analyze the following researcher's interaction patterns and create a brief profile.

QUESTIONS THEY LIKED:
{chr(10).join(f'- {q}' for q in liked_questions[:10])}

SELECTED RESEARCH QUESTIONS:
{chr(10).join(f'- {rq}' for rq in selected_rqs[:5])}

COMMENTS:
{chr(10).join(f'- {c}' for c in comments[:5])}

Create a JSON object with:
- "topic_interests": list of 3-5 key research topics
- "preferred_theories": list of theoretical frameworks they favor
- "preferred_methods": list of methodological approaches they prefer
- "summary": 2-3 sentence profile of this researcher's focus and style

Return ONLY the JSON, no markdown."""

    response = call_claude(analysis_prompt)

    try:
        import json
        profile = json.loads(response)
    except (json.JSONDecodeError, ValueError):
        return

    # Update or create persona
    persona_result = await db.execute(
        select(UserPersona).where(UserPersona.user_id == user_id)
    )
    persona = persona_result.scalar_one_or_none()

    if persona is None:
        persona = UserPersona(user_id=user_id)
        db.add(persona)

    persona.topic_interests = profile.get("topic_interests", [])
    persona.preferred_theories = profile.get("preferred_theories", [])
    persona.preferred_methods = profile.get("preferred_methods", [])
    persona.summary = profile.get("summary", "")
    persona.interaction_count = len(rows)

    await db.commit()


async def get_persona_context(user_id: int, db: AsyncSession) -> str:
    """Get persona context string to inject into agent prompts."""
    result = await db.execute(
        select(UserPersona).where(UserPersona.user_id == user_id)
    )
    persona = result.scalar_one_or_none()

    if not persona or not persona.summary:
        return ""

    return (
        f"[User Profile] {persona.summary} "
        f"Topics of interest: {', '.join(persona.topic_interests or [])}. "
        f"Preferred theories: {', '.join(persona.preferred_theories or [])}."
    )
