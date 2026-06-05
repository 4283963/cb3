from pydantic import BaseModel
from typing import List, Optional


class MemberEfficiency(BaseModel):
    member_id: int
    name: str
    email: str
    total_commits: int
    total_lines_added: int
    total_lines_deleted: int
    total_lines: int
    bugs_resolved: int
    bugs_introduced: int
    bug_rate: float
    story_points_completed: int
    total_score: float
    rank: Optional[int] = None

    class Config:
        from_attributes = True


class EfficiencyResponse(BaseModel):
    data: List[MemberEfficiency]
    total_members: int
    last_updated: str
