from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base


class JiraIssue(Base):
    __tablename__ = "jira_issues"

    id = Column(Integer, primary_key=True, index=True)
    issue_key = Column(String, unique=True, index=True)
    title = Column(String)
    issue_type = Column(String)
    status = Column(String)
    assignee_name = Column(String, index=True)
    assignee_email = Column(String, index=True)
    priority = Column(String)
    story_points = Column(Integer, default=0)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
