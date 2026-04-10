import requests
import logging
from config import Config

class GitHubClient:
    def __init__(self, token, repo_name):
        self.repo_name = repo_name
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = f"https://api.github.com/repos/{repo_name}"
        self.logger = logging.getLogger(__name__)

    def get_open_pull_requests(self):
        url = f"{self.base_url}/pulls?state=open"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def get_pr_files(self, pr_number):
        url = f"{self.base_url}/pulls/{pr_number}/files"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def post_review(self, pr_number, body, event="COMMENT"):
        """
        Posts a generalized review to the PR.
        event can be: COMMENT, APPROVE, REQUEST_CHANGES
        """
        url = f"{self.base_url}/pulls/{pr_number}/reviews"
        data = {
            "body": body,
            "event": event
        }
        response = requests.post(url, headers=self.headers, json=data)
        if response.status_code != 201:
            self.logger.error(f"Failed to post review: {response.text}")
        return response.json()

    def post_line_comment(self, pr_number, commit_id, path, line, body):
        """
        Posts a comment on a specific line of a specific file.
        Requires commit_id, path, and position/line.
        """
        url = f"{self.base_url}/pulls/{pr_number}/comments"
        data = {
            "body": body,
            "commit_id": commit_id,
            "path": path,
            "line": line,
            "side": "RIGHT" # Use RIGHT for the new code in the PR
        }
        response = requests.post(url, headers=self.headers, json=data)
        return response.json()
