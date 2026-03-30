from fastapi import APIRouter, Depends, HTTPException
from app.core.database import get_session
from app.jobs.service import craft_answer_to_user
from app.jobs.schemas import JobsResponseSch, JobRequestSch
from app.jobs import tasks


from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/jobs_ask", tags=["jobs"])

@router.post("/", response_model= JobsResponseSch)
async def jobs_ask(job: JobRequestSch, session: AsyncSession = Depends(get_session)):
    answer = await craft_answer_to_user(session, job)
    if answer:
        return answer
    else:
        raise HTTPException(status_code=404, detail="Job not found")

@router.get("/top")
async def top():
    return {"highest": tasks.top_10_highest, "lowest": tasks.top_10_lowest}