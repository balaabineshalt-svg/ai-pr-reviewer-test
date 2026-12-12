import os
import requests
from groq import Groq

token = os.environ["GITHUB_TOKEN"]
repo = os.environ["GITHUB_REPOSITORY"]
event_name = os.environ["GITHUB_EVENT_NAME"]
number = os.environ["ITEM_NUMBER"]
api_url = os.environ["GITHUB_API_URL"]

API_BASE = f"{api_url}/repos/{repo}"

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github.v3+json"
}

client = Groq(api_key=os.environ["GROQ_API_KEY"])

def ask_ai(prompt):
    chat = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
    )
    return chat.choices[0].message.content

def post_comment(body):
    url = f"{API_BASE}/issues/{number}/comments"
    requests.post(url, headers=headers, json={"body": body})

if event_name == "pull_request":
    diff_headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3.diff"
    }
    diff_url = f"{API_BASE}/pulls/{number}"
    diff_text = requests.get(diff_url, headers=diff_headers).text

    if not diff_text.strip():
        diff_text = "No code changes detected."

    prompt = f"""You are an expert senior software engineer reviewing a Pull Request.
Review this git diff for bugs, security issues, and improvements. Be concise and helpful:

{diff_text[:15000]}"""

    review = ask_ai(prompt)
    post_comment(f"### 🤖 Autonomous PR Review\n\n{review}")

elif event_name == "issues":
    issue_url = f"{API_BASE}/issues/{number}"
    issue_data = requests.get(issue_url, headers=headers).json()
    title = issue_data.get("title") or "No title"
    body = issue_data.get("body") or "No description provided."

    prompt = f"""You are a bug triage assistant. Analyze this GitHub issue.
1. Classify it as ONLY ONE label: 'bug', 'enhancement', or 'question'.
2. Write a short 2-sentence summary and suggested next step.
Format your response strictly like this:
LABEL: <label>
SUMMARY: <your summary>

Title: {title}
Description: {body}"""

    text = ask_ai(prompt)

    label = "bug"
    if "enhancement" in text.lower():
        label = "enhancement"
    elif "question" in text.lower():
        label = "question"

    requests.post(f"{issue_url}/labels", headers=headers, json={"labels": [label]})
    post_comment(f"### 🏷️ Autonomous Bug Triage\n\n{text}")
