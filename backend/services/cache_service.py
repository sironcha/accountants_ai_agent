import logging
import hashlib
import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from agent_config import AgentConfig

logger = logging.getLogger(__name__)

class CacheService:
    """Service for caching AI responses to improve performance."""
    
    def __init__(self, cache_ttl_hours: int = 24):
        """
        Initialize cache service.
        
        Args:
            cache_ttl_hours: Time-to-live for cached responses in hours
        """
        self.cache_ttl_hours = cache_ttl_hours
        self.cache_enabled = AgentConfig.ENABLE_CACHE
        self.similarity_threshold = AgentConfig.AGENT_SIMILARITY_THRESHOLD
        self._cache = {}  # In-memory cache (consider Redis for production)
    
    def _generate_cache_key(self, query: str, context_info: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a unique cache key for a query.
        
        Args:
            query: User query
            context_info: Optional context information (used for same-user caching)
            
        Returns:
            Unique cache key
        """
        # Normalize the query for better cache hits
        normalized_query = self._normalize_query(query)
        
        # If context_info is provided (same user), include user-specific context
        if context_info and len(context_info) > 0:
            # Extract user-specific information for same-user caching
            user_context = {}
            
            # Include user profile if available
            user_profile = context_info.get("user_profile")
            if user_profile:
                user_context["user_profile"] = {
                    "business_type": user_profile.get("business_type"),
                    "state": user_profile.get("state")
                }
            
            # Include session info for same-user context
            session_info = context_info.get("session_info")
            if session_info:
                user_context["session_id"] = session_info.get("session_id")
            
            # Create context-aware cache key for same user
            cache_data = {
                'query': normalized_query,
                'user_context': user_context
            }
            cache_string = json.dumps(cache_data, sort_keys=True)
            return hashlib.md5(cache_string.encode()).hexdigest()
        else:
            # Use query-only cache key for cross-user sharing
            return hashlib.md5(normalized_query.encode()).hexdigest()
    
    def _normalize_query(self, query: str) -> str:
        """
        Normalize a query for better cache matching.
        
        Args:
            query: Original query string
            
        Returns:
            Normalized query string
        """
        # Convert to lowercase and strip whitespace
        normalized = query.lower().strip()
        
        # Remove common punctuation that doesn't change meaning
        normalized = normalized.replace('?', '').replace('!', '').replace('.', '')
        
        # Remove extra whitespace
        normalized = ' '.join(normalized.split())
        
        # Handle common variations
        variations = {
            'latest': '',
            'current': '',
            'new': '',
            'updated': '',
            'recent': ''
        }
        
        for variation, replacement in variations.items():
            if normalized.startswith(f"{variation} "):
                normalized = normalized[len(f"{variation} "):]
        
        return normalized
    
    def _is_cache_expired(self, cache_entry: Dict[str, Any]) -> bool:
        """
        Check if a cache entry has expired.
        
        Args:
            cache_entry: Cache entry dictionary
            
        Returns:
            True if expired, False otherwise
        """
        if 'timestamp' not in cache_entry:
            return True
        
        cache_time = datetime.fromisoformat(cache_entry['timestamp'])
        expiry_time = cache_time + timedelta(hours=self.cache_ttl_hours)
        
        return datetime.now() > expiry_time
    
    def get_cached_response(self, query: str, context_info: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Get a cached response for a query using hybrid caching strategy.
        
        Args:
            query: User query
            context_info: Optional context information (used for same-user caching)
            
        Returns:
            Cached response or None if not found/expired
        """
        if not self.cache_enabled:
            logger.debug("Cache is disabled")
            return None
        
        # Step 1: Try context-aware cache (same user with context)
        if context_info and len(context_info) > 0:
            context_cache_key = self._generate_cache_key(query, context_info)
            logger.debug(f"Looking for context-aware cache key: {context_cache_key} for query: '{query}'")
            
            if context_cache_key in self._cache:
                cache_entry = self._cache[context_cache_key]
                
                if not self._is_cache_expired(cache_entry):
                    logger.info(f"Context-aware cache hit for query: '{query}' with key: {context_cache_key}")
                    return cache_entry['response']
                else:
                    logger.info(f"Context-aware cache entry expired for query: {query[:50]}...")
                    del self._cache[context_cache_key]
        
        # Step 2: Try shared cache (cross-user, no context)
        shared_cache_key = self._generate_cache_key(query)
        logger.debug(f"Looking for shared cache key: {shared_cache_key} for query: '{query}'")
        
        if shared_cache_key in self._cache:
            cache_entry = self._cache[shared_cache_key]
            
            if not self._is_cache_expired(cache_entry):
                logger.info(f"Shared cache hit for query: '{query}' with key: {shared_cache_key}")
                return cache_entry['response']
            else:
                logger.info(f"Shared cache entry expired for query: {query[:50]}...")
                del self._cache[shared_cache_key]
        
        # Step 3: Try similar query matching in shared cache
        normalized_query = self._normalize_query(query)
        logger.debug(f"Looking for similar queries with normalized: '{normalized_query}'")
        
        for key, entry in self._cache.items():
            if self._is_cache_expired(entry):
                continue
                
            cached_query = entry.get('query', '')
            if cached_query:
                cached_normalized = self._normalize_query(cached_query)
                if cached_normalized == normalized_query:
                    logger.info(f"Similar shared cache hit for query: '{query}' (matches: '{cached_query}')")
                    return entry['response']
        
        logger.debug(f"Cache miss - no exact or similar match found for: '{query}'")
        return None
    
    def set_cached_response(self, query: str, response: Dict[str, Any], context_info: Optional[Dict[str, Any]] = None):
        """
        Cache a response for a query using hybrid caching strategy.
        
        Args:
            query: User query
            response: Response to cache
            context_info: Optional context information (used for same-user caching)
        """
        if not self.cache_enabled:
            logger.debug("Cache is disabled, not storing response")
            return
        
        # Always store in shared cache (cross-user)
        shared_cache_key = self._generate_cache_key(query)
        shared_cache_entry = {
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'cache_type': 'shared'
        }
        self._cache[shared_cache_key] = shared_cache_entry
        logger.info(f"Stored in shared cache for query: '{query}' with key: {shared_cache_key}")
        
        # Also store in context-aware cache if context is provided (same user)
        if context_info and len(context_info) > 0:
            context_cache_key = self._generate_cache_key(query, context_info)
            context_cache_entry = {
                'response': response,
                'timestamp': datetime.now().isoformat(),
                'query': query,
                'context_info': context_info,
                'cache_type': 'context_aware'
            }
            self._cache[context_cache_key] = context_cache_entry
            logger.info(f"Stored in context-aware cache for query: '{query}' with key: {context_cache_key}")
        
        logger.debug(f"Cache now has {len(self._cache)} entries")
    
    def get_similar_cached_response(self, query: str, context_info: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Get a cached response for a similar query using semantic similarity.
        
        Args:
            query: User query
            context_info: Optional context information
            
        Returns:
            Cached response or None if no similar response found
        """
        if not self.cache_enabled:
            return None
        
        # For now, use exact matching
        # In a production environment, you might want to implement semantic similarity
        return self.get_cached_response(query, context_info)
    
    def clear_cache(self, query_pattern: Optional[str] = None):
        """
        Clear cache entries.
        
        Args:
            query_pattern: Optional pattern to match queries for deletion
        """
        if query_pattern:
            # Remove entries matching the pattern
            keys_to_remove = []
            for key, entry in self._cache.items():
                if query_pattern.lower() in entry.get('query', '').lower():
                    keys_to_remove.append(key)
            
            for key in keys_to_remove:
                del self._cache[key]
            
            logger.info(f"Cleared {len(keys_to_remove)} cache entries matching pattern: {query_pattern}")
        else:
            # Clear all cache
            cache_size = len(self._cache)
            self._cache.clear()
            logger.info(f"Cleared all {cache_size} cache entries")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        total_entries = len(self._cache)
        expired_entries = 0
        
        for entry in self._cache.values():
            if self._is_cache_expired(entry):
                expired_entries += 1
        
        return {
            'total_entries': total_entries,
            'expired_entries': expired_entries,
            'valid_entries': total_entries - expired_entries,
            'cache_enabled': self.cache_enabled,
            'ttl_hours': self.cache_ttl_hours
        }
    
    def cleanup_expired_entries(self):
        """
        Remove expired cache entries.
        """
        if not self.cache_enabled:
            return
        
        keys_to_remove = []
        for key, entry in self._cache.items():
            if self._is_cache_expired(entry):
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self._cache[key]
        
        if keys_to_remove:
            logger.info(f"Cleaned up {len(keys_to_remove)} expired cache entries") 
    
    def get_cache_entries(self) -> Dict[str, Any]:
        """
        Get all cache entries for debugging and monitoring.
        
        Returns:
            Dictionary with cache entries and their details
        """
        entries = {}
        for key, entry in self._cache.items():
            if not self._is_cache_expired(entry):
                entries[key] = {
                    'query': entry.get('query', 'Unknown'),
                    'normalized_query': self._normalize_query(entry.get('query', '')),
                    'timestamp': entry.get('timestamp', 'Unknown'),
                    'response_preview': str(entry.get('response', {}).get('response', ''))[:100] + '...' if entry.get('response', {}).get('response') else 'No response'
                }
        return entries 