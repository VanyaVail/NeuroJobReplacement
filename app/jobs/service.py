import dotenv
import json
import random

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.Ai import client
from app.jobs.models import AllJobs, JobsResponse
from app.jobs.schemas import JobRequestSch, JobsResponseSch


dotenv.load_dotenv()


##get couter of aswers about job in database
async def get_current_response_count(session: AsyncSession, job: str):
    stmt = select(AllJobs.response_count).where(AllJobs.title == job)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
    
## if count of answers >= 10: this func work
async def get_answer_from_database(session: AsyncSession, job: str):
    stmt = select(JobsResponse).join(AllJobs).where(AllJobs.title == job)
    result = await session.execute(stmt)
    responses = result.scalars().all()
    if not responses:
        return None
    return random.choice(responses).response

## query to LLM
async def generate_job_query(job: str, model = "nvidia/nemotron-3-super-120b-a12b:free"):
    response = await client.chat.completions.create(
        model=model,
        stream=True,
        messages=[
            {
                "role": "system" ,
                "content" :"""You are an expert labor market analyst evaluating the potential for AI to replace specific professions.
                    The user will provide a job title in Russian.

                    Your task is to evaluate this profession on a 100-point scale across three specific criteria:

                    Human Engagement: How much human empathy, physical presence, or interpersonal interaction is required.

                    Automation Potential: How easily the routine tasks of this job can be automated.

                    AI Skills: How capable current AI systems are in performing the core intellectual tasks of this job.

                    You must respond STRICTLY in valid JSON format with the following structure:
                    {
                    "is_valid_job": true,
                    "human_engagement_score": <int 0-100>,
                    "automation_potential_score": <int 0-100>,
                    "ai_skills_score": <int 0-100>,
                    "explanation": "<A short explanation in Russian justifying the scores>"
                    }

                    IMPORTANT RULES:
                    1) If the user's input is gibberish or not a real profession, set "is_valid_job" to false, all scores to 0, and write an error message in Russian in the "explanation" field.
                    2) Do not include any greetings, markdown formatting (like ```json), or extra text outside the JSON object. Output ONLY the JSON."""
            },
            {
                "role": "user" ,
                "content" : f"Профессия: {job}"
            },
        ]
    )
    full_response = ""
    async for chunk in response:
        if chunk.choices[0].delta.content:
            full_response += chunk.choices[0].delta.content
    return full_response


## try to parse LLM answer, if fail - get answer from database
def parse_json(string):
    try:
        answer = json.loads(string)
        return answer
    except json.JSONDecodeError:
        return None
    except TypeError:
        return None
    
async def add_response_to_database(session: AsyncSession, job: str, response: str, current_chance: int):
    stmt = select(AllJobs).where(AllJobs.title == job)
    result = await session.execute(stmt)
    job_obj = result.scalar_one_or_none()
    if not job_obj:
        job_obj = AllJobs(title=job, response_count=1, max_chance=current_chance)
        session.add(job_obj)
    else:
        job_obj.response_count += 1
    if job_obj.max_chance < current_chance:
        job_obj.max_chance = current_chance
    job_response = JobsResponse(response=response, job=job_obj)
    session.add(job_response)
    await session.commit()
    await session.refresh(job_response)
    return job_response.response

def normalize_job(job:str):
    job = job.strip()
    job = job.title()
    return job
            
async def craft_answer_to_user(session: AsyncSession, job_schema: JobRequestSch):
    job = job_schema.job
    job = normalize_job(job)
    response_count = await get_current_response_count(session, job)
    if response_count is None:
        response_count = 0
    if int(response_count) >= 10:
        answer = await get_answer_from_database(session, job)
        return answer
    else:
        answer = await generate_job_query(job)
        answer = parse_json(answer)
        if answer and answer["is_valid_job"]:
            chance = (100 - answer["human_engagement_score"] + answer["automation_potential_score"] + answer["ai_skills_score"]) // 3
            result = await add_response_to_database(session, job, answer, chance)
            return result
        else:
            if int(response_count) > 0:
                answer = await get_answer_from_database(session, job)
                return answer
            else:
                return None

