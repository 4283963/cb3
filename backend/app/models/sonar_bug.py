from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base


class SonarBug(Base):
    __tablename__ = "sonar_bugs"

    id = Column(Integer, primary_key=True, index=True)
    bug_key = Column(String, unique=True, index=True)
    message = Column(String)
    severity = Column(String)
    component = Column(String)
    author = Column(String, index=True)
    status = Column(String, default="OPEN")
    project = Column(String)
    bug_type = Column(String)
    line = Column(Integer)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
