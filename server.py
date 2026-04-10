from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import logging
import os
from github_client import GitHubClient
from ai_client import AIClient
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Code Review Bot API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients (will be lazy-loaded or re-initialized if config changes)
def get_clients():
    try:
        Config.validate()
        gh = GitHubClient(Config.GITHUB_TOKEN, Config.REPO_NAME)
        ai = AIClient(Config.OLLAMA_BASE_URL, Config.MODEL_NAME)
        return gh, ai
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    return {
        "repo_name": Config.REPO_NAME,
        "model_name": Config.MODEL_NAME,
        "ollama_url": Config.OLLAMA_BASE_URL
    }

@app.get("/api/pull-requests")
async def list_prs():
    gh, _ = get_clients()
    try:
        return gh.get_open_pull_requests()
    except Exception as e:
        logger.error(f"Error fetching PRs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch pull requests")

@app.post("/api/review/{pr_number}")
async def review_pr(pr_number: int):
    gh, ai = get_clients()
    try:
        # Fetch PR details and files
        files = gh.get_pr_files(pr_number)
        
        full_review_body = f"## 🤖 AI Code Review for #{pr_number}\n\n"
        reviewed_files_count = 0
        
        for file in files:
            filename = file['filename']
            patch = file.get('patch')
            
            if not patch: continue
                
            file_ext = os.path.splitext(filename)[1]
            if file_ext in Config.IGNORE_EXTENSIONS or filename in Config.IGNORE_FILES:
                continue

            logger.info(f"Analyzing file: {filename}")
            analysis = ai.analyze_patch(filename, patch)
            
            if "LGTM" not in analysis.upper() or len(analysis) > 10:
                full_review_body += f"### 📂 `{filename}`\n{analysis}\n\n"
                reviewed_files_count += 1

        if reviewed_files_count == 0:
            full_review_body += "Overall, the changes look great! LGTM. 🚀"

        # Post the review to GitHub
        gh.post_review(pr_number, full_review_body)
        
        return {"status": "success", "message": f"Review posted for PR #{pr_number}", "files_reviewed": reviewed_files_count}
        
    except Exception as e:
        logger.error(f"Error reviewing PR #{pr_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Serve static files (frontend)
if os.path.exists("static"):
    app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
