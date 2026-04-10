import requests
import json
import logging

class AIClient:
    def __init__(self, base_url, model_name):
        self.base_url = base_url
        self.model_name = model_name
        self.logger = logging.getLogger(__name__)

    def analyze_patch(self, filename, patch):
        """
        Sends a code patch to the local Ollama instance for analysis.
        """
        prompt = self._build_prompt(filename, patch)
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "system": "You are a professional senior software engineer. Your task is to review code changes provided in a unified diff format. Focus on logic errors, security vulnerabilities, performance bottlenecks, and adherence to clean code principles. Be concise and constructive."
                },
                timeout=60
            )
            response.raise_for_status()
            return response.json().get("response", "No response from AI.")
        except Exception as e:
            self.logger.error(f"Error calling Ollama: {e}")
            return f"Error analyzing {filename}: {str(e)}"

    def _build_prompt(self, filename, patch):
        return f"""
Review the following code changes for the file: `{filename}`.

Please identify:
1. Critical bugs or logic errors.
2. Potential security issues.
3. Performance optimizations.
4. Clean code/readability improvements.

Format your response as a concise list of actionable suggestions. If the code looks good, state 'LGTM'.

Code Patch (Unified Diff):
```diff
{patch}
```
"""
