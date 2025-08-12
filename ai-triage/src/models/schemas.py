from enum import Enum
from typing import Optional, Dict, List
from pydantic import BaseModel, Field

class CIProvider(str, Enum):
    github = "github"
    gitlab = "gitlab"
    jenkins = "jenkins"

class FixAction(str, Enum):
    RERUN_WITH_DELAY = "RERUN_WITH_DELAY"
    ROLLBACK_VERSION = "ROLLBACK_VERSION"
    ADJUST_YAML = "ADJUST_YAML"
    RETRY_FAILED_JOBS = "RETRY_FAILED_JOBS"
    CLEAR_CACHE_AND_RETRY = "CLEAR_CACHE_AND_RETRY"

class Suggestion(BaseModel):
    action: FixAction
    rationale: str
    parameters: Dict = Field(default_factory=dict)

class TriageRequest(BaseModel):
    provider: CIProvider
    repo: Optional[str] = None
    branch: Optional[str] = None
    commit: Optional[str] = None
    logs: Optional[str] = None
    metadata: Dict = Field(default_factory=dict)
    notify_slack_webhook: Optional[str] = None
    notify_teams_webhook: Optional[str] = None
    auto_apply: bool = False

class TriageResult(BaseModel):
    root_cause: str
    confidence: float
    suggestions: List[Suggestion] = Field(default_factory=list)
    applied: List[Suggestion] = Field(default_factory=list)
