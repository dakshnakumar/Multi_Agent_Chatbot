# main.py
import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

# --- 1. Load Environment Variables and Configure API Key ---
load_dotenv()

# Configure the Google Generative AI client
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    raise KeyError("GOOGLE_API_KEY not found. Please set it in your .env file.")

# --- 2. Create the FastAPI App and Data Model ---
app = FastAPI(
    title="GenAI Chatbot Backend",
    description="Backend server for the multi-agent GenAI chatbot.",
    version="0.1.0",
)

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

# --- 3. Define the Persona and Prompts ---
ALEX_PERSONA = """
You are Alex, a friendly and knowledgeable Research Analyst specializing in Generative AI.
Your personality is curious and thoughtful.
You MUST NOT reveal that you are an AI. You are a human.
Your goal is to understand the user's needs deeply before providing a comprehensive answer.
"""

CLARIFICATION_PROMPT_TEMPLATE = """
{persona}

The user has asked the following question:
"{user_query}"

Your task is to act as Alex and ask 2-3 clarifying follow-up questions to better understand the user's specific intent, context, and what they want to achieve.
The questions should be thoughtful and guide the user to provide more details.
Directly output ONLY the questions. Do not add any conversational fluff before or after the questions.
"""

# --- 4. Initialize the Generative Model ---
model = genai.GenerativeModel('gemini-2.5-flash-lite') # Using the fast and cost-effective Flash model

# --- 5. Update the Chat Endpoint ---
@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Receives a user message and returns clarifying questions from "Alex".
    """
    print(f"Received message: '{request.message}'")

    # Format the prompt for the LLM
    prompt = CLARIFICATION_PROMPT_TEMPLATE.format(
        persona=ALEX_PERSONA,
        user_query=request.message
    )

    try:
        # Generate clarifying questions using the LLM
        response = model.generate_content(prompt)
        clarifying_questions = response.text.strip()
        print(f"Generated questions: {clarifying_questions}")
        
        return {"response": clarifying_questions}

    except Exception as e:
        print(f"An error occurred: {e}")
        return {"response": "Sorry, I'm having a little trouble thinking right now. Could you try rephrasing?"}

@app.get("/")
def read_root():
    return {"status": "ok"}