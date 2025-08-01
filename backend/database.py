import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from agent_config import AgentConfig

logger = logging.getLogger(__name__)

DATABASE_URL = AgentConfig.get_database_url()

# Log connection info without exposing password
safe_url = DATABASE_URL.replace("://", "://***:***@") if "://" in DATABASE_URL else DATABASE_URL
logger.info(f"Connecting to database: {safe_url}")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
