from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from backend.app.config import settings
from backend.app.database import engine, Base
from backend.app.routes import auth, repos, dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AgentShield AI Repository Trust Platform FastAPI Backend API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "platform": settings.PROJECT_NAME,
        "tagline": "Build Faster. Validate Smarter. Deploy Safer."
    }

app.include_router(auth.router, prefix="/api")
app.include_router(auth.router, prefix="")
app.include_router(repos.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
