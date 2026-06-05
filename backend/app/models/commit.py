from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base


class Commit(Base):
    __tablename__ = "commits"

    id = Column(Integer, primary_key=True, index=True)
    commit_hash = Column(String, unique=True, index=True)
    message = Column(String)
    author_name = Column(String, index=True)
    author_email = Column(String, index=True)
    additions = Column(Integer, default=0)
    deletions = Column(Integer, default=0)
    total = Column(Integer, default=0)
    branch = Column(String)
    repository = Column(String)
    committed_at = Column(DateTime(timezone=True))
    member_id = Column(Integer, ForeignKey("members.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
