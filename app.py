import os
import json
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Tutor & Quiz Generator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.3rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #64748B;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 16px;
        border-radius: 6px;
    }
    .metric-box {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1503676260728-1c00da094a0b?w=400&auto=format&fit=crop&q=60", use_container_width=True)
    st.title("⚙️ Settings")

    backend_url = st.text_input(
        "FastAPI Backend URL",
        value=os.getenv("FASTAPI_URL", "http://127.0.0.1:8000"),
        help="Address of the running FastAPI server"
    )

    audience_level = st.selectbox(
        "🎯 Target Audience",
        options=["general", "elementary", "high_school", "college"],
        format_func=lambda x: {
            "general": "General Audience",
            "elementary": "Elementary (Ages 6-11)",
            "high_school": "High School",
            "college": "University / Advanced"
        }.get(x, x)
    )

    model_name = st.text_input(
        "Ollama Model",
        value=os.getenv("OLLAMA_MODEL", "mistral"),
        help="e.g., mistral, llama3, llama2, phi3"
    )

    st.divider()

    # Backend Connectivity Check
    if st.button("🔍 Check Backend Health"):
        try:
            health_res = requests.get(f"{backend_url.rstrip('/')}/health", timeout=3)
            if health_res.status_code == 200:
                h_data = health_res.json()
                st.success("✅ Backend Online")
                if h_data.get("ollama_connected"):
                    st.info(f"🟢 Ollama Connected ({h_data.get('ollama_base_url')})")
                else:
                    st.warning("⚠️ Ollama offline or unreachable from backend.")
            else:
                st.error(f"Backend returned status {health_res.status_code}")
        except Exception as e:
            st.error(f"Cannot reach backend: {str(e)}")

    st.markdown("---")
    st.caption("🚀 **AI Tutor & Quiz Generator** | Built with FastAPI & Streamlit")

# Main Interface
st.markdown('<div class="main-header">🎓 AI Tutor & Quiz Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Transform any lesson or textbook text into student-friendly explanations, interactive quizzes, and key concepts in seconds.</div>', unsafe_allow_html=True)

# Sample lesson loader
sample_path = os.path.join(os.path.dirname(__file__), "sample_lesson.txt")
default_text = ""
if os.path.exists(sample_path):
    with open(sample_path, "r", encoding="utf-8") as f:
        default_text = f.read()

col1, col2 = st.columns([3, 1])
with col1:
    lesson_text = st.text_area(
        "📝 Paste your lesson text or textbook passage:",
        value=default_text,
        height=220,
        placeholder="Paste any article, lecture note, or textbook chapter here..."
    )
with col2:
    st.markdown("#### Quick Actions")
    clear_btn = st.button("🧹 Clear Text", use_container_width=True)
    if clear_btn:
        lesson_text = ""
    generate_btn = st.button("✨ Generate Aids", type="primary", use_container_width=True)

if generate_btn:
    if not lesson_text or len(lesson_text.strip()) < 5:
        st.warning("⚠️ Please provide lesson text (at least 5 characters) before generating.")
    else:
        with st.spinner("🧠 Generating explanations, quiz, and key concepts in parallel..."):
            try:
                payload = {
                    "text": lesson_text,
                    "model": model_name,
                    "audience_level": audience_level
                }
                api_endpoint = f"{backend_url.rstrip('/')}/generate/"
                
                response = requests.post(api_endpoint, json=payload, timeout=90)
                
                if response.status_code == 200:
                    output = response.json()
                    st.session_state["output"] = output
                    st.session_state["has_generated"] = True
                    st.success(f"🎉 Generated successfully using model `{output.get('model_used', model_name)}`!")
                else:
                    detail = "Unknown error"
                    try:
                        detail = response.json().get("detail", response.text)
                    except Exception:
                        detail = response.text
                    st.error(f"❌ Generation Failed (Status {response.status_code}): {detail}")
            except requests.exceptions.ConnectionError:
                st.error(
                    f"❌ **Connection Error:** Could not reach the backend at `{backend_url}`.\n\n"
                    "Make sure the FastAPI server is running with:\n"
                    "```bash\nuvicorn main:app --reload\n```"
                )
            except requests.exceptions.Timeout:
                st.error("⏳ **Timeout:** The request took too long. Check if Ollama is actively processing or downloading the model.")
            except Exception as ex:
                st.error(f"❌ Unexpected Error: {str(ex)}")

# Render Results
if st.session_state.get("has_generated") and "output" in st.session_state:
    out = st.session_state["output"]

    st.markdown("---")
    tab_exp, tab_quiz, tab_concepts = st.tabs([
        "🧠 Simplified Explanation",
        "📝 Quiz & Answers",
        "🔑 Key Concepts"
    ])

    with tab_exp:
        st.subheader("Student-Friendly Explanation")
        st.markdown(out.get("explanation", "No explanation generated."))
        st.download_button(
            "📥 Download Explanation",
            data=out.get("explanation", ""),
            file_name="explanation.md",
            mime="text/markdown"
        )

    with tab_quiz:
        st.subheader("Practice Quiz & Answer Key")
        st.markdown(out.get("quiz", "No quiz generated."))
        st.download_button(
            "📥 Download Quiz",
            data=out.get("quiz", ""),
            file_name="quiz.md",
            mime="text/markdown"
        )

    with tab_concepts:
        st.subheader("Key Vocabulary & Concepts")
        st.markdown(out.get("concepts", "No concepts generated."))
        st.download_button(
            "📥 Download Concepts",
            data=out.get("concepts", ""),
            file_name="concepts.md",
            mime="text/markdown"
        )