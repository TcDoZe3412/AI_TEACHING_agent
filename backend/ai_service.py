import os

from dotenv import load_dotenv
from google import genai

from backend.rag_service import get_relevant_context


# Load environment variables
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


def answer_question(question, history):

    # STEP 1: Retrieve relevant information using RAG
    context = get_relevant_context(question)


    # STEP 2: Prepare previous conversation history
    history_text = ""

    for message in history[-10:]:

        role = "Student" if message["role"] == "user" else "Teacher"

        history_text += f"{role}: {message['content']}\n"


    # STEP 3: Prepare prompt for Gemini
    prompt = f"""
    You are an AI teaching assistant.

    Your job is to teach students in simple,
    beginner-friendly language.

    Use the following retrieved knowledge
    to answer the student's question.

    TEACHING RULES:
    1. Explain concepts step by step.
    2. Use simple language.
    3. Give examples wherever useful.
    4. If the retrieved information does not
       contain the answer, clearly say so.
    5. Do not invent facts or pretend that
       unsupported information came from the chapter.
    6. Use previous conversation to understand
       follow-up questions.

    RETRIEVED KNOWLEDGE:
    {context}

    PREVIOUS CONVERSATION:
    {history_text}

    STUDENT QUESTION:
    {question}

    Now provide your answer.
    """

    # STEP 4: Send prompt to Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    # STEP 5: Return the answer
    return {
        "answer": response.text
    }