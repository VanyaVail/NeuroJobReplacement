import asyncio
import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.core.database import get_session

from app.jobs.models import AllJobs, JobsResponse

top_10_highest = []
top_10_lowest = []

async def get_top_10():
    global top_10_highest, top_10_lowest
    while True:
        stmt_highest = select(AllJobs).order_by(AllJobs.max_chance.desc()).limit(8)
        stmt_lowest = select(AllJobs).order_by(AllJobs.max_chance.asc()).limit(8)
        async for session in get_session():
            result_highest = await session.execute(stmt_highest)
            result_lowest = await session.execute(stmt_lowest)
            top_10_h = result_highest.scalars().all()
            top_10_l = result_lowest.scalars().all()
            top_10_highest = [{elem.title : elem.max_chance} for elem in top_10_h]
            top_10_lowest = [{elem.title : elem.max_chance} for elem in top_10_l]
        
        await asyncio.sleep(600)
    
async def weekly_delete_response():
    while True:
        stmt = delete(JobsResponse).where(JobsResponse.create_at < datetime.datetime.now() - datetime.timedelta(days=7))
        async for session in get_session():
            result = await session.execute(stmt)
            await session.commit()
        await asyncio.sleep(36000)