import os
import requests
from google import genai

# 1. Get GitHub info automatically provided by GitHub Actions
token = os.environ["GITHUB_TOKEN"]
repo = os.environ["GITHUB_REPOSITORY"]
event_name = os.environ["GITHUB_EVENT_NAME"]
number = os.environ["ITEM_NUMBER"]

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github.v3+json"
}

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def post_comment(body):
    url = f"https://github.com{repo}/issues/{number}/comments"
    requests.post(url, headers=headers, json={"body": body})

# 2. If a Pull Request was opened -> Review the code
if event_name == "pull_request":
    diff_headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3.diff"
    }
    diff_url = f"https://github.com{repo}/pulls/{number}"
    diff_text = requests.get(diff_url, headers=diff_headers).text

    prompt = f"""You are an expert senior software engineer reviewing a Pull Request.
Review this git diff for bugs, security issues, and improvements. Be concise and helpful:

{diff_text[:15000]}"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    post_comment(f"### 🤖 Autonomous PR Review\n\n{response.text}")

# 3. If an Issue was opened -> Triage the bug
elif event_name == "issues":
    issue_url = f"https://github.com{repo}/issues/{number}"
    issue_data = requests.get(issue_url, headers=headers).json()
    title = issue_data.get("title", "")
    body = issue_data.get("body", "")

    prompt = f"""You are a bug triage assistant. Analyze this GitHub issue.
1. Classify it as ONLY ONE label: 'bug', 'enhancement', or 'question'.
2. Write a short 2-sentence summary and suggested next step.
Format your response strictly like this:
LABEL: <label>
SUMMARY: <your summary>

Title: {title}
Description: {body}"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    text = response.text
    
    # Apply label automatically
    label = "bug"
    if "enhancement" in text.lower():
        label = "enhancement"
    elif "question" in text.lower():
        label = "question"
        
    requests.post(f"{issue_url}/labels", headers=headers, json={"labels": [label]})
    post_comment(f"### 🏷️ Autonomous Bug Triage\n\n{text}")
