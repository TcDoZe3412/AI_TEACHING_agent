from backend.chapter_data import topic_lessons
from google.genai.errors import ServerError
from pydantic import BaseModel, Field
from backend.ai_service import answer_question
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    session_id: str = Field(min_length=1, max_length=100)

sessions = {}

app = FastAPI(title="AI Teaching Agent")

# Allow our frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

chapter = {
    "chapter_id": 1,
    "chapter_name": "Chemical Reactions and Equations",
    "subject": "Science",
    "class": 10
}



# Find the chapter file
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHAPTER_FILE = PROJECT_ROOT / "knowledgebase" / "chapter1.txt"


@app.get("/")
def home():
    return {"message": "Welcome to AI Teaching Agent"}


@app.get("/chapter")
def get_chapter():
    return chapter


@app.get("/chapter/topics")
def get_topics():
    return {
        "topics": [
            {
                "id": topic["id"],
                "title": topic["title"]
            }
            for topic in topic_lessons
        ]
    }

@app.get("/chapter/topic/{topic_id}")
def get_topic_lesson(topic_id: int):

    for topic in topic_lessons:

        if topic["id"] == topic_id:
            return topic

    raise HTTPException(
        status_code=404,
        detail="Topic not found"
    )



@app.get("/chapter/content")
def get_chapter_content():
    try:
        content = CHAPTER_FILE.read_text(encoding="utf-8")
        return {
            "chapter_name": chapter["chapter_name"],
            "content": content
        }
    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Chapter file not found. Please check knowledge_base/chapter1.txt"
        )


@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        # Get this student's conversation history
        history = sessions.setdefault(request.session_id, [])

        # Generate an answer using previous messages
        result = answer_question(question, history)

        # Save the new question and answer
        history.append({
            "role": "user",
            "content": question
        })

        history.append({
            "role": "model",
            "content": result["answer"]
        })

        return result

    except ServerError:
        raise HTTPException(
            status_code=503,
            detail="Gemini is temporarily busy. Please try again in a little while."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while generating your answer."
        )