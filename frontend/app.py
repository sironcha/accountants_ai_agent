import streamlit as st
import requests
import json
from datetime import datetime
import time

# Page configuration
st.set_page_config(
    page_title="Accountants AI Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .response-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .cache-response-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        border: 2px solid #ffc107;
    }
    .metric-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .history-item {
        background-color: #f8f9fa;
        padding: 0.5rem;
        border-radius: 0.3rem;
        margin-bottom: 0.5rem;
        border-left: 3px solid #28a745;
    }
    .cache-badge {
        background-color: #ffc107;
        color: #000;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.75rem;
        font-weight: bold;
        display: inline-block;
        margin-left: 0.5rem;
    }
    .conversation-badge {
        background-color: #17a2b8;
        color: #fff;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.75rem;
        font-weight: bold;
        display: inline-block;
        margin-left: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'last_response' not in st.session_state:
    st.session_state.last_response = None
if 'current_session_id' not in st.session_state:
    st.session_state.current_session_id = None
if 'conversation_context' not in st.session_state:
    st.session_state.conversation_context = []

# Backend configuration
BACKEND_URL = "http://backend:8000"

def check_backend_health():
    """Check if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def send_query(prompt, user="anonymous", use_rag=True, use_cache=True, session_id=None):
    """Send query to backend API with conversation memory"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/query",
            json={
                "prompt": prompt, 
                "user": user, 
                "use_rag": use_rag, 
                "use_cache": use_cache,
                "session_id": session_id
            },
            timeout=30
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}"}

def get_user_conversations(user_id, limit=10):
    """Get user's conversation history"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/conversations/{user_id}",
            params={"limit": limit},
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return []

def get_conversation_context(session_id):
    """Get conversation context for a session"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/conversation/{session_id}/context",
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return None

def close_conversation(session_id):
    """Close a conversation session"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/conversation/{session_id}/close",
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to close conversation: {str(e)}"}

def get_user_profile(user_id):
    """Get user profile"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/profile/{user_id}",
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return None

def update_user_profile(user_id, profile_data):
    """Update user profile"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/profile/{user_id}",
            json=profile_data,
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to update profile: {str(e)}"}

def upload_document(file, chunk_size=1000, overlap=200):
    """Upload document to RAG system"""
    try:
        files = {"file": file}
        data = {"chunk_size": chunk_size, "overlap": overlap}
        response = requests.post(
            f"{BACKEND_URL}/api/v1/rag/upload",
            files=files,
            data=data,
            timeout=60
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Upload failed: {str(e)}"}

def get_rag_stats():
    """Get RAG system statistics"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/v1/rag/stats", timeout=10)
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get stats: {str(e)}"}

def search_documents(query, top_k=5):
    """Search documents in RAG system"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/rag/search",
            params={"query": query, "top_k": top_k},
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Search failed: {str(e)}"}

def get_query_history(limit=10):
    """Get query history from backend"""
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/v1/history",
            params={"limit": limit},
            timeout=10
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return []

def get_cache_stats():
    """Get cache statistics from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/v1/cache/stats", timeout=10)
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to get cache stats: {str(e)}"}

