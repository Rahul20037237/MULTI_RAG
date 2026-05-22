"""Run the RAG system with Gradio frontend."""
import subprocess
import sys
import os

# Ensure we're in the right directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Install dependencies if needed
print("📦 Installing dependencies...")
try:
    # Try using uv if available
    subprocess.check_call(["uv", "pip", "install", "-r", "requirements.txt", "-q"])
except FileNotFoundError:
    # Fall back to pip
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"])

# Run the Gradio frontend
print("\n🚀 Starting RAG system with Gradio frontend...")
print("📍 Open http://localhost:7862 in your browser\n")

subprocess.run([sys.executable, "frontend.py"])
