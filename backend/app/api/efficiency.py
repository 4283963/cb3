from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import datetime, timedelta
from typing import Optional
from app.core.database import get_db
from app.models.commit import Commit
from app.models.jira_issue import JiraIssue
from app.models.sonar_bug import SonarBug
from app.models.member import Member
from app.models.weight_config import WeightConfig
from app.schemas.efficiency import EfficiencyResponse, MemberEfficiency
from .weights import init_default_weights

router = APIRouter()


def get_weight_map(db: Session) -> dict:
    init_default_weights(db)
    weights = db.query(WeightConfig).all()
    return {w.metric_key: w.weight for w in weights}


def calculate_efficiency(
    db: Session,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    weight_map = get_weight_map(db)
    
    members = db.query(Member).all()
    
    if not members:
        return []
    
    results = []
    
    for member in members:
        commits_query = db.query(
            func.count(Commit.id).label('commit_count'),
            func.sum(Commit.additions).label('total_additions'),
            func.sum(Commit.deletions).label('total_deletions'),
            func.sum(Commit.total).label('total_lines')
        ).filter(Commit.member_id == member.id)
        
        if start_date:
            commits_query = commits_query.filter(Commit.committed_at >= start_date)
        if end_date:
            commits_query = commits_query.filter(Commit.committed_at <= end_date)
        
        commit_stats = commits_query.first()
        
        total_commits = commit_stats.commit_count or 0
        total_additions = commit_stats.total_additions or 0
        total_deletions = commit_stats.total_deletions or 0
        total_lines = commit_stats.total_lines or 0
        
        issues_query = db.query(
            func.count(JiraIssue.id).label('resolved_count'),
            func.sum(JiraIssue.story_points).label('total_story_points')
        ).filter(
            JiraIssue.member_id == member.id,
            JiraIssue.status.in_(["Done", "Resolved", "Closed"])
        )
        
        if start_date:
            issues_query = issues_query.filter(JiraIssue.resolved_at >= start_date)
        if end_date:
            issues_query = issues_query.filter(JiraIssue.resolved_at <= end_date)
        
        issue_stats = issues_query.first()
        bugs_resolved = issue_stats.resolved_count or 0
        story_points = issue_stats.total_story_points or 0
        
        open_bugs = db.query(SonarBug).filter(
            SonarBug.member_id == member.id,
            SonarBug.status == "OPEN"
        ).count()
        
        bug_rate = (open_bugs / total_commits) if total_commits > 0 else 0.0
        
        score = (
            total_additions * weight_map.get('lines_added', 0.1) +
            total_deletions * weight_map.get('lines_deleted', 0.05) +
            total_commits * weight_map.get('commit_count', 2.0) +
            bugs_resolved * weight_map.get('bug_resolved', 5.0) +
            open_bugs * weight_map.get('bug_introduced_penalty', -3.0) +
            story_points * weight_map.get('story_points', 3.0)
        )
        
        results.append(MemberEfficiency(
            member_id=member.id,
            name=member.name,
            email=member.email,
            total_commits=total_commits,
            total_lines_added=total_additions,
            total_lines_deleted=total_deletions,
            total_lines=total_lines,
            bugs_resolved=bugs_resolved,
            bugs_introduced=open_bugs,
            bug_rate=round(bug_rate, 4),
            story_points_completed=story_points,
            total_score=round(score, 2)
        ))
    
    results.sort(key=lambda x: x.total_score, reverse=True)
    
    for idx, result in enumerate(results):
        result.rank = idx + 1
    
    return results


@router.get("", response_model=EfficiencyResponse)
def get_efficiency(
    days: Optional[int] = Query(30, description="统计天数"),
    db: Session = Depends(get_db)
):
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days) if days else None
    
    data = calculate_efficiency(db, start_date, end_date)
    
    return EfficiencyResponse(
        data=data,
        total_members=len(data),
        last_updated=datetime.now().isoformat()
    )


@router.get("/recalculate")
def recalculate_efficiency(
    days: Optional[int] = Query(30),
    db: Session = Depends(get_db)
):
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days) if days else None
    
    data = calculate_efficiency(db, start_date, end_date)
    
    return {
        "status": "success",
        "message": "排名已重新计算",
        "data": data,
        "total_members": len(data)
    }
