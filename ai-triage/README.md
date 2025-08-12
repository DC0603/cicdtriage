# CI/CD Auto-Triage Agent (CrewAI + FastAPI)

Production-ready, containerized AI agent that auto-triages CI/CD pipeline failures.

Core capabilities:
- Detect failures via webhooks (GitHub Actions, GitLab CI, Jenkins)
- Analyze logs with an LLM to identify root cause
- Suggest or auto-apply fixes (rerun with delay, rollback version, adjust YAML)
- Notify teams via Slack and Microsoft Teams

Quick start (Docker):

```bash
# From project root
docker build -t cicd-triage ./ai-triage

# Run container (port 8000) — set your own keys/webhooks
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_openai_key \
  -e SLACK_WEBHOOK_URL=https://hooks.slack.com/services/... \
  -e TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/... \
  cicd-triage
```

HTTP API (FastAPI):
- POST /triage — manual triage
- POST /webhooks/github/actions — GitHub Actions failures
- POST /webhooks/gitlab/ci — GitLab CI failures
- POST /webhooks/jenkins — Jenkins failures
- GET /health — health check

Example request (manual):
```json
POST /triage
{
  "provider": "github",
  "repo": "org/repo",
  "branch": "main",
  "commit": "abc123",
  "logs": "... truncated log lines ...",
  "metadata": {"run_id": 12345},
  "auto_apply": true
}
```

Slack/Teams notifications:
- Provide webhook URLs via env vars or request payload fields `notify_slack_webhook` and/or `notify_teams_webhook`.

Environment variables:
- OPENAI_API_KEY (required for CrewAI LLM by default)
- SLACK_WEBHOOK_URL (optional, default for Slack notifications)
- TEAMS_WEBHOOK_URL (optional, default for Teams notifications)
- GITHUB_TOKEN, GITLAB_TOKEN, JENKINS_USER, JENKINS_TOKEN (optional, for API actions)

Integrating webhooks
- GitHub Actions: add a workflow step to POST logs + context to `/webhooks/github/actions`
- GitLab CI: use `after_script` or a failure job to POST to `/webhooks/gitlab/ci`
- Jenkins: use a Post-build step (HTTP Request) to POST console log and build metadata to `/webhooks/jenkins`

Notes
- This project uses CrewAI to orchestrate the triage agent/tasks.
- Auto-fix steps are implemented as safe defaults; requiring appropriate tokens to perform actions (rerun/rollback/PR changes).
