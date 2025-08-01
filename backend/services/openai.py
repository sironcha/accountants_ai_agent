import logging
import time
import asyncio
from typing import Dict, Any, Optional, List
from openai import OpenAI
from openai import APIError, RateLimitError, APITimeoutError
from agent_config import AgentConfig
from services.prompt_engineering import PromptEngineeringService

logger = logging.getLogger(__name__)

class OpenAIService:
    def __init__(self, rag_service=None):
        if not AgentConfig.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=AgentConfig.OPENAI_API_KEY)
        self.config = AgentConfig()
        self.prompt_engineer = PromptEngineeringService()
        self.rag_service = rag_service
        
        # Load environment configuration
        env_config = self.config.get_environment_config()
        self.default_model = env_config["model"]
        self.default_temperature = env_config["temperature"]
        self.default_max_tokens = env_config["max_tokens"]
        
        # Set retry configuration from config
        self.max_retries = AgentConfig.AGENT_MAX_RETRIES
        self.retry_delay = AgentConfig.AGENT_RETRY_DELAY
    
    async def generate_response(
        self, 
        prompt: str, 
        model: str = "gpt-4",
        temperature: float = 0.7,
        max_tokens: int = 500,
        system_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a response from OpenAI with retry logic and error handling.
        
        Returns:
            Dict containing:
            - success: bool
            - response_text: str (if successful)
            - model_used: str
            - latency: int (milliseconds)
            - error: str (if failed)
        """
        start_time = time.time()
        
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Attempting OpenAI API call (attempt {attempt + 1}/{self.max_retries})")
                
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=30  # 30 second timeout
                )
                
                latency = int((time.time() - start_time) * 1000)  # Convert to milliseconds
                
                result = {
                    "success": True,
                    "response_text": response.choices[0].message.content.strip(),
                    "model_used": model,
                    "latency": latency,
                    "error": None
                }
                
                logger.info(f"OpenAI API call successful. Latency: {latency}ms")
                return result
                
            except RateLimitError as e:
                logger.warning(f"Rate limit hit (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                else:
                    return {
                        "success": False,
                        "response_text": None,
                        "model_used": model,
                        "latency": int((time.time() - start_time) * 1000),
                        "error": f"Rate limit exceeded after {self.max_retries} attempts"
                    }
                    
            except APITimeoutError as e:
                logger.warning(f"API timeout (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    return {
                        "success": False,
                        "response_text": None,
                        "model_used": model,
                        "latency": int((time.time() - start_time) * 1000),
                        "error": f"API timeout after {self.max_retries} attempts"
                    }
                    
            except APIError as e:
                logger.error(f"OpenAI API error (attempt {attempt + 1}): {e}")
                return {
                    "success": False,
                    "response_text": None,
                    "model_used": model,
                    "latency": int((time.time() - start_time) * 1000),
                    "error": f"OpenAI API error: {str(e)}"
                }
                
            except Exception as e:
                logger.error(f"Unexpected error (attempt {attempt + 1}): {e}")
                return {
                    "success": False,
                    "response_text": None,
                    "model_used": model,
                    "latency": int((time.time() - start_time) * 1000),
                    "error": f"Unexpected error: {str(e)}"
                }
    
    def _build_context_aware_system_message(self, context_info: Dict[str, Any]) -> str:
        """
        Build a concise system message that includes essential context.
        
        Args:
            context_info: Dictionary containing conversation history, user profile, and session info
            
        Returns:
            Concise system message
        """
        # Start with a concise base message
        base_message = "You are an AI Accountant and Tax Advisor. Provide clear, accurate guidance on accounting and tax matters. Use conversation history for context and personalize based on user profile."

        # Add essential user profile context only
        user_profile = context_info.get("user_profile")
        if user_profile:
            profile_parts = []
            if user_profile.get("business_type"):
                profile_parts.append(f"Business: {user_profile['business_type']}")
            if user_profile.get("state"):
                profile_parts.append(f"State: {user_profile['state']}")
            
            if profile_parts:
                base_message += f" User context: {', '.join(profile_parts)}."

        return base_message

    def _build_context_aware_messages(self, prompt: str, context_info: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Build messages array with conversation context for OpenAI API.
        
        Args:
            prompt: Current user prompt
            context_info: Context information including conversation history
            
        Returns:
            List of message dictionaries for OpenAI API
        """
        messages = []
        
        # Add system message
        system_message = self._build_context_aware_system_message(context_info)
        messages.append({"role": "system", "content": system_message})
        
        # Add conversation history (limited to recent messages)
        conversation_history = context_info.get("conversation_history", [])
        for msg in conversation_history[-3:]:  # Last 3 messages to reduce token usage
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Add current prompt
        messages.append({"role": "user", "content": prompt})
        
        return messages

    async def generate_response_with_context(
        self, 
        prompt: str, 
        context_info: Dict[str, Any],
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """
        Generate a context-aware response using conversation history and user profile.
        
        Args:
            prompt: Current user prompt
            context_info: Dictionary containing conversation history, user profile, and session info
            model: OpenAI model to use
            temperature: Response creativity (0.0-1.0)
            max_tokens: Maximum response length
            
        Returns:
            Response dictionary with context information
        """
        start_time = time.time()
        
        messages = self._build_context_aware_messages(prompt, context_info)
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Attempting context-aware OpenAI API call (attempt {attempt + 1}/{self.max_retries})")
                
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=30  # 30 second timeout
                )
                
                latency = int((time.time() - start_time) * 1000)
                
                result = {
                    "success": True,
                    "response_text": response.choices[0].message.content.strip(),
                    "model_used": model,
                    "latency": latency,
                    "error": None,
                    "context_used": len(context_info.get("conversation_history", [])),
                    "has_user_profile": bool(context_info.get("user_profile"))
                }
                
                logger.info(f"Context-aware OpenAI API call successful. Latency: {latency}ms")
                return result
                
            except Exception as e:
                logger.error(f"Error in context-aware generation (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                    continue
                else:
                    return {
                        "success": False,
                        "response_text": None,
                        "model_used": model,
                        "latency": int((time.time() - start_time) * 1000),
                        "error": f"Context-aware generation failed: {str(e)}"
                    }

    async def generate_accounting_response_with_context(self, prompt: str, context_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a context-aware accounting response with RAG context.
        
        Args:
            prompt: User query
            context_info: Conversation context and user profile information
            
        Returns:
            Response with context information
        """
        # Get relevant context from RAG service if available
        context = ""
        context_documents = []
        if self.rag_service:
            relevant_docs = self.rag_service.search(prompt, top_k=3, similarity_threshold=0.3)
            if relevant_docs:
                context_parts = []
                for i, doc in enumerate(relevant_docs, 1):
                    context_parts.append(f"Document {i} (Similarity: {doc['similarity_score']:.2f}):\n{doc['text']}")
                    context_documents.append({
                        "text": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                        "similarity_score": doc["similarity_score"],
                        "metadata": doc.get("metadata", {})
                    })
                context = "\n\n".join(context_parts)
        
        # Add RAG context to the prompt if available
        if context:
            enhanced_prompt = f"""Additional relevant information from documents:
{context}

User Question: {prompt}

Please provide a comprehensive answer based on the document context, conversation history, and your knowledge of accounting principles."""
        else:
            enhanced_prompt = prompt
        
        # Generate context-aware response
        result = await self.generate_response_with_context(
            prompt=enhanced_prompt,
            context_info=context_info,
            model="gpt-4",
            temperature=0.3,
            max_tokens=1200
        )
        
        # Add RAG context information
        if context_documents:
            result["context_documents"] = context_documents
            result["context_used"] = len(context_documents)
        
        return result

    async def generate_rag_response_with_context(self, prompt: str, context_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a context-aware response using RAG with conversation memory.
        
        Args:
            prompt: User query
            context_info: Conversation context and user profile information
            
        Returns:
            Response with context information
        """
        if not self.rag_service:
            return await self.generate_accounting_response_with_context(prompt, context_info)
        
        # Get relevant documents
        relevant_docs = self.rag_service.search(prompt, top_k=3, similarity_threshold=0.3)
        
        if not relevant_docs:
            return await self.generate_accounting_response_with_context(prompt, context_info)
        
        # Build context from relevant documents
        context_parts = []
        context_documents = []
        for i, doc in enumerate(relevant_docs, 1):
            context_parts.append(f"Document {i} (Similarity: {doc['similarity_score']:.2f}):\n{doc['text']}")
            context_documents.append({
                "text": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                "similarity_score": doc["similarity_score"],
                "metadata": doc.get("metadata", {})
            })
        
        context = "\n\n".join(context_parts)
        
        enhanced_prompt = f"""Context from relevant documents:
{context}

User Question: {prompt}

Please provide a comprehensive answer based on the document context, conversation history, and your knowledge of accounting principles."""
        
        result = await self.generate_response_with_context(
            prompt=enhanced_prompt,
            context_info=context_info,
            model="gpt-4",
            temperature=0.3,
            max_tokens=1200
        )
        
        # Add context information to the result
        result["context_used"] = len(relevant_docs)
        result["context_documents"] = context_documents
        
        return result

    async def generate_accounting_response(self, prompt: str) -> Dict[str, Any]:
        """
        Generate a response specifically for accounting queries with RAG context.
        """
        # Get relevant context from RAG service if available
        context = ""
        if self.rag_service:
            context = self.rag_service.get_context_for_query(prompt)
        
        system_message = """You are an expert accountant assistant with deep knowledge of:
        - Tax laws and regulations
        - Financial reporting standards (GAAP, IFRS)
        - Auditing procedures
        - Bookkeeping best practices
        - Financial analysis and interpretation
        
        Provide clear, accurate, and professional responses. When appropriate, cite relevant regulations or standards.
        Always recommend consulting with a qualified professional for specific legal or tax advice.
        
        If relevant context is provided, use it to enhance your response with specific information from the documents."""
        
        # Build the prompt with context
        if context:
            enhanced_prompt = f"""Context from relevant documents:
{context}

User Question: {prompt}

Please provide a comprehensive answer based on the context provided and your knowledge of accounting principles."""
        else:
            enhanced_prompt = prompt
        
        return await self.generate_response(
            prompt=enhanced_prompt,
            model="gpt-4",
            temperature=0.3,
            max_tokens=800,
            system_message=system_message
        )
    
    async def generate_rag_response(self, prompt: str, use_context: bool = True) -> Dict[str, Any]:
        """
        Generate a response using RAG (Retrieval-Augmented Generation).
        
        Args:
            prompt: User query
            use_context: Whether to use RAG context
            
        Returns:
            Response with context information
        """
        if not self.rag_service:
            return await self.generate_accounting_response(prompt)
        
        # Get relevant documents
        relevant_docs = self.rag_service.search(prompt, top_k=3, similarity_threshold=0.3)
        
        if not relevant_docs or not use_context:
            return await self.generate_accounting_response(prompt)
        
        # Build context from relevant documents
        context_parts = []
        for i, doc in enumerate(relevant_docs, 1):
            context_parts.append(f"Document {i} (Similarity: {doc['similarity_score']:.2f}):\n{doc['text']}")
        
        context = "\n\n".join(context_parts)
        
        system_message = """You are an expert accountant assistant. Use the provided context from relevant documents to answer the user's question accurately and comprehensively.

Guidelines:
1. Base your response primarily on the provided context
2. If the context doesn't fully answer the question, supplement with your knowledge
3. Cite specific parts of the documents when relevant
4. Be clear about what information comes from the documents vs. your general knowledge
5. If the context is not relevant to the question, say so and provide a general answer"""
        
        enhanced_prompt = f"""Context from relevant documents:
{context}

User Question: {prompt}

Please provide a comprehensive answer based on the context provided."""
        
        result = await self.generate_response(
            prompt=enhanced_prompt,
            model="gpt-4",
            temperature=0.3,
            max_tokens=1000,
            system_message=system_message
        )
        
        # Add context information to the result
        result["context_used"] = len(relevant_docs)
        result["context_documents"] = [
            {
                "text": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                "similarity_score": doc["similarity_score"],
                "metadata": doc["metadata"]
            }
            for doc in relevant_docs
        ]
        
        return result 
    
    async def generate_fine_tuned_response(
        self,
        prompt: str,
        context_info: Dict[str, Any],
        response_type: str = None,
        custom_parameters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate a fine-tuned response using advanced prompt engineering and parameter optimization.
        
        Args:
            prompt: User query
            context_info: Conversation context and user profile
            response_type: Specific response type for fine-tuning
            custom_parameters: Override default parameters
            
        Returns:
            Fine-tuned response with metadata
        """
        start_time = time.time()
        
        # Build enhanced prompt using prompt engineering service
        enhanced_prompt_data = self.prompt_engineer.build_enhanced_prompt(
            query=prompt,
            conversation_history=context_info.get("conversation_history", []),
            user_profile=context_info.get("user_profile"),
            document_context=context_info.get("document_context"),
            response_type=response_type
        )
        
        # Get fine-tuning parameters
        if custom_parameters:
            params = custom_parameters
        else:
            params = self.prompt_engineer.get_fine_tuning_parameters(
                enhanced_prompt_data["response_type"]
            )
        
        # Add context enhancements
        enhanced_prompt = enhanced_prompt_data["prompt"]
        enhanced_prompt = self.prompt_engineer.add_context_enhancements(
            enhanced_prompt, "time_sensitive", True
        )
        
        # Optimize prompt for performance
        enhanced_prompt = self.prompt_engineer.optimize_for_performance(enhanced_prompt)
        
        # Generate response with fine-tuned parameters
        result = await self.generate_response(
            prompt=enhanced_prompt,
            model=self.default_model,
            temperature=params.get("temperature", self.default_temperature),
            max_tokens=params.get("max_tokens", self.default_max_tokens),
            system_message=enhanced_prompt_data.get("system_message")
        )
        
        # Add fine-tuning metadata
        if result["success"]:
            result["fine_tuning_metadata"] = {
                "response_type": enhanced_prompt_data["response_type"],
                "template_used": enhanced_prompt_data["template_used"],
                "parameters_used": params,
                "prompt_optimization": True,
                "context_enhancements": ["time_sensitive"]
            }
        
        return result 