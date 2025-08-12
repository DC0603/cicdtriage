import json
from typing import Any, Dict
from crewai import Crew, Process
from .agents import triage_expert
from .tasks import analyze_and_fix
from src.models.schemas import TriageRequest, TriageResult, Suggestion, FixAction

class AutoTriageCrew:
    def __init__(self) -> None:
        self.crew = Crew(
            agents=[triage_expert],
            tasks=[analyze_and_fix],
            process=Process.sequential,
            verbose=True,
        )

    async def process(self, req: TriageRequest) -> TriageResult:
        """Run the triage flow and parse the JSON output into a TriageResult."""
        output: str = self.crew.kickoff(inputs={
            "logs": req.logs or "",
            "metadata": req.metadata or {},
        })
        try:
            data: Dict[str, Any] = json.loads(output) if isinstance(output, str) else output
            suggestions = [Suggestion(**s) for s in data.get("suggestions", [])]
            return TriageResult(
                root_cause=data.get("root_cause", "Unknown"),
                confidence=float(data.get("confidence", 0.0)),
                suggestions=suggestions,
            )
        except Exception:
            # Fallback: return raw text as root cause
            return TriageResult(
                root_cause=str(output)[:2000],
                confidence=0.3,
                suggestions=[],
            )
