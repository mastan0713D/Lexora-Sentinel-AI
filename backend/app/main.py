
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.agents.workflow_phase6 import build_contract_review_graph
from app.review_api import create_review_router
from app.amendment_api import router as amendment_router
from app.review_checkpointer import open_checkpointer
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Open SQLite checkpoint storage.
    # Keep it open while the application is running.
    with open_checkpointer() as checkpointer:

        # Create the LangGraph workflow with persistent storage.
        graph = build_contract_review_graph(
            checkpointer=checkpointer
        )

        # Store the graph for application access.
        app.state.review_graph = graph

        # Connect the Phase 6 review API.
        app.include_router(
            create_review_router(graph)
        )

        yield

        # Clear the graph reference during shutdown.
        app.state.review_graph = None


app = FastAPI(
    title=settings.APP_NAME,
    description="Evidence-first AI contract review platform",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(amendment_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/")
def home():
    return {
        "message": "Contract Review Agent is running",
        "application": settings.APP_NAME
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
