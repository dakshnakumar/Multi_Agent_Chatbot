# src/main.py

from fastapi import FastAPI
from pydantic import BaseModel

# Import our new components
from src.core.llm_clients import classification_model, generation_model
from src.prompts.classification_prompts import GUARDRAIL_PROMPT, CLARIFICATION_PROMPT, OFF_TOPIC_RESPONSE

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Alex Chatbot API",
    description="Backend server for the multi-agent GenAI chatbot.",
    version="0.1.0",
)

class ChatRequest(BaseModel):
    message: str
    session_id: str

# --- Helper Functions ---
def classify_intent(user_query: str) -> str:
    """Uses a small LLM to classify the user's query."""
    prompt = GUARDRAIL_PROMPT.format(user_query=user_query)
    try:
        response = classification_model.generate_content(prompt)
        # Clean up the response to be safe
        result = response.text.strip().upper()
        if "ON_TOPIC" in result:
            return "ON_TOPIC"
        else:
            return "OFF_TOPIC"
    except Exception as e:
        print(f"Error in classification: {e}")
        # Default to on-topic if classification fails, to be safe.
        return "ON_TOPIC"

def get_clarifying_questions(user_query: str) -> str:
    """Uses a powerful LLM to generate clarifying questions based on the persona."""
    prompt = CLARIFICATION_PROMPT.format(user_query=user_query)
    try:
        response = generation_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generating clarification: {e}")
        return "I'm sorry, I had a little trouble understanding that. Could you please rephrase your question?"

# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"status": "Alex API is running!"}

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    """
    This endpoint now orchestrates the initial interaction logic.
    1. Classify the user's intent (Guardrail).
    2. If on-topic, generate clarifying questions.
    3. If off-topic, return a canned response.
    """
    user_query = request.message
    session_id = request.session_id
    
    print(f"Received query: '{user_query}' for session: {session_id}")

    # 1. Guardrail: Classify the user's intent
    intent = classify_intent(user_query)
    print(f"Classified intent as: {intent}")

    # 2. Respond based on intent
    if intent == "ON_TOPIC":
        # Generate and return clarifying questions
        response_message = get_clarifying_questions(user_query)
    else:
        # Return the canned off-topic response
        response_message = OFF_TOPIC_RESPONSE
    
    return {
        "response": response_message,
        "session_id": session_id
    }