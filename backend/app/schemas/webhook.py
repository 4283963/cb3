from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class GitlabCommit(BaseModel):
    id: str
    message: str
    title: Optional[str] = None
    timestamp: str
    url: Optional[str] = None
    author: Dict[str, Any]
    added: Optional[List[str]] = []
    modified: Optional[List[str]] = []
    removed: Optional[List[str]] = []


class GitlabWebhookPayload(BaseModel):
    object_kind: str
    event_name: Optional[str] = None
    before: Optional[str] = None
    after: Optional[str] = None
    ref: Optional[str] = None
    checkout_sha: Optional[str] = None
    message: Optional[str] = None
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_username: Optional[str] = None
    user_email: Optional[str] = None
    user_avatar: Optional[str] = None
    project_id: Optional[int] = None
    project: Optional[Dict[str, Any]] = None
    commits: Optional[List[GitlabCommit]] = []
    total_commits_count: Optional[int] = 0


class JiraWebhookPayload(BaseModel):
    timestamp: Optional[int] = None
    webhookEvent: Optional[str] = None
    issue_event_type_name: Optional[str] = None
    user: Optional[Dict[str, Any]] = None
    issue: Optional[Dict[str, Any]] = None
    changelog: Optional[Dict[str, Any]] = None


class SonarQubeWebhookPayload(BaseModel):
    serverUrl: Optional[str] = None
    taskId: Optional[str] = None
    status: Optional[str] = None
    project: Optional[Dict[str, Any]] = None
    branch: Optional[Dict[str, Any]] = None
    qualityGate: Optional[Dict[str, Any]] = None
    new_qualityGate: Optional[Dict[str, Any]] = None
    qualityGateConditions: Optional[List[Dict[str, Any]]] = []
