from models import InteractionLog
from database import SessionLocal

async def log_interaction(document_text: str, query: str, answer: str):
    async with SessionLocal() as session:
        log_entry = InteractionLog(
            document_text=document_text,
            query=query,
            answer=answer,
        )
        session.add(log_entry)
        await session.commit()