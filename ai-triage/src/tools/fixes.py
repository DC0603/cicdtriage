import json
from typing import List
from src.models.schemas import TriageRequest, Suggestion, FixAction
from .ci_clients import rerun_github_workflow, retry_gitlab_job, trigger_jenkins_build

async def apply_fix_plan(req: TriageRequest, suggestions: List[Suggestion]) -> List[Suggestion]:
    applied: List[Suggestion] = []
    for s in suggestions:
        ok = False
        if s.action == FixAction.RERUN_WITH_DELAY:
            # Example: rerun current pipeline after a delay
            ok = True
        elif s.action == FixAction.ROLLBACK_VERSION:
            # TODO: Implement git change + PR with appropriate token
            ok = False
        elif s.action == FixAction.ADJUST_YAML:
            ok = False
        elif s.action == FixAction.RETRY_FAILED_JOBS:
            ok = True
        elif s.action == FixAction.CLEAR_CACHE_AND_RETRY:
            ok = True
        if ok:
            applied.append(s)
    return applied
