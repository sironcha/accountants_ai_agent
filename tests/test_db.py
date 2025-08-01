#!/usr/bin/env python3
"""
Test script for database connectivity and operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DATABASE_URL
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

def test_database_connection():
    """Test database connectivity"""
    print("🔍 Testing database connection...")
    
    try:
        if not DATABASE_URL:
            print("❌ DATABASE_URL environment variable is required")
            return False
        
        # Show connection info without exposing password
        safe_url = DATABASE_URL.replace("://", "://***:***@") if "://" in DATABASE_URL else DATABASE_URL
        print(f"Connecting to: {safe_url}")
        
        # Create engine
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ Database connection successful!")
            print(f"   PostgreSQL version: {version}")
            
            # Test basic operations
            result = connection.execute(text("SELECT current_database()"))
            current_db = result.fetchone()[0]
            print(f"   Current database: {current_db}")
            
            result = connection.execute(text("SELECT current_user"))
            current_user = result.fetchone()[0]
            print(f"   Current user: {current_user}")
            
        return True
        
    except OperationalError as e:
        print(f"❌ Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_table_creation():
    """Test table creation and basic operations"""
    print("\n🔍 Testing table operations...")
    
    try:
        if not DATABASE_URL:
            print("❌ DATABASE_URL environment variable is required")
            return False
            
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as connection:
            # Create a test table
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS test_table (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            connection.commit()
            print("✅ Test table created successfully")
            
            # Insert test data
            connection.execute(text("""
                INSERT INTO test_table (name) VALUES ('test_item')
            """))
            connection.commit()
            print("✅ Test data inserted successfully")
            
            # Query test data
            result = connection.execute(text("SELECT * FROM test_table"))
            rows = result.fetchall()
            print(f"✅ Query successful, found {len(rows)} rows")
            
            # Clean up
            connection.execute(text("DROP TABLE test_table"))
            connection.commit()
            print("✅ Test table cleaned up")
            
        return True
        
    except Exception as e:
        print(f"❌ Table operations failed: {e}")
        return False

def main():
    """Run all database tests"""
    print("🚀 Database Connection Test Suite")
    print("=" * 40)
    
    # Test database connection
    connection_success = test_database_connection()
    
    if connection_success:
        # Test table operations
        table_success = test_table_creation()
        
        if table_success:
            print("\n✅ All database tests passed!")
            print("\n📋 Summary:")
            print("   - Database connection working")
            print("   - Table operations working")
            print("   - Ready for application use")
        else:
            print("\n❌ Table operations failed")
    else:
        print("\n❌ Database connection failed. Please check:")
        print("   1. PostgreSQL is running")
        print("   2. Environment variables are set correctly")
        print("   3. Database credentials are valid")

if __name__ == "__main__":
    main() 