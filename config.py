import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    REPO_NAME = os.getenv("REPO_NAME")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MODEL_NAME = os.getenv("MODEL_NAME", "mistral")
    
    # Files to ignore in code review
    IGNORE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.lock', '.json', '.md'}
    IGNORE_FILES = {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml'}

    @classmethod
    def validate(cls):
        if not cls.GITHUB_TOKEN:
            raise ValueError("GITHUB_TOKEN environment variable is required")
        if not cls.REPO_NAME:
            raise ValueError("REPO_NAME environment variable is required (format: owner/repo)")
