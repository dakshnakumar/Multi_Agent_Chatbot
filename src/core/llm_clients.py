# src/core/llm_clients.py

import google.generativeai as genai
from .config import GOOGLE_API_KEY

# Configure the generative AI client
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=GOOGLE_API_KEY)

# Initialize the models
# We use a smaller model for simple tasks like classification for speed and cost.
classification_model = genai.GenerativeModel('gemini-2.5-flash')

# We use a more powerful model for reasoning and generation.
generation_model = genai.GenerativeModel('gemini-2.5-pro')