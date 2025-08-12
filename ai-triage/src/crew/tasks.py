from crewai import Task
from .agents import triage_expert

analyze_and_fix = Task(
    description=(
        "Analyze the provided CI/CD logs and metadata to determine the likely root cause.\n"
        "Return a strictly valid JSON object with this schema: {\n"
        "  \"root_cause\": string,\n  \"confidence\": number (0..1),\n  \"suggestions\": [\n"
        "    {\"action\": one of [\"RERUN_WITH_DELAY\", \"ROLLBACK_VERSION\", \"ADJUST_YAML\", \"RETRY_FAILED_JOBS\", \"CLEAR_CACHE_AND_RETRY\"],\n"
        "     \"rationale\": string,\n     \"parameters\": object }\n  ]\n}\n"
        "Use conservative, safe actions.\n"
        "Inputs: logs={{logs}}; metadata={{metadata}}\n"
    ),
    expected_output=(
        "A valid JSON object with keys root_cause, confidence, suggestions[] as specified. No extra commentary."
    ),
    agent=triage_expert,
)
