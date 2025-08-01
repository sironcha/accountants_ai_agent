from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import json

from database import get_db
from models import Prompt, Response, ConversationSession
from services.openai import OpenAIService
from services.rag import RAGService
from services.cache_service import CacheService
from services.conversation_memory import ConversationMemoryService

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
rag_service = RAGService()
openai_service = OpenAIService(rag_service=rag_service)
cache_service = CacheService()
conversation_memory = ConversationMemoryService()

class AIRequest(BaseModel):
    prompt: str
    user: Optional[str] = "anonymous"
    use_rag: Optional[bool] = True
    use_cache: Optional[bool] = True
    session_id: Optional[str] = None  # For conversation continuity

class AIResponse(BaseModel):
    response: str
    model_used: str
    latency: int
    success: bool
    context_used: Optional[int] = 0
    context_documents: Optional[List[dict]] = []
    cache_hit: Optional[bool] = False
    cache_similarity: Optional[float] = None
    original_question: Optional[str] = None
    session_id: Optional[str] = None
    conversation_context: Optional[List[dict]] = []

class QueryHistoryResponse(BaseModel):
    id: int
    prompt: str
    response: str
    model_used: str
    latency: int
    timestamp: str
    user: str

class ConversationSessionResponse(BaseModel):
    session_id: str
    title: str
    created_at: str
    message_count: int
    topics: List[str]
    last_activity: str

class UserProfileRequest(BaseModel):
    name: Optional[str] = None
    business_type: Optional[str] = None
    industry: Optional[str] = None
    state: Optional[str] = None
    preferences: Optional[dict] = None

