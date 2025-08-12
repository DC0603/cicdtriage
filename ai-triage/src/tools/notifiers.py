import os
import httpx
from typing import Optional

async def send_slack(text: str, webhook: Optional[str] = None) -> None:
    url = webhook or os.getenv("SLACK_WEBHOOK_URL")
    if not url:
        return
    async with httpx.AsyncClient() as client:
        await client.post(url, json={"text": text})

async def send_teams(text: str, webhook: Optional[str] = None) -> None:
    url = webhook or os.getenv("TEAMS_WEBHOOK_URL")
    if not url:
        return
    async with httpx.AsyncClient() as client:
        await client.post(url, json={"text": text})

async def notify_all(result, slack_webhook: Optional[str] = None, teams_webhook: Optional[str] = None) -> None:
    summary = f"CI/CD Triage\nRoot cause: {result.root_cause}\nConfidence: {round(result.confidence*100)}%\n" \
              f"Suggestions: {[s.action for s in result.suggestions]}\nApplied: {[s.action for s in result.applied]}"
    await send_slack(summary, slack_webhook)
    await send_teams(summary, teams_webhook)