# Sidebar
with st.sidebar:
    st.title("🔧 Settings")
    
    # Backend health check
    if check_backend_health():
        st.success("✅ Backend Connected")
    else:
        st.error("❌ Backend Disconnected")
    
    st.divider()
    
    # User settings
    user_name = st.text_input("User Name", value="anonymous", key="user_name")
    
    # User Profile Section
    st.subheader("👤 User Profile")
    profile = get_user_profile(user_name)
    
    if profile and profile.get("profile"):
        st.info(f"**Name:** {profile['profile'].get('name', 'Not set')}")
        st.info(f"**Business:** {profile['profile'].get('business_type', 'Not set')}")
        st.info(f"**Industry:** {profile['profile'].get('industry', 'Not set')}")
        st.info(f"**State:** {profile['profile'].get('state', 'Not set')}")
    else:
        st.warning("No profile found. Create one below.")
    
    # Profile creation/update
    with st.expander("📝 Update Profile"):
        profile_name = st.text_input("Name", value=profile.get("profile", {}).get("name", "") if profile and profile.get("profile") else "")
        business_type = st.selectbox(
            "Business Type",
            ["", "individual", "llc", "s-corp", "c-corp", "partnership", "sole-proprietor"],
            index=["", "individual", "llc", "s-corp", "c-corp", "partnership", "sole-proprietor"].index(
                profile.get("profile", {}).get("business_type", "") if profile and profile.get("profile") else ""
            )
        )
        industry = st.text_input("Industry", value=profile.get("profile", {}).get("industry", "") if profile and profile.get("profile") else "")
        state = st.text_input("State", value=profile.get("profile", {}).get("state", "") if profile and profile.get("profile") else "")
        
        if st.button("💾 Save Profile"):
            profile_data = {
                "name": profile_name,
                "business_type": business_type,
                "industry": industry,
                "state": state
            }
            result = update_user_profile(user_name, profile_data)
            if "error" not in result:
                st.success("Profile updated successfully!")
                st.rerun()
            else:
                st.error(f"Failed to update profile: {result['error']}")
    
    st.divider()
    
    # Conversation Management
    st.subheader("💬 Conversation Management")
    
    # Current session info
    if st.session_state.current_session_id:
        st.info(f"**Active Session:** {st.session_state.current_session_id[:8]}...")
        if st.button("🔚 End Session"):
            result = close_conversation(st.session_state.current_session_id)
            if "error" not in result:
                st.session_state.current_session_id = None
                st.session_state.conversation_context = []
                st.success("Session ended!")
                st.rerun()
            else:
                st.error(f"Failed to end session: {result['error']}")
    
    # Conversation history
    conversations = get_user_conversations(user_name, 5)
    if conversations:
        st.subheader("📚 Recent Conversations")
        for conv in conversations:
            with st.expander(f"💬 {conv['title']} ({conv['message_count']} messages)"):
                st.write(f"**Created:** {conv['created_at'][:10]}")
                st.write(f"**Topics:** {', '.join(conv['topics']) if conv['topics'] else 'None'}")
                st.write(f"**Last Activity:** {conv['last_activity'][:19]}")
                
                if st.button(f"🔄 Resume {conv['session_id'][:8]}...", key=f"resume_{conv['session_id']}"):
                    st.session_state.current_session_id = conv['session_id']
                    st.rerun()
    
    st.divider()
    
    # RAG settings
    use_rag = st.checkbox("Use RAG (Document Context)", value=True, key="use_rag")
    
    # Cache settings
    use_cache = st.checkbox("Use Cache (Similar Questions)", value=True, key="use_cache")
    
    # Cache testing
    st.caption("💡 **Cache Testing:**")
    st.caption("• Enable cache to see similar responses")
    st.caption("• Disable cache for fresh AI responses")
    st.caption("• Try asking similar questions to test cache")
    
    # History settings
    history_limit = st.slider("History Items", min_value=5, max_value=50, value=10)
    
    st.divider()
    
    # Quick actions
    st.subheader("🚀 Quick Actions")
    
    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.session_state.last_response = None
        st.rerun()
    
    if st.button("Refresh"):
        st.rerun()

