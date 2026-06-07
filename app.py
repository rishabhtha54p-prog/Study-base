import streamlit as st
from openai import OpenAI
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Study Summarizer",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .summary-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Language selection
    language = st.radio(
        "Select Output Language:",
        ["Hindi", "English", "Mixed (Hindi + English)"]
    )
    
    # Grade level
    grade = st.selectbox(
        "Select Grade Level:",
        ["Class 10", "Class 11", "Class 12", "General"]
    )
    
    # API Key validation
    api_key = st.text_input(
        "Enter your OpenAI API Key",
        type="password",
        help="Get your API key from https://platform.openai.com/api-keys"
    )
    
    st.divider()
    
    if st.button("Clear History", use_container_width=True):
        st.session_state.history = []
        st.success("History cleared!")
    
    st.divider()
    st.markdown("### About")
    st.info("📚 AI Study Summarizer helps students understand complex topics through clear, simple summaries.")

# Main content
st.markdown('<div class="main-header">📚 AI Study Summarizer</div>', unsafe_allow_html=True)
st.markdown("Get instant summaries of topics or texts in your preferred language!")

# Validate API key
if not api_key:
    st.warning("⚠️ Please enter your OpenAI API Key in the sidebar to get started.")
    st.info("Don't have an API key? [Get one here](https://platform.openai.com/api-keys)")
else:
    try:
        client = OpenAI(api_key=api_key)
        
        # Get language prompt
        language_prompt_map = {
            "Hindi": "Summarize this in simple Hindi with bullet points.",
            "English": "Summarize this in simple English with bullet points.",
            "Mixed (Hindi + English)": "Summarize this in simple Hindi with English translations in brackets, using bullet points."
        }
        
        language_prompt = language_prompt_map.get(language, "Summarize this in simple Hindi with bullet points.")
        
        # Input selection
        col1, col2 = st.columns(2)
        with col1:
            input_type = st.radio("Choose input type:", ["📝 Topic Name", "📄 Text Input"], horizontal=True)
        
        # Input section
        if input_type == "📝 Topic Name":
            topic = st.text_input(
                "Enter topic or chapter name",
                placeholder="e.g., Photosynthesis, The French Revolution, Quadratic Equations",
                help="Enter any topic you want to learn about"
            )
            user_input = topic
            input_label = "Topic"
        else:
            text = st.text_area(
                "Paste your text here",
                placeholder="Paste the text you want to summarize...",
                height=200
            )
            user_input = text
            input_label = "Text"
        
        # Summarize button
        if st.button("🚀 Summarize", use_container_width=True, type="primary"):
            if user_input.strip():
                with st.spinner("✨ Creating summary..."):
                    try:
                        # Adjust prompt based on grade level
                        grade_context = {
                            "Class 10": "for Class 10 students",
                            "Class 11": "for Class 11 students",
                            "Class 12": "for Class 12 students",
                            "General": "for general understanding"
                        }
                        
                        system_prompt = f"You are a helpful teacher who summarizes content simply {grade_context.get(grade, 'for Class 10 students')}. Keep explanations clear and engaging."
                        
                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": f"{language_prompt}\n{user_input}"}
                            ],
                            temperature=0.7,
                            max_tokens=1000
                        )
                        
                        summary = response.choices[0].message.content
                        
                        # Display summary
                        st.markdown('<div class="summary-box">', unsafe_allow_html=True)
                        st.markdown("### 📋 Summary")
                        st.markdown(summary)
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Add to history
                        st.session_state.history.insert(0, {
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "input": user_input[:50] + "..." if len(user_input) > 50 else user_input,
                            "type": input_label,
                            "language": language,
                            "grade": grade
                        })
                        
                        # Show action buttons
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.download_button(
                                label="📥 Download Summary",
                                data=summary,
                                file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                                mime="text/plain"
                            )
                        with col2:
                            st.button("😊 Helpful!", key="helpful")
                        with col3:
                            st.button("😞 Not Helpful", key="not_helpful")
                        
                    except Exception as e:
                        st.error(f"❌ Error generating summary: {str(e)}")
            else:
                st.warning("⚠️ Please enter a topic or text to summarize.")
        
        # History section
        if st.session_state.history:
            st.divider()
            st.subheader("📜 Recent Summaries")
            
            for idx, item in enumerate(st.session_state.history[:5]):
                with st.expander(f"📌 {item['input']} - {item['timestamp']}"):
                    st.write(f"**Type:** {item['type']}")
                    st.write(f"**Language:** {item['language']}")
                    st.write(f"**Grade:** {item['grade']}")
    
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        st.info("Please check your API key and try again.")
