import os
import json
import asyncio
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from src.models.schemas import TriageRequest, TriageResult, CIProvider, Suggestion
from src.crew.crew import AutoTriageCrew
from src.tools.notifiers import notify_all
from src.tools.fixes import apply_fix_plan

app = FastAPI(
    title="CI/CD Auto-Triage Agent",
    description="Detect, analyze, and fix CI/CD failures using LLMs and automations.",
    version="0.1.0",
)

# Initialize crew only if OpenAI API key is available
crew = None

def get_crew():
    global crew
    if crew is None:
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=500, 
                detail="OPENAI_API_KEY environment variable is required but not set"
            )
        crew = AutoTriageCrew()
    return crew

@app.get("/", response_class=HTMLResponse)
async def root():
    openai_status = "✓ Set" if os.getenv("OPENAI_API_KEY") else "✗ Missing"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CI/CD Auto-Triage Agent</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #333; margin-bottom: 20px; }}
            .status {{ padding: 10px; margin: 10px 0; border-radius: 4px; }}
            .status.ok {{ background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }}
            .status.error {{ background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }}
            .endpoint {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #007bff; }}
            .method {{ font-weight: bold; color: #007bff; }}
            code {{ background: #f1f1f1; padding: 2px 4px; border-radius: 3px; font-family: monospace; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 CI/CD Auto-Triage Agent</h1>
            <p>AI-powered agent that automatically detects, analyzes, and suggests fixes for CI/CD pipeline failures.</p>
            
            <h2>📊 System Status</h2>
            <div class="status {'ok' if os.getenv('OPENAI_API_KEY') else 'error'}">
                <strong>OpenAI API Key:</strong> {openai_status}
            </div>
            
            <h2>🔗 Available Endpoints</h2>
            
            <div class="endpoint">
                <div class="method">GET</div>
                <strong>/health</strong> - Health check endpoint
            </div>
            
            <div class="endpoint">
                <div class="method">POST</div>
                <strong>/triage</strong> - Manual triage submission<br>
                <small>Submit CI/CD logs and metadata for analysis</small>
            </div>
            
            <div class="endpoint">
                <div class="method">POST</div>
                <strong>/webhooks/github/actions</strong> - GitHub Actions webhook<br>
                <small>Automatic triage for GitHub Actions failures</small>
            </div>
            
            <div class="endpoint">
                <div class="method">POST</div>
                <strong>/webhooks/gitlab/ci</strong> - GitLab CI webhook<br>
                <small>Automatic triage for GitLab CI failures</small>
            </div>
            
            <div class="endpoint">
                <div class="method">POST</div>
                <strong>/webhooks/jenkins</strong> - Jenkins webhook<br>
                <small>Automatic triage for Jenkins failures</small>
            </div>
            
            <h2>📚 API Documentation</h2>
            <p>
                <a href="/docs" target="_blank">📖 Interactive API Docs (Swagger UI)</a><br>
                <a href="/redoc" target="_blank">📄 ReDoc Documentation</a>
            </p>
            
            <h2>🧪 Quick Test</h2>
            <p>Test the system with a sample request:</p>
            <code>
                curl -X POST "http://localhost:8000/triage" \\<br>
                &nbsp;&nbsp;-H "Content-Type: application/json" \\<br>
                &nbsp;&nbsp;-d '{{"provider":"github","repo":"test/repo","branch":"main","commit":"abc123","logs":"Build failed: npm test"}}'
            </code>
        </div>
    </body>
    </html>
    """

@app.get("/health")
async def health():
    openai_configured = bool(os.getenv("OPENAI_API_KEY"))
    return {
        "status": "ok",
        "openai_configured": openai_configured,
        "version": "0.1.0"
    }

@app.post("/triage")
async def triage(req: TriageRequest):
    try:
        current_crew = get_crew()
        result: TriageResult = await current_crew.process(req)
        # Auto-apply fixes if requested
        if req.auto_apply and result.suggestions:
            applied = await apply_fix_plan(req, result.suggestions)
            result.applied = applied
        # Notifications
        await notify_all(result, slack_webhook=req.notify_slack_webhook, teams_webhook=req.notify_teams_webhook)
        return JSONResponse(result.model_dump())
    except Exception as e:
        print(f"Error in triage endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Triage failed: {str(e)}")

@app.post("/webhooks/github/actions")
async def webhook_github(request: Request):
    payload = await request.json()
    logs = payload.get("logs")  # recommend including logs in payload
    triage_req = TriageRequest(
        provider=CIProvider.github,
        repo=payload.get("repository", {}).get("full_name") or payload.get("repo"),
        branch=payload.get("ref"),
        commit=payload.get("after") or payload.get("sha"),
        logs=logs,
        metadata=payload,
        auto_apply=bool(payload.get("auto_apply", False)),
    )
    return await triage(triage_req)

@app.post("/webhooks/gitlab/ci")
async def webhook_gitlab(request: Request):
    payload = await request.json()
    logs = payload.get("logs")
    triage_req = TriageRequest(
        provider=CIProvider.gitlab,
        repo=payload.get("project", {}).get("path_with_namespace"),
        branch=payload.get("ref"),
        commit=payload.get("checkout_sha"),
        logs=logs,
        metadata=payload,
        auto_apply=bool(payload.get("auto_apply", False)),
    )
    return await triage(triage_req)

@app.post("/webhooks/jenkins")
async def webhook_jenkins(request: Request):
    payload = await request.json()
    logs = payload.get("logs")
    triage_req = TriageRequest(
        provider=CIProvider.jenkins,
        repo=payload.get("job_name"),
        branch=payload.get("branch"),
        commit=payload.get("commit"),
        logs=logs,
        metadata=payload,
        auto_apply=bool(payload.get("auto_apply", False)),
    )
    return await triage(triage_req)
