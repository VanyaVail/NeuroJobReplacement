from pydantic import BaseModel, ConfigDict


class JobsResponseSch(BaseModel):
    is_valid_job: bool
    human_engagement_score: int
    automation_potential_score: int
    ai_skills_score: int
    explanation: str

    model_config = ConfigDict(from_attributes=True)

class JobRequestSch(BaseModel):
    job: str
