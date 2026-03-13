from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100))
    role = Column(String(20), default="researcher")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    qa_logs = relationship("QALog", back_populates="user")
    feedbacks = relationship("Feedback", back_populates="user")
    persona = relationship("UserPersona", back_populates="user", uselist=False)


class QALog(Base):
    __tablename__ = "qa_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(36), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text)
    agent_conversations = Column(JSON)
    sources = Column(JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="qa_logs")
    feedbacks = relationship("Feedback", back_populates="qa_log")


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    qa_log_id = Column(Integer, ForeignKey("qa_logs.id"), nullable=False)
    rating = Column(Integer)  # 1=dislike, 2=neutral, 3=like
    comment = Column(Text)
    selected_research_question = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="feedbacks")
    qa_log = relationship("QALog", back_populates="feedbacks")


class AgentConversation(Base):
    __tablename__ = "agent_conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), nullable=False)
    agent_name = Column(String(50), nullable=False)
    event_type = Column(String(30), nullable=False)  # query, retrieval, response, synthesis
    content = Column(Text)
    metadata_ = Column("metadata", JSON)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class UserPersona(Base):
    __tablename__ = "user_personas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    topic_interests = Column(JSON, default=list)
    preferred_theories = Column(JSON, default=list)
    preferred_methods = Column(JSON, default=list)
    interaction_count = Column(Integer, default=0)
    summary = Column(Text, default="")
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="persona")
