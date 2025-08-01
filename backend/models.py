from sqlalchemy import Column, Integer, String, Text, DateTime, func, ForeignKey, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Prompt(Base):
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    user = Column(String, default="anonymous")
    
    # Relationship to responses
    responses = relationship("Response", back_populates="prompt")

class Response(Base):
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, index=True)
    prompt_id = Column(Integer, ForeignKey("prompts.id"), nullable=False)
    response_text = Column(Text, nullable=False)
    model_used = Column(String, nullable=False)
    latency = Column(Integer)  # in milliseconds
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship to prompt
    prompt = relationship("Prompt", back_populates="responses")

class ConversationSession(Base):
    """Track conversation sessions for context memory"""
    __tablename__ = "conversation_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=True)  # Auto-generated conversation title
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    messages = relationship("ConversationMessage", back_populates="session", cascade="all, delete-orphan")

class ConversationMessage(Base):
    """Individual messages within a conversation"""
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("conversation_sessions.id"), nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    message_order = Column(Integer, nullable=False)  # Order within conversation
    
    # Optional metadata
    context_used = Column(Text, nullable=True)  # JSON string of context documents used
    cache_hit = Column(Boolean, default=False)
    cache_similarity = Column(Float, nullable=True)
    
    # Relationships
    session = relationship("ConversationSession", back_populates="messages")

class UserProfile(Base):
    """User profiles for personalized responses"""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    business_type = Column(String, nullable=True)  # 'individual', 'llc', 's-corp', etc.
    industry = Column(String, nullable=True)
    state = Column(String, nullable=True)
    preferences = Column(Text, nullable=True)  # JSON string of user preferences
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# Keep the old model for backward compatibility
class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_text = Column(Text)
    query = Column(String)
    answer = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())