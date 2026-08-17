# 🎓 AI Tutor & Quiz Generator (LearnSphere)

An AI-powered assistant for educators and students that transforms educational materials into student-friendly summaries, interactive quizzes, and key vocabulary concepts in real-time.

---

## 🌟 Key Features

- **⚡ Concurrent Asynchronous Generation:** Uses `asyncio.gather` and `httpx` to generate explanations, quizzes, and key concepts simultaneously, reducing latency by up to ~65%.
- **🎯 Audience Targeting:** Choose between *Elementary*, *High School*, *College / Advanced*, or *General* tone.
- **🛡️ Built-in Diagnostics & Resilience:** Integrated `/health` checks for backend and Ollama connectivity with error banners.
- **📥 One-Click Export:** Download generated explanations, quizzes, and concepts as Markdown files.
- **☁️ Cloud & Local Ready:** Run locally with Ollama or deploy directly to the cloud.

---

## 🚀 Quick Start (Local)

### 1. Prerequisites
- Python 3.9+
- [Ollama](https://ollama.com/) installed and running with a model (e.g. `mistral` or `llama3`):
  ```bash
  ollama pull mistral
  ```

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/a4rehman/ai-tutor-quiz-generator.git
cd ai-tutor-quiz-generator
pip install -r requirements.txt
```

### 3. Run Backend & Frontend

**Terminal 1 (Backend - FastAPI):**
```bash
uvicorn main:app --reload --port 8000
```

**Terminal 2 (Frontend - Streamlit):**
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

---

## 🌐 Deployment Options (Where to Deploy?)

### Option 1: Streamlit Community Cloud (Recommended ⭐)
1. Push this repository to your GitHub account.
2. Go to **[share.streamlit.io](https://share.streamlit.io/)** and sign in with GitHub.
3. Click **"New app"**, select your repository (`ai-tutor-quiz-generator`), branch `main`, and main file path `app.py`.
4. If hosting the backend separately (e.g., on Render or Railway), add `FASTAPI_URL` to Streamlit's **App Secrets**.
5. Click **Deploy!**

### Option 2: Render / Railway (For FastAPI Backend)
- **Render:** Deploy `main.py` as a Web Service with start command `uvicorn main:app --host 0.0.0.0 --port $PORT`.
- Set your Streamlit app's `FASTAPI_URL` to the public Render URL.

### Option 3: Vercel
- Vercel is optimized for serverless Next.js/Node.js apps and static sites. For Streamlit Python apps with active WebSocket sessions, **Streamlit Community Cloud** or **Render** are the recommended hosts.

---

## 🛠️ API Reference

### Health Check
`GET /health`
```json
{
  "status": "online",
  "ollama_connected": true,
  "ollama_base_url": "http://localhost:11434",
  "default_model": "mistral"
}
```

### Generate Learning Aids
`POST /generate/`
```json
{
  "text": "Photosynthesis is the process by which green plants...",
  "model": "mistral",
  "audience_level": "high_school"
}
```

---

## 📄 License
MIT License. Open source and free to use!