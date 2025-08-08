import streamlit as st
from db import create_chat, get_all_chats, delete_chat, get_messages, add_message
import os
import uuid


# Session state
if "current_chat" not in st.session_state:
    st.session_state.current_chat = None

if "sent" not in st.session_state:
    st.session_state.sent = False
else:
    if st.session_state.sent:
        if st.session_state.user_input:
            st.session_state.user_input = ""
        st.session_state.sent = False


# ---- Sidebar ----
st.sidebar.title("Chats")
if st.sidebar.button("New Chat"):
    chat_id = create_chat(f"Chat {len(get_all_chats()) + 1}")
    st.session_state.current_chat = chat_id

for chat in get_all_chats():
    col1, col2 = st.sidebar.columns([0.75, 0.5])
    with col1:
        if st.button(chat.title, key=f"select_{chat.id}"):
            st.session_state.current_chat = chat.id
    with col2:
        if st.button("del", key=f"delete_{chat.id}"):
            delete_chat(chat.id)
            if st.session_state.current_chat == chat.id:
                st.session_state.current_chat = None
            st.rerun()

# ---- Main Area ----
st.title("Chat")

def send_message():
    if not st.session_state.current_chat:
        return
    user_input = st.session_state.user_input if st.session_state.user_input else ""
    uploaded_file = st.session_state.file_uploader
    file_path = None
    if uploaded_file is not None:
        UPLOAD_FOLDER = "uploads"
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        ext = os.path.splitext(uploaded_file.name)[1]
        file_path = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4()}{ext}")
    
        with open(file_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())

    if user_input or uploaded_file:
        add_message(st.session_state.current_chat, "user", user_input, file_path=file_path)
        bot_response = f"Response to: {user_input}"
        add_message(st.session_state.current_chat, "assistant", bot_response)
    
    st.session_state.sent = True

if st.session_state.current_chat:
    messages = get_messages(st.session_state.current_chat)

    for msg in messages:
        st.markdown(
            f"""
            <div style="
                max-width: 70%;
                margin: 10px 0;
                padding: 12px 16px;
                border-radius: 15px;
                color: #000;
                {'background-color: #9BF6FF; margin-left: auto; text-align: right;' if msg.role == 'user' else 'background-color: #EAEAEA; margin-right: auto; text-align: left;'}
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                font-size: 14px;
            ">
            {msg.content if msg.content else ""}
            </div>
            """,
            unsafe_allow_html=True
        )

        if msg.file_path:
            filename = os.path.basename(msg.file_path)
            st.markdown(
                f"""
                <div style="
                    max-width: 70%;
                    margin: 4px 0 12px 0;
                    padding: 8px 12px;
                    border-radius: 10px;
                    background-color: #F0F0F0;
                    color: #444;
                    {'margin-left: auto;' if msg.role == 'user' else 'margin-right: auto;'}
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    font-size: 13px;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                ">
                <b>File:</b> {filename}
                </div>
                """,
                unsafe_allow_html=True
            )
            with open(msg.file_path, "rb") as f:
                st.download_button(
                    label="Download",
                    data=f,
                    file_name=filename,
                    key=f"download_{msg.id}",
                    use_container_width=False,
                    help="Download attached file"
                )


    col1, col2, col3 = st.columns([4, 1, 1])

    with col1:
        user_input = st.text_area("text-input",label_visibility="hidden", key="user_input", placeholder="Type your message...", height=100)
    with col2:
        uploaded_file = st.file_uploader("file-input", label_visibility="collapsed", key="file_uploader")

    with col3:
        send_button = st.button("Send", on_click=send_message)


else:
    st.info("Select a chat from the sidebar or create a new one.")