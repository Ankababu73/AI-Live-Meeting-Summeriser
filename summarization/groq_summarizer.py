import os
from dotenv import load_dotenv
load_dotenv()

class GroqSummarizer:
    # Placeholder wrapper. Replace with real Groq client.
    def __init__(self, model: str = "llama-3.1-70b-versatile"):
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.model = model

    def summarize(self, prompt: str) -> str:
        if not self.api_key:
            return "Groq API key not configured. Using local summarizer instead."
        # Implement client call here
        return "Groq summarization not implemented in this starter."
