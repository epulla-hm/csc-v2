from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.controller.rule_controller import router as rule_router
from src.controller.state_controller import router as state_router
from src.controller.lp_app_controller import router as lp_app_router
from src.controller.csc_controller import router as csc_router
from src.controller.los_app_controller import router as los_app_router

# Create FastAPI app
app = FastAPI(
    title="Rules API",
    description="A simple API for managing rules with linked list structure",
    version="1.0.0",
)

# Add CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(rule_router)
app.include_router(state_router)
app.include_router(lp_app_router)
app.include_router(csc_router)
app.include_router(los_app_router)


@app.get("/")
def read_root():
    """Root endpoint"""
    return {"message": "Welcome to the Rules API", "docs": "/docs", "version": "1.0.0"}


@app.get("/health")
def health_check():
    from src.config.los.los_db import get_los_db

    """Health check endpoint"""
    return {
        "status": "healthy",
        "los_db_connection_status": (
            "connected" if get_los_db().test_connection() else "disconnected"
        ),
    }


# Test endpoint to verify the API is working

from src.config.dependencies import get_database_session
from fastapi import Depends


@app.post("/seed")
def seed_database(db=Depends(get_database_session)):
    """Seed the database with initial data"""
    from src.db.seed import seed_db

    seed_db(db)
    return {"message": "Database seeded successfully"}
