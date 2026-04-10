# AI Code Review Bot for GitHub

This project is an AI-powered code review bot built with Python. It connects an open-source large language model (Mistral, running locally via Ollama) to a GitHub repository. The bot fetches pull requests, reviews the code changes, and posts suggestions directly to GitHub.

## Prerequisites

1.  **Python 3.7+**
2.  **Ollama**: Install [Ollama](https://ollama.com/) to run open-source LLMs locally.
    After installing, pull the Mistral model:
    ```bash
    ollama pull mistral
    ```
3.  **GitHub Personal Access Token**: Go to GitHub -> Settings -> Developer Settings -> Personal Access Tokens. Create a token with `repo` and `pull_requests` permissions.

## Setup

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables with your GitHub details:
   - `GITHUB_TOKEN`: Your Personal Access Token.
   - `REPO_OWNER`: The username or organization owning the repository.
   - `REPO_NAME`: The name of the repository.

   On Windows (PowerShell):
   ```powershell
   $env:GITHUB_TOKEN="your_token"
   $env:REPO_OWNER="your_username"
   $env:REPO_NAME="your_repo_name"
   ```

## Usage

1. Ensure Ollama is running in the background.
2. Run the bot:
   ```bash
   python bot.py
   ```

The script will fetch open pull requests, send the code diffs to Mistral for analysis, and comment the AI's review directly onto the PR.
