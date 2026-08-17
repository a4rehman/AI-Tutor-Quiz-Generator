import os
import asyncio
from typing import Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import httpx
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
DEFAULT_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "60.0"))

app = FastAPI(
    title="AI Tutor & Quiz Generator API",
    description="Backend service providing asynchronous educational explanation, quiz generation, and concept extraction.",
    version="1.0.0"
)

# Enable CORS for cross-origin frontend interactions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Lesson or textbook text to analyze")
    model: Optional[str] = Field(default=None, description="Ollama model to use")
    audience_level: Optional[str] = Field(default="general", description="Target audience e.g., elementary, high_school, college, general")

class GenerateResponse(BaseModel):
    explanation: str
    quiz: str
    concepts: str
    model_used: str

async def query_ollama_async(client: httpx.AsyncClient, prompt: str, model: str) -> str:
    """Asynchronously sends a generation prompt to Ollama with error handling."""
    url = f"{OLLAMA_BASE_URL}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = await client.post(url, json=payload, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Cannot connect to Ollama at {OLLAMA_BASE_URL}. Ensure Ollama service is running."
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Request to Ollama timed out. The model may be downloading or overloaded."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ollama inference error: {str(e)}"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint to verify backend and Ollama connectivity."""
    ollama_ok = False
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            res = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            ollama_ok = res.status_code == 200
    except Exception:
        ollama_ok = False

    return {
        "status": "online",
        "ollama_connected": ollama_ok,
        "ollama_base_url": OLLAMA_BASE_URL,
        "default_model": OLLAMA_MODEL
    }

@app.post("/generate/", response_model=GenerateResponse)
async def generate_learning_aids(req: GenerateRequest):
    """
    Executes explanation, quiz generation, and concept extraction in parallel using asyncio.gather.
    """
    model = req.model or OLLAMA_MODEL
    audience = req.audience_level or "general"

    audience_instructions = {
        "elementary": "Explain in simple, exciting words suitable for elementary school students (ages 6-11).",
        "high_school": "Explain clearly with engaging examples suitable for high school students.",
        "college": "Provide a comprehensive, analytically rigorous explanation suitable for university students.",
        "general": "Explain in simple, student-friendly, clear language with relatable analogies."
    }.get(audience, "Explain in simple, student-friendly, clear language.")

    prompts = {
        "explanation": (
            f"Role: Educational Tutor.\n"
            f"{audience_instructions}\n"
            f"Lesson Content:\n{req.text}\n\n"
            f"Provide a well-structured summary with key takeaways."
        ),
        "quiz": (
            f"Role: Quiz Creator.\n"
            f"Generate 5 well-structured quiz questions based on the following text.\n"
            f"Include 3 Multiple Choice Questions (with options A, B, C, D and marked correct answer) "
            f"and 2 Short Answer Questions with explanations.\n\n"
            f"Lesson Content:\n{req.text}"
        ),
        "concepts": (
            f"Role: Subject Matter Expert.\n"
            f"Extract and list the key technical terms, vocabulary, or concepts mentioned in this content, "
            f"providing a one-sentence clear definition for each:\n\n"
            f"Lesson Content:\n{req.text}"
        )
    }

    async with httpx.AsyncClient() as client:
        # Run all three LLM queries concurrently
        explanation_coro = query_ollama_async(client, prompts["explanation"], model)
        quiz_coro = query_ollama_async(client, prompts["quiz"], model)
        concepts_coro = query_ollama_async(client, prompts["concepts"], model)

        explanation_res, quiz_res, concepts_res = await asyncio.gather(
            explanation_coro,
            quiz_coro,
            concepts_coro
        )

    return GenerateResponse(
        explanation=explanation_res,
        quiz=quiz_res,
        concepts=concepts_res,
        model_used=model
    )