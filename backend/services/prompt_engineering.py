"""
Advanced Prompt Engineering Service
Provides sophisticated prompt construction and fine-tuning capabilities
"""

import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class PromptEngineeringService:
    """Service for advanced prompt engineering and fine-tuning"""
    
    def __init__(self):
        self.prompt_templates = self._load_prompt_templates()
        self.response_patterns = self._load_response_patterns()
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load predefined prompt templates"""
        return {
            "accounting_analysis": """
You are an expert accountant analyzing financial documents. 

DOCUMENT CONTEXT:
{document_context}

USER QUERY:
{user_query}

CONVERSATION HISTORY:
{conversation_history}

USER PROFILE:
{user_profile}

INSTRUCTIONS:
1. Analyze the document thoroughly
2. Provide specific, actionable advice
3. Reference relevant accounting principles
4. Consider the user's business context
5. Cite authoritative sources when possible
6. Be concise but comprehensive

RESPONSE FORMAT:
- Summary of key findings
- Specific recommendations
- Relevant regulations/codes
- Next steps or considerations
""",
            
            "tax_planning": """
You are a tax planning specialist with expertise in current tax laws and regulations.

USER QUERY:
{user_query}

BUSINESS CONTEXT:
{user_profile}

CONVERSATION HISTORY:
{conversation_history}

RELEVANT DOCUMENTS:
{document_context}

INSTRUCTIONS:
1. Provide tax planning strategies
2. Reference current tax year (2024/2025)
3. Consider state-specific requirements
4. Highlight potential savings opportunities
5. Recommend professional consultation when needed
6. Include relevant form numbers and deadlines

RESPONSE FORMAT:
- Tax planning recommendations
- Potential savings/benefits
- Required forms and deadlines
- Risk considerations
- Professional consultation advice
""",
            
            "financial_consultation": """
You are a financial consultant providing guidance on business and personal finance matters.

USER QUERY:
{user_query}

CONTEXT:
{conversation_history}

USER PROFILE:
{user_profile}

INSTRUCTIONS:
1. Provide clear, practical advice
2. Consider the user's specific situation
3. Explain complex concepts simply
4. Offer actionable next steps
5. Reference best practices
6. Suggest resources for further learning

RESPONSE FORMAT:
- Direct answer to the question
- Explanation of key concepts
- Practical recommendations
- Additional resources
- Follow-up considerations
"""
        }
    
    def _load_response_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Load response patterns for different query types"""
        return {
            "tax_question": {
                "keywords": ["tax", "deduction", "credit", "filing", "irs", "quarterly"],
                "template": "accounting_analysis",
                "temperature": 0.1,
                "max_tokens": 1200
            },
            "accounting_question": {
                "keywords": ["bookkeeping", "journal", "ledger", "balance sheet", "income statement"],
                "template": "accounting_analysis", 
                "temperature": 0.2,
                "max_tokens": 1000
            },
            "business_setup": {
                "keywords": ["llc", "corporation", "partnership", "sole proprietorship", "ein"],
                "template": "financial_consultation",
                "temperature": 0.3,
                "max_tokens": 800
            },
            "compliance": {
                "keywords": ["compliance", "regulation", "audit", "gaap", "ifrs"],
                "template": "accounting_analysis",
                "temperature": 0.1,
                "max_tokens": 1000
            }
        }
    
    def classify_query(self, query: str) -> str:
        """Classify the type of query for appropriate prompt selection"""
        query_lower = query.lower()
        
        for query_type, pattern in self.response_patterns.items():
            if any(keyword in query_lower for keyword in pattern["keywords"]):
                return query_type
        
        return "general"
    
    def build_enhanced_prompt(
        self,
        query: str,
        conversation_history: List[Dict[str, str]] = None,
        user_profile: Dict[str, Any] = None,
        document_context: str = None,
        response_type: str = None
    ) -> Dict[str, Any]:
        """
        Build an enhanced prompt with context and fine-tuning parameters
        """
        # Classify query if not specified
        if not response_type:
            response_type = self.classify_query(query)
        
        # Get response pattern
        pattern = self.response_patterns.get(response_type, {})
        
        # Select appropriate template
        template_name = pattern.get("template", "financial_consultation")
        template = self.prompt_templates.get(template_name, self.prompt_templates["financial_consultation"])
        
        # Format conversation history
        history_text = ""
        if conversation_history:
            history_parts = []
            for msg in conversation_history[-4:]:  # Last 4 messages
                role = "User" if msg["role"] == "user" else "Assistant"
                history_parts.append(f"{role}: {msg['content']}")
            history_text = "\n".join(history_parts)
        
        # Format user profile
        profile_text = ""
        if user_profile:
            profile_parts = []
            if user_profile.get("business_type"):
                profile_parts.append(f"Business Type: {user_profile['business_type']}")
            if user_profile.get("industry"):
                profile_parts.append(f"Industry: {user_profile['industry']}")
            if user_profile.get("state"):
                profile_parts.append(f"State: {user_profile['state']}")
            profile_text = "\n".join(profile_parts)
        
        # Build the prompt
        prompt = template.format(
            user_query=query,
            conversation_history=history_text or "No previous conversation",
            user_profile=profile_text or "No profile information",
            document_context=document_context or "No document context"
        )
        
        return {
            "prompt": prompt,
            "response_type": response_type,
            "temperature": pattern.get("temperature", 0.3),
            "max_tokens": pattern.get("max_tokens", 1000),
            "template_used": template_name
        }
    
    def add_context_enhancements(
        self,
        prompt: str,
        context_type: str,
        context_data: Any
    ) -> str:
        """Add specific context enhancements to prompts"""
        
        if context_type == "time_sensitive":
            current_date = datetime.now().strftime("%B %d, %Y")
            prompt += f"\n\nCURRENT DATE: {current_date}\nPlease ensure all advice is current for {datetime.now().year}."
        
        elif context_type == "complexity_level":
            if context_data == "beginner":
                prompt += "\n\nINSTRUCTION: Explain concepts in simple terms suitable for someone new to accounting."
            elif context_data == "advanced":
                prompt += "\n\nINSTRUCTION: Provide detailed technical analysis suitable for accounting professionals."
        
        elif context_type == "urgency":
            if context_data == "urgent":
                prompt += "\n\nINSTRUCTION: Prioritize immediate actions and deadlines in your response."
        
        return prompt
    
    def optimize_for_performance(self, prompt: str) -> str:
        """Optimize prompt for better performance"""
        # Remove excessive whitespace
        prompt = re.sub(r'\n\s*\n\s*\n', '\n\n', prompt)
        
        # Ensure clear instruction structure
        if "INSTRUCTIONS:" not in prompt:
            prompt += "\n\nINSTRUCTIONS:\nProvide a clear, accurate, and helpful response."
        
        return prompt
    
    def get_fine_tuning_parameters(self, query_type: str) -> Dict[str, Any]:
        """Get fine-tuning parameters for specific query types"""
        pattern = self.response_patterns.get(query_type, {})
        
        return {
            "temperature": pattern.get("temperature", 0.3),
            "max_tokens": pattern.get("max_tokens", 1000),
            "top_p": 0.9,
            "frequency_penalty": 0.1,
            "presence_penalty": 0.1,
            "stop": None
        } 