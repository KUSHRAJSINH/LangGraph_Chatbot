import streamlit as st
from chatbot_backend_db import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid

# ------------------ Helpers ------------------

def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
        st.session_state['chat_names'][thread_id] = generate_chat_name(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}}).values
    messages = state.get('messages', [])
    return messages

def generate_chat_name(thread_id):
    return "Chat " + thread_id[:8]

def update_chat_name_from_first_message(thread_id, first_message):
    clean_text = first_message.strip()
    short_name = clean_text if len(clean_text) <= 20 else clean_text[:20] + "..."
    st.session_state['chat_names'][thread_id] = short_name

# ------------------ Session Setup ------------------

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

if 'chat_names' not in st.session_state:
    st.session_state['chat_names'] = {}

add_thread(st.session_state['thread_id'])

# ------------------ Sidebar UI ------------------

st.sidebar.title('Sathii Chatbot')

if st.sidebar.button('➕ New Chat', key="new_chat_btn"):
    reset_chat()
    st.rerun()

st.sidebar.header('💬 My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    chat_name = st.session_state['chat_names'].get(thread_id, thread_id[:8])
    if st.sidebar.button(chat_name, key=f"thread_{thread_id}"):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for msg in messages:
            role = 'user' if isinstance(msg, HumanMessage) else 'assistant'
            temp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages
        st.rerun()

# ------------------ Main UI ------------------

# Custom CSS for white text
st.markdown(
    """
    <style>
    .stChatMessage p {
        color: white !important;
        font-size: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Display history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

# Chat input
user_input = st.chat_input('Type here...')

if user_input:
    if len(st.session_state['message_history']) == 0:
        update_chat_name_from_first_message(st.session_state['thread_id'], user_input)

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
