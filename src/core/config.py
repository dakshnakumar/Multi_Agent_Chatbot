# src/core/config.py

import os
from dotenv import load_dotenv

# Load environment variables from the .env file in the root directory
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")