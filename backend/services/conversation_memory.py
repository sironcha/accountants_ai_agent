import logging
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_

from models import ConversationSession, ConversationMessage, UserProfile
from agent_config import AgentConfig
from database import get_db

logger = logging.getLogger(__name__)

class ConversationMemoryService:
    """Service for managing conversation memory and context."""
    
    def __init__(self):
        self.max_history = AgentConfig.AGENT_MAX_CONVERSATION_HISTORY
    
    def create_session(self, db: Session, user_id: str, title: Optional[str] = None) -> ConversationSession:
        """
        Create a new conversation session.
        
        Args:
            db: Database session
            user_id: User identifier
            title: Optional session title
            
        Returns:
            New conversation session
        """
        session_id = str(uuid.uuid4())
        
        # Auto-generate title if not provided
        if not title:
            title = f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        session = ConversationSession(
            session_id=session_id,
            user_id=user_id,
            title=title
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        logger.info(f"Created new conversation session: {session_id} for user: {user_id}")
        return session
    
    def get_active_session(self, db: Session, user_id: str) -> Optional[ConversationSession]:
        """
        Get the most recent active session for a user.
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            Active conversation session or None
        """
        cutoff_time = datetime.now() - timedelta(hours=self.max_history)
        
        session = db.query(ConversationSession).filter(
            and_(
                ConversationSession.user_id == user_id,
                ConversationSession.is_active == True,
                ConversationSession.updated_at >= cutoff_time
            )
        ).order_by(desc(ConversationSession.updated_at)).first()
        
        return session
    
    def add_message(self, db: Session, session_id: int, role: str, content: str, 
                   context_used: Optional[Dict] = None, cache_hit: bool = False, 
                   cache_similarity: Optional[float] = None) -> ConversationMessage:
        """
        Add a message to a conversation session.
        
        Args:
            db: Database session
            session_id: Session ID
            role: Message role ('user' or 'assistant')
            content: Message content
            context_used: Optional context documents used
            cache_hit: Whether response came from cache
            cache_similarity: Cache similarity score
            
        Returns:
            Created message
        """
        # Get the next message order
        last_message = db.query(ConversationMessage).filter(
            ConversationMessage.session_id == session_id
        ).order_by(desc(ConversationMessage.message_order)).first()
        
        message_order = (last_message.message_order + 1) if last_message else 1
        
        message = ConversationMessage(
            session_id=session_id,
            role=role,
            content=content,
            message_order=message_order,
            context_used=json.dumps(context_used) if context_used else None,
            cache_hit=cache_hit,
            cache_similarity=cache_similarity
        )
        
        db.add(message)
        
        # Update session timestamp
        session = db.query(ConversationSession).filter(ConversationSession.id == session_id).first()
        if session:
            session.updated_at = datetime.now()
        
        db.commit()
        db.refresh(message)
        
        logger.info(f"Added {role} message to session {session_id}")
        return message
    
    def get_conversation_context(self, db: Session, session_id: int) -> List[Dict]:
        """
        Get recent conversation context for agentic responses.
        
        Args:
            db: Database session
            session_id: Session ID
            
        Returns:
            List of recent messages with metadata
        """
        messages = db.query(ConversationMessage).filter(
            ConversationMessage.session_id == session_id
        ).order_by(desc(ConversationMessage.message_order)).limit(self.max_history).all()
        
        # Reverse to get chronological order
        messages.reverse()
        
        context = []
        for msg in messages:
            context.append({
                'role': msg.role,
                'content': msg.content,
                'timestamp': msg.timestamp.isoformat(),
                'context_used': json.loads(msg.context_used) if msg.context_used else None,
                'cache_hit': msg.cache_hit,
                'cache_similarity': msg.cache_similarity
            })
        
        return context
    
    def get_user_profile(self, db: Session, user_id: str) -> Optional[UserProfile]:
        """
        Get user profile for personalized responses.
        
        Args:
            db: Database session
            user_id: User identifier
            
        Returns:
            User profile or None
        """
        return db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    def create_or_update_user_profile(self, db: Session, user_id: str, **kwargs) -> UserProfile:
        """
        Create or update user profile.
        
        Args:
            db: Database session
            user_id: User identifier
            **kwargs: Profile fields to update
            
        Returns:
            User profile
        """
        profile = self.get_user_profile(db, user_id)
        
        if profile:
            # Update existing profile
            for key, value in kwargs.items():
                if hasattr(profile, key):
                    setattr(profile, key, value)
            profile.updated_at = datetime.now()
        else:
            # Create new profile
            profile = UserProfile(user_id=user_id, **kwargs)
            db.add(profile)
        
        db.commit()
        db.refresh(profile)
        return profile
    
    def get_conversation_summary(self, db: Session, session_id: int) -> Dict:
        """
        Get conversation summary for context.
        
        Args:
            db: Database session
            session_id: Session ID
            
        Returns:
            Conversation summary
        """
        session = db.query(ConversationSession).filter(ConversationSession.id == session_id).first()
        if not session:
            return {}
        
        messages = db.query(ConversationMessage).filter(
            ConversationMessage.session_id == session_id
        ).order_by(ConversationMessage.message_order).all()
        
        # Extract key topics and themes
        user_messages = [msg.content for msg in messages if msg.role == 'user']
        
        summary = {
            'session_id': session.session_id,
            'title': session.title,
            'created_at': session.created_at.isoformat(),
            'message_count': len(messages),
            'user_message_count': len(user_messages),
            'topics': self._extract_topics(user_messages),
            'last_activity': session.updated_at.isoformat()
        }
        
        return summary
    
    def _extract_topics(self, messages: List[str]) -> List[str]:
        """
        Extract key topics from conversation messages.
        
        Args:
            messages: List of user messages
            
        Returns:
            List of identified topics
        """
        topics = []
        keywords = {
            'tax': ['tax', 'deduction', 'credit', 'filing', 'irs', 'return'],
            'business': ['business', 'llc', 'corporation', 'partnership', 's-corp'],
            'accounting': ['accounting', 'bookkeeping', 'financial', 'balance sheet', 'income statement'],
            'compliance': ['compliance', 'regulation', 'requirement', 'deadline', 'filing'],
            'planning': ['planning', 'strategy', 'optimization', 'minimize', 'maximize']
        }
        
        all_text = ' '.join(messages).lower()
        
        for topic, words in keywords.items():
            if any(word in all_text for word in words):
                topics.append(topic)
        
        return topics
    
    def close_session(self, db: Session, session_id: int) -> bool:
        """
        Close a conversation session.
        
        Args:
            db: Database session
            session_id: Session ID
            
        Returns:
            True if successful
        """
        session = db.query(ConversationSession).filter(ConversationSession.id == session_id).first()
        if session:
            session.is_active = False
            session.updated_at = datetime.now()
            db.commit()
            logger.info(f"Closed conversation session: {session_id}")
            return True
        return False
    
    def get_user_conversation_history(self, db: Session, user_id: str, limit: int = 10) -> List[Dict]:
        """
        Get user's conversation history.
        
        Args:
            db: Database session
            user_id: User identifier
            limit: Maximum number of sessions to return
            
        Returns:
            List of conversation summaries
        """
        sessions = db.query(ConversationSession).filter(
            ConversationSession.user_id == user_id
        ).order_by(desc(ConversationSession.updated_at)).limit(limit).all()
        
        history = []
        for session in sessions:
            summary = self.get_conversation_summary(db, session.id)
            history.append(summary)
        
        return history 