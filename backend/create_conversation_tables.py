#!/usr/bin/env python3
"""
Script to create conversation memory tables in the database.
Run this after the initial database setup to add conversation memory functionality.
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import Base, ConversationSession, ConversationMessage, UserProfile

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_conversation_tables():
    """Create conversation memory tables in the database."""
    
    # Database connection
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/accountants_ai")
    
    try:
        # Create engine
        engine = create_engine(database_url)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful")
        
        # Create tables
        print("Creating conversation memory tables...")
        Base.metadata.create_all(bind=engine, tables=[
            ConversationSession.__table__,
            ConversationMessage.__table__,
            UserProfile.__table__
        ])
        
        print("✅ Conversation memory tables created successfully!")
        
        # Verify tables were created
        with engine.connect() as conn:
            # Check if tables exist
            tables = ["conversation_sessions", "conversation_messages", "user_profiles"]
            for table in tables:
                result = conn.execute(text(f"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table}')"))
                exists = result.scalar()
                if exists:
                    print(f"✅ Table '{table}' exists")
                else:
                    print(f"❌ Table '{table}' not found")
        
        # Create indexes for better performance
        print("Creating indexes for better performance...")
        with engine.connect() as conn:
            # Indexes for conversation sessions
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_conversation_sessions_user_id 
                ON conversation_sessions(user_id)
            """))
            
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_conversation_sessions_updated_at 
                ON conversation_sessions(updated_at)
            """))
            
            # Indexes for conversation messages
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_conversation_messages_session_id 
                ON conversation_messages(session_id)
            """))
            
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_conversation_messages_message_order 
                ON conversation_messages(session_id, message_order)
            """))
            
            # Indexes for user profiles
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_user_profiles_user_id 
                ON user_profiles(user_id)
            """))
            
            conn.commit()
            print("✅ Indexes created successfully!")
        
        print("\n🎉 Conversation memory setup completed!")
        print("\nTables created:")
        print("- conversation_sessions: Track conversation sessions")
        print("- conversation_messages: Store individual messages")
        print("- user_profiles: Store user profile information")
        
        print("\nFeatures enabled:")
        print("- Conversation memory and context")
        print("- User profile management")
        print("- Session management")
        print("- Agentic responses with conversation history")
        
    except Exception as e:
        print(f"❌ Error creating conversation tables: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 Setting up Conversation Memory Tables")
    print("=" * 50)
    create_conversation_tables() 