🤖 Autonomous AI PR Reviewer & Bug Triager

An event-driven AI DevOps agent built with Python, GitHub Actions, and the Groq LLM API (openai/gpt-oss-120b) that automates code reviews and issue triaging directly inside the CI/CD pipeline.

🚀 What It Does

1. Automated Pull Request Security & Code Review:
	• Triggers automatically whenever a Pull Request is opened or updated (synchronize).
	• Fetches the raw git diff via the GitHub REST API and analyzes changes for security vulnerabilities (e.g., SQL injection, hardcoded credentials), logic bugs, and code quality issues.
	• Posts an actionable review summary directly on the Pull Request.
2. Automated Issue & Bug Triaging:
	• Triggers automatically when a new GitHub Issue is created.
	• Classifies the issue intent (bug, enhancement, or question), applies the matching GitHub label via API, and posts a concise engineering summary with suggested next steps.

🏗️ System Architecture

Show Code
Download diagram SVG

🛠️ Tech Stack

• Language: Python 3.11
• CI/CD & Event Trigger: GitHub Actions (YAML workflows)
• AI Inference: Groq API (openai/gpt-oss-120b)
• Integrations: GitHub REST API (requests), GitHub Secrets for zero-leak credential management

⚙️ How to Use It in Any Repository

1. Copy .github/scripts/bot.py and .github/workflows/ai-reviewer.yml into your repository.
2. Add your API key under Settings → Secrets and variables → Actions as GROQ_API_KEY.
3. Open any Pull Request or Issue to trigger automated reviews and triaging.
