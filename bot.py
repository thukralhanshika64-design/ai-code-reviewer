import requests
import os
import json

# Setup - Load from environment variables for security, fallback to defaults
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "your_github_token")
REPO_OWNER = os.getenv("REPO_OWNER", "your_github_username")
REPO_NAME = os.getenv("REPO_NAME", "repository_name")

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def get_pull_requests():
    """Endpoint to list pull requests"""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/pulls"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def get_pr_files(pr_number):
    """Endpoint to get the specific files changed in a PR"""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/pulls/{pr_number}/files"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def analyze_code(code_patch):
    """Send the code patch to local Ollama instance for analysis"""
    # Define the system prompt and instructions
    prompt = f"""
You are an expert software engineer performing a code review.

Analyze the following code changes and suggest improvements,
possible bugs, performance issues, and style improvements.

Code Changes:
{code_patch}

Provide clear suggestions.
"""

    # Send the prompt to our local Ollama instance running Mistral
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "mistral",
                "prompt": prompt,
                "stream": False
            }
        )
        response.raise_for_status()
        result = response.json()
        return result["response"]
    except Exception as e:
        print(f"Error communicating with Ollama: {e}")
        return "Error: Could not analyze this file due to an LLM error."

def post_comment(pr_number, comment):
    """GitHub API treats PR comments as issue comments"""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues/{pr_number}/comments"

    data = {
        "body": f"🤖 **AI Code Review Suggestions:**\n\n{comment}"
    }

    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()
    return response.json()

def main():
    print(f"Checking for open Pull Requests in {REPO_OWNER}/{REPO_NAME}...")
    try:
        prs = get_pull_requests()
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch PRs. Check your GITHUB_TOKEN, REPO_OWNER, and REPO_NAME. Error: {e}")
        return

    if not prs:
        print("No open pull requests found.")
        return

    for pr in prs:
        pr_number = pr["number"]
        print(f"\nAnalyzing PR #{pr_number}: {pr['title']}")
        
        try:
            files = get_pr_files(pr_number)
        except requests.exceptions.RequestException as e:
            print(f"Failed to fetch files for PR #{pr_number}. Error: {e}")
            continue
            
        full_review_comment = ""
        
        for file in files:
            filename = file.get("filename")
            patch = file.get("patch")
            
            if not patch:
                print(f"  Skipping {filename} (no code patch available)")
                continue
                
            print(f"  Reviewing {filename}...")
            review = analyze_code(patch)
            
            full_review_comment += f"### File: `{filename}`\n\n{review}\n\n---\n"
            
        if full_review_comment:
            print(f"  Posting review comment to PR #{pr_number}...")
            try:
                post_comment(pr_number, full_review_comment)
                print("  Review posted successfully!")
            except requests.exceptions.RequestException as e:
                print(f"  Failed to post comment. Error: {e}")
        else:
            print("  No code changes found to review.")

if __name__ == "__main__":
    main()
