"""Hugging Face Spaces deployment file for RAG Chatbot."""
import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import the frontend
from frontend import demo

# Launch the app
if __name__ == "__main__":
    demo.launch()

# Made with Bob
