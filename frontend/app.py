"""
AgriBuddy Streamlit Frontend

A beautiful, modern interface for querying agricultural knowledge using AI.
"""

import os
import uuid
from datetime import datetime
import requests
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="AgriBuddy - AI Agricultural Assistant",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f1f8e9;
        border-left: 4px solid #4caf50;
    }
    .stButton>button {
        background-color: #4caf50;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #45a049;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .stTextInput>div>div>input {
        border-radius: 8px;
        border: 2px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)


def display_chat_message(role: str, content: str, user_id: str = None):
    """Display a chat message with styling."""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>👤 You</strong>
            <p>{content}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <strong>🌱 AgriBuddy</strong>
            <p>{content}</p>
        </div>
        """, unsafe_allow_html=True)


def send_query_to_backend(query: str, user_id: str, session_id: str):
    """Send query to backend and stream the response."""
    try:
        url = f"{BACKEND_URL}/chat/sessions/{session_id}/stream"
        payload = {
            "query": query,
            "user_id": user_id,
            "chat_id": str(uuid.uuid4()),
            "session_id": session_id,
            "created_at": datetime.now().isoformat()
        }
        
        response = requests.post(
            url,
            json=payload,
            stream=True,
            timeout=120
        )
        
        if response.status_code == 200:
            return response
        else:
            st.error(f"Backend error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def create_session(user_id: str, title: str = "New Conversation"):
    """Create a new session."""
    try:
        url = f"{BACKEND_URL}/chat/sessions"
        payload = {
            "user_id": user_id,
            "title": title
        }
        response = requests.post(url, json=payload, timeout=30)
        if response.status_code == 201:
            return response.json()
        else:
            st.error(f"Failed to create session: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def list_sessions(user_id: str):
    """List all sessions for a user."""
    try:
        url = f"{BACKEND_URL}/chat/sessions?user_id={user_id}"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to list sessions: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def get_session_messages(session_id: str):
    """Get messages for a session."""
    try:
        url = f"{BACKEND_URL}/chat/sessions/{session_id}/messages"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to get session messages: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def delete_session(session_id: str):
    """Delete a session."""
    try:
        url = f"{BACKEND_URL}/chat/sessions/{session_id}"
        response = requests.delete(url, timeout=30)
        if response.status_code == 204:
            return True
        else:
            st.error(f"Failed to delete session: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return False


def main():
    """Main Streamlit application."""
    
    # Header
    st.header("🌱 AgriBuddy", divider="green")
    st.markdown("AI-Powered Agricultural Knowledge Assistant")
    
    st.space(2)
    
    # Initialize user_id in session state
    # TODO: Replace with Google OAuth/SSO login when implemented
    if "user_id" not in st.session_state:
        st.session_state.user_id = "00000000-0000-0000-0000-000000000001"
    
    # Initialize sessions list in session state
    if "sessions" not in st.session_state:
        st.session_state.sessions = []
    
    # Initialize current session_id in session state
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = None
    
    # Load sessions from backend
    if not st.session_state.sessions:
        sessions_data = list_sessions(st.session_state.user_id)
        if sessions_data:
            st.session_state.sessions = sessions_data["sessions"]
            # Set current session to the most recent one and load its messages
            if st.session_state.sessions:
                st.session_state.current_session_id = str(st.session_state.sessions[0]["session_id"])
                # Load chat history for the current session
                messages_data = get_session_messages(st.session_state.current_session_id)
                if messages_data:
                    st.session_state.messages = [
                        {"role": msg["role"], "content": msg["content"]}
                        for msg in messages_data
                    ]
                else:
                    st.session_state.messages = []
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        st.subheader("Backend Configuration")
        backend_url = st.text_input(
            "Backend URL",
            value=BACKEND_URL,
            help="URL of the AgriBuddy backend API"
        )
        
        st.divider()
        
        st.subheader("💬 Chat Sessions")
        
        # New session button
        if st.button("➕ New Chat", use_container_width=True):
            new_session = create_session(st.session_state.user_id)
            if new_session:
                st.session_state.sessions.insert(0, new_session)
                st.session_state.current_session_id = str(new_session["session_id"])
                st.session_state.messages = []
                st.rerun()
        
        # Display sessions
        if st.session_state.sessions:
            for session in st.session_state.sessions:
                session_id_str = str(session["session_id"])
                is_current = session_id_str == st.session_state.current_session_id
                
                with st.container():
                    cols = st.columns([4, 1])
                    with cols[0]:
                        if st.button(
                            f"{'📌 ' if is_current else ''}{session['title']}",
                            key=f"select_{session_id_str}",
                            use_container_width=True,
                            help=f"Created: {session['created_at'][:19]}"
                        ):
                            st.session_state.current_session_id = session_id_str
                            # Load messages for this session
                            messages_data = get_session_messages(session_id_str)
                            if messages_data:
                                st.session_state.messages = [
                                    {"role": msg["role"], "content": msg["content"]}
                                    for msg in messages_data
                                ]
                            else:
                                st.session_state.messages = []
                            st.rerun()
                    with cols[1]:
                        if st.button(
                            "🗑️",
                            key=f"delete_{session_id_str}",
                            help="Delete session"
                        ):
                            if delete_session(session_id_str):
                                st.session_state.sessions = [
                                    s for s in st.session_state.sessions 
                                    if str(s["session_id"]) != session_id_str
                                ]
                                if st.session_state.current_session_id == session_id_str:
                                    st.session_state.current_session_id = None
                                    st.session_state.messages = []
                                st.rerun()
        else:
            st.info("No sessions yet. Create a new chat to get started!")
        
        st.divider()
        
        st.subheader("About")
        st.info("""
        **AgriBuddy** is your AI assistant for natural farming and agricultural practices.
        
        Ask questions about:
        - Natural farming techniques
        - Organic fertilizers (Jeevamrut, Ghanajeevamrut)
        - Soil health management
        - Pest control methods
        - Sustainable agriculture
        """)
        
        st.divider()
        
        st.subheader("Tips")
        st.markdown("""
        💡 **Tips for better results:**
        - Be specific in your questions
        - Ask about step-by-step procedures
        - Include context when relevant
        """)
    
    # Main chat interface
    st.header("💬 Chat with AgriBuddy")
    
    # Check if a session is selected
    if not st.session_state.current_session_id:
        st.info("👈 Please select a session from the sidebar or create a new chat to get started!")
        return
    
    # Initialize chat history in session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(message["role"], message["content"])
    
    # Chat input
    st.space(1)
    
    # Input form with clear_on_submit
    with st.form("query_form", clear_on_submit=True):
        col1, col2 = st.columns([4, 1])
        
        with col1:
            user_query = st.text_input(
                "Ask AgriBuddy...",
                placeholder="e.g., How do I prepare Jeevamrut?",
                key="query_input"
            )
        
        with col2:
            send_button = st.form_submit_button("Send 🚀", type="primary", use_container_width=True)
    
    # Handle user input
    if send_button and user_query:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_query})
        
        # Rerun to display user message
        st.rerun()
    
    # Process the last user message if not yet responded
    if st.session_state.messages:
        last_message = st.session_state.messages[-1]
        if last_message["role"] == "user":
            # Display user message
            display_chat_message("user", last_message["content"], st.session_state.user_id)
            
            # Create a placeholder for the streaming response
            response_placeholder = st.empty()
            response_text = ""
            
            # Send query to backend and stream response
            with st.spinner("🌱 AgriBuddy is thinking..."):
                response = send_query_to_backend(
                    last_message["content"], 
                    st.session_state.user_id,
                    st.session_state.current_session_id
                )
                
                if response:
                    # Stream the response
                    response_placeholder.markdown("""
                    <div class="chat-message assistant-message">
                        <strong>🌱 AgriBuddy</strong>
                        <p><em>Generating response...</em></p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    full_response = ""
                    for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                        if chunk:
                            full_response += chunk
                            # Update the placeholder with the current response
                            response_placeholder.markdown(f"""
                            <div class="chat-message assistant-message">
                                <strong>🌱 AgriBuddy</strong>
                                <p>{full_response}</p>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    # Add assistant response to chat history
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
                    # Rerun to display the final message properly
                    st.rerun()
                else:
                    # Add error message to chat history
                    error_msg = "Sorry, I couldn't process your request. Please try again."
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    st.rerun()
    
    # Clear chat button (clears current session messages only)
    st.space(2)
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🗑️ Clear Current Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if st.button("🔄 Refresh Sessions", use_container_width=True):
            sessions_data = list_sessions(st.session_state.user_id)
            if sessions_data:
                st.session_state.sessions = sessions_data["sessions"]
                st.rerun()


if __name__ == "__main__":
    main()
