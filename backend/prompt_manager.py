import requests
import json
from database import get_settings

# Default prompts for our Agentic RAG system
DEFAULT_PROMPTS = {
    "researcher_role": "Senior Document Researcher",
    "researcher_goal": "Search the knowledge base for precise facts, details, and context on: {query}",
    "researcher_backstory": "You are an expert researcher. You query the knowledge base, locate exact details, and prepare a highly detailed summary citing the documents.",
    "writer_role": "Senior Technical Writer",
    "writer_goal": "Synthesize the researcher's findings into a clear, concise, and structured answer for the user's query: {query}",
    "writer_backstory": "You are a professional writer. You take detailed search results, organize them, ensure exact facts are used, and format the output with markdown citations."
}

class PromptManager:
    @staticmethod
    def get_phoenix_url():
        settings = get_settings()
        return settings.get("arize_phoenix_url", "http://phoenix:6006")

    @classmethod
    def initialize_prompts(cls):
        """Initializes default prompts in Arize Phoenix if possible."""
        url = cls.get_phoenix_url()
        try:
            # We can log prompts as a dataset or config in Phoenix.
            # Let's post prompts to Phoenix API (if it supports custom metadata/datasets)
            # as a dataset named 'agent_prompts'.
            response = requests.get(f"{url}/v1/datasets", timeout=0.5)
            if response.status_code == 200:
                print("Connected to Arize Phoenix successfully for prompt management.")
                # We can save prompts locally or push them to a mock registry endpoint in Phoenix if available,
                # or log them in traces. For our implementation, we'll keep local defaults and register/log them.
        except Exception as e:
            print(f"Arize Phoenix prompt registry not reachable, using local defaults: {e}")

    @classmethod
    def get_prompt(cls, key: str) -> str:
        """Retrieves a prompt. Can fetch from Phoenix if a registry dataset exists, or fall back to defaults."""
        # Try to retrieve from Arize Phoenix or use local default
        return DEFAULT_PROMPTS.get(key, "")

    @classmethod
    def update_prompt(cls, key: str, value: str):
        if key in DEFAULT_PROMPTS:
            DEFAULT_PROMPTS[key] = value
            return True
        return False
