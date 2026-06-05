from fastapi import APIRouter, Request, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.config import get_settings
from app.models.commit import Commit
from app.models.jira_issue import JiraIssue
from app.models.sonar_bug import SonarBug
from app.models.member import Member
import json

router = APIRouter()
settings = get_settings()


def verify_webhook_token(actual_token: str, expected_token: str, service_name: str):
    if actual_token != expected_token:
        raise HTTPException(status_code=403, detail=f"Invalid {service_name} webhook token")


@router.post("/gitlab")
async def gitlab_webhook(
    request: Request,
    x_gitlab_token: str = Header(None),
    db: Session = Depends(get_db)
):
    verify_webhook_token(x_gitlab_token, settings.GITLAB_WEBHOOK_TOKEN, "GitLab")
    
    payload = await request.json()
    event_type = payload.get("object_kind", "unknown")
    
    if event_type == "push" and payload.get("commits"):
        repository = payload.get("project", {}).get("name", "unknown")
        ref = payload.get("ref", "unknown")
        branch = ref.replace("refs/heads/", "")
        
        for commit_data in payload.get("commits", []):
            commit_hash = commit_data.get("id")
            existing = db.query(Commit).filter(Commit.commit_hash == commit_hash).first()
            if existing:
                continue
            
            author = commit_data.get("author", {})
            author_name = author.get("name", "")
            author_email = author.get("email", "")
            
            additions = len(commit_data.get("added", [])) * 10
            deletions = len(commit_data.get("removed", [])) * 5
            
            member = db.query(Member).filter(
                (Member.email == author_email) | 
                (Member.gitlab_username == author_name)
            ).first()
            
            timestamp_str = commit_data.get("timestamp")
            committed_at = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00")) if timestamp_str else datetime.now()
            
            db_commit = Commit(
                commit_hash=commit_hash,
                message=commit_data.get("message", ""),
                author_name=author_name,
                author_email=author_email,
                additions=additions,
                deletions=deletions,
                total=additions + deletions,
                branch=branch,
                repository=repository,
                committed_at=committed_at,
                member_id=member.id if member else None
            )
            db.add(db_commit)
        
        db.commit()
    
    return {"status": "success", "event_type": event_type}


@router.post("/jira")
async def jira_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    payload = await request.json()
    webhook_event = payload.get("webhookEvent", "unknown")
    issue_data = payload.get("issue", {})
    
    if not issue_data:
        return {"status": "ignored", "reason": "No issue data"}
    
    issue_key = issue_data.get("key")
    fields = issue_data.get("fields", {})
    
    existing = db.query(JiraIssue).filter(JiraIssue.issue_key == issue_key).first()
    
    assignee = fields.get("assignee", {}) or {}
    assignee_name = assignee.get("displayName", "")
    assignee_email = assignee.get("emailAddress", "")
    
    member = db.query(Member).filter(
        (Member.email == assignee_email) |
        (Member.jira_username == assignee_name)
    ).first()
    
    status = fields.get("status", {}).get("name", "")
    resolutiondate = fields.get("resolutiondate")
    
    if existing:
        existing.title = fields.get("summary", "")
        existing.status = status
        existing.assignee_name = assignee_name
        existing.assignee_email = assignee_email
        existing.story_points = fields.get("customfield_10016") or 0
        existing.member_id = member.id if member else None
        if resolutiondate and status in ["Done", "Resolved", "Closed"]:
            existing.resolved_at = datetime.fromisoformat(resolutiondate.replace("Z", "+00:00"))
    else:
        db_issue = JiraIssue(
            issue_key=issue_key,
            title=fields.get("summary", ""),
            issue_type=fields.get("issuetype", {}).get("name", ""),
            status=status,
            assignee_name=assignee_name,
            assignee_email=assignee_email,
            priority=fields.get("priority", {}).get("name", ""),
            story_points=fields.get("customfield_10016") or 0,
            member_id=member.id if member else None,
            resolved_at=datetime.fromisoformat(resolutiondate.replace("Z", "+00:00")) if resolutiondate and status in ["Done", "Resolved", "Closed"] else None
        )
        db.add(db_issue)
    
    db.commit()
    
    return {"status": "success", "event": webhook_event}


@router.post("/sonarqube")
async def sonarqube_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    payload = await request.json()
    project = payload.get("project", {})
    project_name = project.get("name", "unknown")
    
    quality_gate = payload.get("qualityGate", {})
    conditions = quality_gate.get("conditions", [])
    
    for condition in conditions:
        metric_key = condition.get("metric")
        status = condition.get("status")
        
        if status == "ERROR" and "bugs" in metric_key.lower():
            bug_key = f"{project_name}-{metric_key}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            existing = db.query(SonarBug).filter(SonarBug.bug_key == bug_key).first()
            if not existing:
                db_bug = SonarBug(
                    bug_key=bug_key,
                    message=f"Quality gate failed: {metric_key}",
                    severity="MAJOR",
                    component=project_name,
                    author="system",
                    status="OPEN",
                    project=project_name,
                    bug_type=metric_key
                )
                db.add(db_bug)
                db.commit()
    
    return {"status": "success", "project": project_name}
