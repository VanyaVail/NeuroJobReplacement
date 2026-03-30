from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.jobs.routers import router as jobs_router
import asyncio
from app.jobs.tasks import get_top_10, weekly_delete_response
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(get_top_10())
    task2 = asyncio.create_task(weekly_delete_response())
    yield
    task.cancel()
    task2.cancel()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs_router)

@app.get("/")
async def root():
    return {"message": "Hello"}