from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from api import jobs, resumes, analysis
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Resume Automation Backend",
    description="Backend service for automated resume editing and job application system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(jobs.router)
app.include_router(resumes.router)
app.include_router(analysis.router)

@app.get("/")
def root():
    return {
        "message": "Resume Automation Backend API",
        "version": "1.0.0",
        "status": "active",
        "features": [
            "Job Search & Scraping",
            "Resume Upload & Parsing", 
            "Resume Tailoring",
            "Shortlist Prediction",
            "Skill Gap Analysis",
            "Learning Recommendations"
        ]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)