@router.post("/query", response_model=AIResponse)
async def query_ai(request: AIRequest, db: Session = Depends(get_db)):
    """
    Main endpoint for AI queries with conversation memory and database logging.
    """
    try:
        # Get or create conversation session
        session = None
        if request.session_id:
            # Try to find existing session
            session = db.query(ConversationSession).filter(
                ConversationSession.session_id == request.session_id,
                ConversationSession.is_active == True
            ).first()
        
        if not session:
            # Create new session
            session = conversation_memory.create_session(db, request.user)
        
        # Get conversation context for agentic responses
        conversation_context = conversation_memory.get_conversation_context(db, session.id)
        
        # Get user profile for personalized responses
        user_profile = conversation_memory.get_user_profile(db, request.user)
        
        # Check cache first if enabled
        cached_response = None
        if request.use_cache:
            # Prepare context info for cache lookup
            cache_context_info = {
                "user_profile": {
                    "business_type": user_profile.business_type if user_profile else None,
                    "state": user_profile.state if user_profile else None
                } if user_profile else None,
                "session_info": {
                    "session_id": session.session_id
                } if session else None
            }
            cached_response = cache_service.get_cached_response(request.prompt, cache_context_info)
        
        if cached_response:
            # Return cached response but still log to conversation
            response_text = cached_response["response"]
            conversation_memory.add_message(
                db, session.id, "user", request.prompt,
                cache_hit=False, cache_similarity=None
            )
            conversation_memory.add_message(
                db, session.id, "assistant", response_text,
                cache_hit=True, cache_similarity=cached_response["similarity_score"]
            )
            
            logger.info(f"Returning cached response for prompt ID: {cached_response['prompt_id']}")
            return AIResponse(
                response=response_text,
                model_used=cached_response["model_used"],
                latency=cached_response["latency"],
                success=True,
                cache_hit=True,
                cache_similarity=cached_response["similarity_score"],
                original_question=cached_response["original_question"],
                session_id=session.session_id,
                conversation_context=conversation_context
            )
        
        # Log the prompt to conversation
        conversation_memory.add_message(db, session.id, "user", request.prompt)
        
        # Log the prompt to database
        db_prompt = Prompt(
            text=request.prompt,
            user=request.user
        )
        db.add(db_prompt)
        db.commit()
        db.refresh(db_prompt)
        
        # Prepare context for agentic response
        context_info = {
            "conversation_history": conversation_context,
            "user_profile": {
                "business_type": user_profile.business_type if user_profile else None,
                "industry": user_profile.industry if user_profile else None,
                "state": user_profile.state if user_profile else None
            } if user_profile else None,
            "session_info": {
                "session_id": session.session_id,
                "title": session.title,
                "message_count": len(conversation_context)
            }
        }
        
        # Generate AI response with RAG if enabled
        if request.use_rag:
            result = await openai_service.generate_rag_response_with_context(
                request.prompt, context_info
            )
        else:
            result = await openai_service.generate_accounting_response_with_context(
                request.prompt, context_info
            )
        
        # Log the response to conversation
        conversation_memory.add_message(
            db, session.id, "assistant", result["response_text"] if result["success"] else result["error"],
            context_used=result.get("context_documents"),
            cache_hit=False
        )
        
        # Log the response to database
        db_response = Response(
            prompt_id=db_prompt.id,
            response_text=result["response_text"] if result["success"] else result["error"],
            model_used=result["model_used"],
            latency=result["latency"]
        )
        db.add(db_response)
        db.commit()
        
        if result["success"]:
            logger.info(f"Query processed successfully. Prompt ID: {db_prompt.id}, Session: {session.session_id}")
            
            # Cache the successful response
            if request.use_cache:
                cache_response = {
                    "response": result["response_text"],
                    "model_used": result["model_used"],
                    "latency": result["latency"],
                    "prompt_id": db_prompt.id,
                    "similarity_score": 1.0,  # Exact match
                    "original_question": request.prompt,
                    "context_used": result.get("context_used", 0),
                    "context_documents": result.get("context_documents", [])
                }
                # Prepare context info for cache storage
                cache_context_info = {
                    "user_profile": {
                        "business_type": user_profile.business_type if user_profile else None,
                        "state": user_profile.state if user_profile else None
                    } if user_profile else None,
                    "session_info": {
                        "session_id": session.session_id
                    } if session else None
                }
                cache_service.set_cached_response(request.prompt, cache_response, cache_context_info)
            
            return AIResponse(
                response=result["response_text"],
                model_used=result["model_used"],
                latency=result["latency"],
                success=True,
                context_used=result.get("context_used", 0),
                context_documents=result.get("context_documents", []),
                cache_hit=False,
                session_id=session.session_id,
                conversation_context=conversation_context
            )
        else:
            logger.error(f"Query failed. Prompt ID: {db_prompt.id}, Error: {result['error']}")
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversations/{user_id}", response_model=List[ConversationSessionResponse])
async def get_user_conversations(
    user_id: str, 
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get user's conversation history.
    """
    try:
        history = conversation_memory.get_user_conversation_history(db, user_id, limit)
        return history
    except Exception as e:
        logger.error(f"Error fetching conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/{session_id}/context")
async def get_conversation_context(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get conversation context for a specific session.
    """
    try:
        session = db.query(ConversationSession).filter(
            ConversationSession.session_id == session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        context = conversation_memory.get_conversation_context(db, session.id)
        summary = conversation_memory.get_conversation_summary(db, session.id)
        
        return {
            "session": summary,
            "messages": context
        }
    except Exception as e:
        logger.error(f"Error fetching conversation context: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conversation/{session_id}/close")
async def close_conversation(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Close a conversation session.
    """
    try:
        session = db.query(ConversationSession).filter(
            ConversationSession.session_id == session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        success = conversation_memory.close_session(db, session.id)
        return {"success": success, "message": "Session closed successfully"}
    except Exception as e:
        logger.error(f"Error closing conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile/{user_id}")
async def get_user_profile(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Get user profile.
    """
    try:
        profile = conversation_memory.get_user_profile(db, user_id)
        if not profile:
            return {"user_id": user_id, "profile": None}
        
        return {
            "user_id": profile.user_id,
            "name": profile.name,
            "business_type": profile.business_type,
            "industry": profile.industry,
            "state": profile.state,
            "preferences": json.loads(profile.preferences) if profile.preferences else None,
            "created_at": profile.created_at.isoformat(),
            "updated_at": profile.updated_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Error fetching user profile: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/profile/{user_id}")
async def update_user_profile(
    user_id: str,
    profile_data: UserProfileRequest,
    db: Session = Depends(get_db)
):
    """
    Create or update user profile.
    """
    try:
        profile = conversation_memory.create_or_update_user_profile(
            db, user_id, **profile_data.dict(exclude_unset=True)
        )
        
        return {
            "user_id": profile.user_id,
            "name": profile.name,
            "business_type": profile.business_type,
            "industry": profile.industry,
            "state": profile.state,
            "preferences": json.loads(profile.preferences) if profile.preferences else None,
            "created_at": profile.created_at.isoformat(),
            "updated_at": profile.updated_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Error updating user profile: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history", response_model=List[QueryHistoryResponse])
async def get_query_history(
    limit: int = 10, 
    offset: int = 0, 
    db: Session = Depends(get_db)
):
    """
    Get query history with pagination.
    """
    try:
        # Get prompts with their latest responses
        prompts = db.query(Prompt).order_by(Prompt.timestamp.desc()).offset(offset).limit(limit).all()
        
        history = []
        for prompt in prompts:
            # Get the latest response for this prompt
            response = db.query(Response).filter(Response.prompt_id == prompt.id).order_by(Response.timestamp.desc()).first()
            
            if response:
                history.append(QueryHistoryResponse(
                    id=prompt.id,
                    prompt=prompt.text,
                    response=response.response_text,
                    model_used=response.model_used,
                    latency=response.latency,
                    timestamp=prompt.timestamp.isoformat(),
                    user=prompt.user
                ))
        
        return history
        
    except Exception as e:
        logger.error(f"Error fetching query history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cache/stats")
async def get_cache_stats():
    """
    Get cache statistics.
    """
    try:
        stats = cache_service.get_cache_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting cache stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cache/entries")
async def get_cache_entries():
    """
    Get cache entries for debugging.
    """
    try:
        entries = cache_service.get_cache_entries()
        return entries
    except Exception as e:
        logger.error(f"Error getting cache entries: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy", "service": "ai-router"}