# Main content
st.markdown('<h1 class="main-header">📊 Accountants AI Agent</h1>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["💬 Chat", "📚 History", "📊 Analytics", "📄 Documents", "👤 Profile"])

with tab1:
    st.subheader("💬 Chat with AI Assistant")
    
    # Display conversation context if available
    if st.session_state.conversation_context:
        with st.expander("🧠 Conversation Context", expanded=False):
            st.write("**Recent conversation history:**")
            for i, msg in enumerate(st.session_state.conversation_context[-3:], 1):
                role_icon = "👤" if msg['role'] == 'user' else "🤖"
                st.write(f"{role_icon} **{msg['role'].title()}:** {msg['content'][:100]}...")
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("### 📝 Recent Conversation")
        for i, chat in enumerate(reversed(st.session_state.chat_history[-5:]), 1):  # Show last 5 messages
            with st.container():
                # User message
                st.markdown(f"**👤 You ({chat['timestamp'][:19]}):**")
                st.info(chat["prompt"])
                
                # AI response with cache indicator
                cache_indicator = " 💾" if chat.get("cache_hit") else ""
                context_indicator = " 🧠" if chat.get("conversation_context") else ""
                st.markdown(f"**🤖 AI Assistant{cache_indicator}{context_indicator}:**")
                st.success(chat["response"])
                
                # Show metrics in a compact way
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.caption(f"Model: {chat['model']}")
                with col2:
                    st.caption(f"Time: {chat['latency']}ms")
                with col3:
                    st.caption(f"Context: {chat.get('context_used', 0)} docs")
                with col4:
                    if chat.get("cache_hit"):
                        st.caption(f"Cache: {chat.get('cache_similarity', 0):.1%}")
                    else:
                        st.caption("Cache: Fresh")
                
                st.divider()
    
    # Input area
    st.markdown("### 💭 Ask a New Question")
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            prompt = st.text_area(
                "Enter your question:",
                placeholder="e.g., What are the key tax changes for 2024?",
                height=100,
                key="prompt_input"
            )
        
        with col2:
            st.write("")
            st.write("")
            submit_button = st.button("🚀 Submit", type="primary", use_container_width=True)
    
    # Process query
    if submit_button and prompt.strip():
        with st.spinner("🤖 Generating response..."):
            # Send query to backend with session ID
            result = send_query(prompt, user_name, use_rag, use_cache, st.session_state.current_session_id)
            
            if "error" in result:
                st.error(f"❌ Error: {result['error']}")
            else:
                # Update session ID if provided
                if result.get("session_id"):
                    st.session_state.current_session_id = result["session_id"]
                
                # Update conversation context
                if result.get("conversation_context"):
                    st.session_state.conversation_context = result["conversation_context"]
                
                # Store the response in session state
                st.session_state.last_response = {
                    "prompt": prompt,
                    "response": result["response"],
                    "timestamp": datetime.now().isoformat(),
                    "model": result["model_used"],
                    "latency": result["latency"],
                    "context_used": result.get("context_used", 0),
                    "context_documents": result.get("context_documents", []),
                    "cache_hit": result.get("cache_hit", False),
                    "cache_similarity": result.get("cache_similarity"),
                    "original_question": result.get("original_question"),
                    "session_id": result.get("session_id"),
                    "conversation_context": result.get("conversation_context", [])
                }
                
                # Add to chat history
                st.session_state.chat_history.append(st.session_state.last_response)
                
                # Force a rerun to display the new response
                st.rerun()
    
    # Display the latest response if available
    if st.session_state.last_response:
        # Enhanced cache indicator
        if st.session_state.last_response.get("cache_hit"):
            st.markdown("### 🤖 Latest Response <span class='cache-badge'>💾 CACHED</span>", unsafe_allow_html=True)
            st.warning(f"**Cache Hit!** This response was retrieved from cache with {st.session_state.last_response.get('cache_similarity', 0):.1%} similarity to a previous question.")
        else:
            st.markdown("### 🤖 Latest Response <span class='cache-badge'>🆕 NEW</span>", unsafe_allow_html=True)
            st.success("**Fresh Response!** This response was generated by the AI model.")
        
        # Show conversation context indicator
        if st.session_state.last_response.get("conversation_context"):
            st.info("🧠 **Conversation Memory Active!** This response was generated with context from previous messages.")
        
        # Response display with different styling for cache vs fresh
        if st.session_state.last_response.get("cache_hit"):
            st.markdown('<div class="cache-response-box">', unsafe_allow_html=True)
        else:
            st.markdown('<div class="response-box">', unsafe_allow_html=True)
        st.write(st.session_state.last_response["response"])
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Display metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Model Used", st.session_state.last_response["model"])
        with col2:
            st.metric("Response Time", f"{st.session_state.last_response['latency']}ms")
        with col3:
            st.metric("Context Used", st.session_state.last_response.get("context_used", 0))
        with col4:
            cache_status = "🔄 Cached" if st.session_state.last_response.get("cache_hit") else "🆕 New"
            st.metric("Cache Status", cache_status)
        with col5:
            st.metric("Status", "✅ Success")
        
        # Enhanced cache information display
        if st.session_state.last_response.get("cache_hit"):
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**Similarity Score:** {st.session_state.last_response.get('cache_similarity', 0):.1%}")
            with col2:
                st.info(f"**Response Time:** {st.session_state.last_response['latency']}ms (cached)")
            
            if st.session_state.last_response.get("original_question"):
                with st.expander("📝 Original Question (Cached)"):
                    st.write(f"**Original:** {st.session_state.last_response['original_question']}")
                    st.write(f"**Current:** {st.session_state.last_response['prompt']}")
                    st.write(f"**Similarity:** {st.session_state.last_response.get('cache_similarity', 0):.1%}")
        else:
            st.info(f"**Fresh Response Generated** - Response time: {st.session_state.last_response['latency']}ms")
        
        # Display context information if available
        if st.session_state.last_response.get("context_documents"):
            with st.expander("📄 Context Documents Used"):
                for i, doc in enumerate(st.session_state.last_response["context_documents"], 1):
                    st.markdown(f"**Document {i}** (Similarity: {doc['similarity_score']:.2f})")
                    st.text(doc["text"])
                    if doc.get("metadata"):
                        st.caption(f"Source: {doc['metadata'].get('file_name', 'Unknown')}")
        
        # Show success message
        st.success("✅ Response generated successfully!")

with tab2:
    st.subheader("📚 Query History")
    
    # Get history from backend
    history = get_query_history(history_limit)
    
    if history:
        for item in history:
            with st.expander(f"📝 {item['prompt'][:50]}... ({item['timestamp'][:10]})"):
                st.markdown(f"**Prompt:** {item['prompt']}")
                st.markdown(f"**Response:** {item['response']}")
                col1, col2, col3 = st.columns(3)
                col1.metric("Model", item['model_used'])
                col2.metric("Latency", f"{item['latency']}ms")
                col3.metric("User", item['user'])
    else:
        st.info("No query history available.")

with tab3:
    st.subheader("📊 Analytics")
    
    # Get recent history for analytics
    recent_history = get_query_history(20)
    
    # Get cache statistics
    cache_stats = get_cache_stats()
    
    if recent_history:
        # Basic metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Queries", len(recent_history))
        
        with col2:
            avg_latency = sum(item['latency'] for item in recent_history) / len(recent_history)
            st.metric("Avg Response Time", f"{avg_latency:.0f}ms")
        
        with col3:
            models_used = set(item['model_used'] for item in recent_history)
            st.metric("Models Used", len(models_used))
        
        with col4:
            unique_users = set(item['user'] for item in recent_history)
            st.metric("Active Users", len(unique_users))
        
        # Cache statistics section
        st.subheader("💾 Cache Statistics")
        if "error" not in cache_stats:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Prompts", cache_stats.get("total_prompts", 0))
            with col2:
                st.metric("Recent Prompts (24h)", cache_stats.get("recent_prompts", 0))
            with col3:
                st.metric("Cache Window", f"{cache_stats.get('cache_window_hours', 24)}h")
            with col4:
                st.metric("Similarity Threshold", f"{cache_stats.get('similarity_threshold', 0.85):.2f}")
        else:
            st.warning("Unable to load cache statistics")
        
        # Model usage chart
        st.subheader("Model Usage")
        model_counts = {}
        for item in recent_history:
            model = item['model_used']
            model_counts[model] = model_counts.get(model, 0) + 1
        
        if model_counts:
            st.bar_chart(model_counts)
        
        # Response time distribution
        st.subheader("Response Time Distribution")
        latencies = [item['latency'] for item in recent_history]
        st.line_chart(latencies)
        
    else:
        st.info("No data available for analytics.")

with tab4:
    st.subheader("📄 Document Management")
    
    # RAG Statistics
    rag_stats = get_rag_stats()
    if "error" not in rag_stats:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Documents", rag_stats.get("total_documents", 0))
        with col2:
            st.metric("Index Size", rag_stats.get("index_size", 0))
        with col3:
            st.metric("Embedding Dimension", rag_stats.get("embedding_dimension", 0))
        with col4:
            st.metric("Model", rag_stats.get("model_name", "Unknown"))
    
    st.divider()
    
    # Document Upload
    st.subheader("📤 Upload Documents")
    
    uploaded_file = st.file_uploader(
        "Choose a document to upload",
        type=['pdf', 'docx', 'txt', 'md'],
        help="Supported formats: PDF, DOCX, TXT, MD"
    )
    
    if uploaded_file is not None:
        col1, col2 = st.columns(2)
        with col1:
            chunk_size = st.number_input("Chunk Size", min_value=100, max_value=2000, value=1000, step=100)
        with col2:
            overlap = st.number_input("Overlap", min_value=0, max_value=500, value=200, step=50)
        
        if st.button("🚀 Upload and Process"):
            with st.spinner("Processing document..."):
                result = upload_document(uploaded_file, chunk_size, overlap)
                
                if "error" not in result:
                    st.success(f"✅ {result['message']}")
                    st.info(f"📊 Processed {result['documents_processed']} document(s) into {result['chunks_created']} chunks")
                else:
                    st.error(f"❌ {result['error']}")
    
    st.divider()
    
    # Document Search
    st.subheader("🔍 Search Documents")
    
    search_query = st.text_input("Enter search query:", placeholder="Search for specific information...")
    top_k = st.slider("Number of results", min_value=1, max_value=10, value=5)
    
    if st.button("🔍 Search") and search_query.strip():
        with st.spinner("Searching documents..."):
            search_results = search_documents(search_query, top_k)
            
            if "error" not in search_results:
                st.success(f"Found {search_results['total_results']} relevant documents")
                
                for i, result in enumerate(search_results['results'], 1):
                    with st.expander(f"📄 Result {i} (Similarity: {result['similarity_score']:.2f})"):
                        st.markdown(f"**Text:** {result['text']}")
                        if result.get('metadata'):
                            st.caption(f"**Source:** {result['metadata'].get('file_name', 'Unknown')}")
                            st.caption(f"**Type:** {result['metadata'].get('file_type', 'Unknown')}")
            else:
                st.error(f"❌ {search_results['error']}")

with tab5:
    st.subheader("👤 User Profile & Settings")
    
    # Get current profile
    profile = get_user_profile(user_name)
    
    if profile and profile.get("profile"):
        st.success("✅ Profile Found")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Name", profile['profile'].get('name', 'Not set'))
            st.metric("Business Type", profile['profile'].get('business_type', 'Not set'))
        with col2:
            st.metric("Industry", profile['profile'].get('industry', 'Not set'))
            st.metric("State", profile['profile'].get('state', 'Not set'))
        
        st.write("**Profile Details:**")
        st.json(profile['profile'])
    else:
        st.warning("No profile found for this user.")
        st.info("Create a profile in the sidebar to get personalized responses!")
    
    st.divider()
    
    # Conversation History
    st.subheader("💬 Conversation History")
    conversations = get_user_conversations(user_name, 10)
    
    if conversations:
        for conv in conversations:
            with st.expander(f"💬 {conv['title']} ({conv['message_count']} messages)"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Messages", conv['message_count'])
                with col2:
                    st.metric("Topics", len(conv['topics']))
                with col3:
                    st.metric("Created", conv['created_at'][:10])
                
                st.write("**Topics:**", ", ".join(conv['topics']) if conv['topics'] else "None")
                st.write("**Last Activity:**", conv['last_activity'][:19])
                
                if st.button(f"View Context {conv['session_id'][:8]}...", key=f"view_{conv['session_id']}"):
                    context = get_conversation_context(conv['session_id'])
                    if context:
                        st.write("**Conversation Context:**")
                        st.json(context)
    else:
        st.info("No conversation history found.")

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p>🤖 Powered by OpenAI GPT-4 | 🚀 Built with FastAPI & Streamlit | 🧠 Conversation Memory Enabled</p>
    </div>
    """,
    unsafe_allow_html=True
)
