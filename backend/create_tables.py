#!/usr/bin/env python3
"""
Script to create database tables manually
"""
import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from models import Base
from database import engine

def create_database_tables():
    """Create all database tables"""
    
    print("Creating database tables...")
    print("-" * 50)
    
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        
        # Verify tables were created
        with engine.connect() as connection: 
            result = connection.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """))
            tables = [row[0] for row in result.fetchall()]
            print(f"Tables in database: {tables}")
            
            if tables:
                print("✅ Tables verified successfully!")
            else:
                print("⚠️  No tables found in database")
                
        return True
        
    except SQLAlchemyError as e:
        print(f"❌ Error creating tables: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = create_database_tables()
    sys.exit(0 if success else 1)