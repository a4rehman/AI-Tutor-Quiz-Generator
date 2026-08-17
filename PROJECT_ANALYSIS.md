# Project Analysis & Architecture Report

## 1. Project Overview
- **Current Folder:** `New folder`
- **Core Concept:** An AI-powered educational assistant that takes learning content or textbook excerpts and automatically produces student-friendly explanations, quiz questions with answers, and extracted key concepts using a local LLM via Ollama.
- **Tech Stack:**
  - **Backend:** FastAPI, Uvicorn, Requests
  - **Frontend:** Streamlit
  - **Inference Engine:** Local Ollama instance (`mistral` / `llama2` models)

---

## 2. Suggested Project Names

Here are recommended names depending on your target branding:

1. **`ai-tutor-quiz-generator`** *(Standard / Descriptive)*
2. **`learnsphere-ai`** or **`learnsphere-academy`** *(Brand-focused, referenced in README)*
3. **`edupulse-ai`** *(Modern EdTech)*
4. **`mindforge-tutor`** *(Interactive / Learning-focused)*
5. **`smart-study-companion`** *(Student-centric)*

> **Recommendation:** **`learnsphere-ai`** or **`ai-tutor-quiz-generator`**.

---

## 3. Detailed Component Breakdown

### A. Backend (`main.py`)
- Defines a FastAPI POST endpoint `/generate/` accepting form data (`text: str`).
- Executes 3 sequential queries to Ollama at `http://localhost:11434/api/generate`:
  1. **Explanation:** Simplifies content for students.
  2. **Quiz:** Generates 5 Q&A pairs.
  3. **Concepts:** Extracts key terms and definitions.
- Returns a JSON dictionary: `{"explanation": "...", "quiz": "...", "concepts": "..."}`.

### B. Frontend (`app.py`)
- Simple Streamlit interface with a text area and submit button.
- Sends synchronous HTTP POST requests to `http://localhost:8000/generate/`.
- Renders the resulting markdown sections sequentially.

### C. Dependencies (`requirements.txt`)
- `fastapi`, `uvicorn`, `streamlit`, `requests`, `python-multipart`.

---

## 4. Current Limitations & Issues

1. **Sequential Ollama API Calls:**
   - `main.py` runs three consecutive blocking requests to Ollama for every submission:
     `{key: query_model(prompt) for key, prompt in prompts.items()}`
   - This causes high latency (e.g., waiting 10–30+ seconds for 3 separate completions sequentially).
2. **Missing Error Handling & Network Resilience:**
   - No `try/except` blocks around `requests.post()` in either `app.py` or `main.py`.
   - If Ollama is offline or the FastAPI backend is down, the frontend will crash with unhandled exceptions.
3. **Hardcoded URLs & Settings:**
   - Ollama host (`http://localhost:11434`), model name (`mistral`), and backend URL (`http://localhost:8000`) are hardcoded directly into source code instead of using environment variables or configuration files.
4. **Project Structure Inconsistency:**
   - [README.md](file:///c:/Users/a4reh/Downloads/New%20folder/README.md) mentions `backend.main:app` and `frontend/app.py`, but all files currently sit flat in the root directory.
5. **Lack of Structured Output / Parsing:**
   - Quizzes and concepts are returned as raw LLM text blocks. There is no parsing into structured JSON objects (e.g. questions, options, answers) to build interactive UI elements like multiple-choice quiz widgets.

---

## 5. Recommended Improvements

### High Priority
- [ ] **Restructure Directory Layout:**
  ```text
  learnsphere-ai/
  ├── backend/
  │   ├── app/
  │   │   ├── __init__.py
  │   │   ├── main.py
  │   │   ├── config.py
  │   │   └── services/
  │   │       └── ollama_service.py
  │   └── requirements.txt
  ├── frontend/
  │   ├── app.py
  │   └── components/
  ├── data/
  │   └── sample_lesson.txt
  ├── .env.example
  ├── .gitignore
  └── README.md
  ```
- [ ] **Async / Parallel LLM Execution:**
  - Use `httpx.AsyncClient` or `asyncio.gather()` to run the explanation, quiz, and concept prompts concurrently, cutting generation time significantly.
- [ ] **Robust Error Handling:**
  - Return clear HTTP status codes (e.g., 503 Service Unavailable when Ollama is unreachable) and friendly Streamlit notifications (`st.error()`).

### UI/UX Enhancements
- [ ] **Interactive Quiz Mode:** Parse the generated quiz into question/answer components with interactive buttons or radio options for self-testing.
- [ ] **Model & Tone Selector:** Allow the user to select the model (e.g., `mistral`, `llama3`, `phi3`) and target grade level/tone (e.g., Elementary, High School, College).
- [ ] **Streaming Support:** Stream responses in real-time to avoid a blank loading screen.

### Code Quality & Security
- [ ] **Environment Configurations:** Use `pydantic-settings` or `python-dotenv` for backend URLs and model names.
- [ ] **Add Pydantic Schemas:** Replace form data with JSON body schemas (`BaseModel`) for better API documentation and validation.
- [ ] **Add `.gitignore`:** Ensure `__pycache__/`, `.env`, and virtual environment directories are ignored.
