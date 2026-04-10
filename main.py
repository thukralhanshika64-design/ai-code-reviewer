import logging
from github_client import GitHubClient
from ai_client import AIClient
from config import Config
import os

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    try:
        Config.validate()
    except ValueError as e:
        logger.error(e)
        print("\n[!] Setup Required:")
        print("Please create a .env file with the following variables:")
        print("GITHUB_TOKEN=your_token")
        print("REPO_NAME=owner/repo")
        print("MODEL_NAME=mistral (optional)")
        return

    gh = GitHubClient(Config.GITHUB_TOKEN, Config.REPO_NAME)
    ai = AIClient(Config.OLLAMA_BASE_URL, Config.MODEL_NAME)

    logger.info(f"Fetching open pull requests for {Config.REPO_NAME}...")
    pull_requests = gh.get_open_pull_requests()

    if not pull_requests:
        logger.info("No open pull requests found.")
        return

    for pr in pull_requests:
        pr_number = pr['number']
        pr_title = pr['title']
        commit_id = pr['head']['sha']
        
        logger.info(f"Reviewing PR #{pr_number}: {pr_title}")
        
        files = gh.get_pr_files(pr_number)
        full_review_body = f"## 🤖 AI Code Review for #{pr_number}\n\n"
        
        for file in files:
            filename = file['filename']
            patch = file.get('patch')
            
            # Skip if no patch (e.g. binary files) or ignored extensions
            if not patch:
                continue
                
            file_ext = os.path.splitext(filename)[1]
            if file_ext in Config.IGNORE_EXTENSIONS or filename in Config.IGNORE_FILES:
                logger.info(f"Skipping ignored file: {filename}")
                continue

            logger.info(f"Analyzing file: {filename}")
            analysis = ai.analyze_patch(filename, patch)
            
            if "LGTM" not in analysis.upper() or len(analysis) > 10:
                full_review_body += f"### 📂 `{filename}`\n{analysis}\n\n"

        if full_review_body.strip() == f"## 🤖 AI Code Review for #{pr_number}":
            full_review_body += "Overall, the changes look great! LGTM. 🚀"

        # Post the full summary as a Review
        logger.info(f"Posting review to PR #{pr_number}...")
        gh.post_review(pr_number, full_review_body)
        logger.info(f"Review posted for PR #{pr_number}!")

if __name__ == "__main__":
    main()
