from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json

app = FastAPI(
    title="Resume Automation Backend",
    description="Backend service for automated resume editing and job application system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class JobSearch(BaseModel):
    keywords: str
    location: Optional[str] = None
    max_results: Optional[int] = 10

class Job(BaseModel):
    id: int
    title: str
    company: str
    role: str
    link: str
    description: str
    source: str

# In-memory storage
jobs_db = []
resumes_db = []

@app.get("/")
def root():
    return {
        "message": "Resume Automation Backend API",
        "version": "1.0.0",
        "status": "active"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/jobs/search", response_model=List[Job])
def search_jobs(search_params: JobSearch):
    """Search for jobs"""
    # Mock job data
    mock_jobs = [
        {
            "id": 1,
            "title": f"{search_params.keywords} Developer",
            "company": "Tech Corp",
            "role": f"Senior {search_params.keywords} Developer",
            "link": "https://example.com/job/1",
            "description": f"We are looking for a skilled {search_params.keywords} developer...",
            "source": "Indeed"
        },
        {
            "id": 2,
            "title": f"{search_params.keywords} Engineer",
            "company": "Innovation Inc",
            "role": f"{search_params.keywords} Software Engineer",
            "link": "https://example.com/job/2",
            "description": f"Join our team as a {search_params.keywords} engineer...",
            "source": "LinkedIn"
        }
    ]
    
    jobs_db.extend(mock_jobs)
    return mock_jobs[:search_params.max_results]

@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    """Get specific job"""
    for job in jobs_db:
        if job["id"] == job_id:
            return job
    raise HTTPException(status_code=404, detail="Job not found")

@app.post("/resumes/upload")
async def upload_resume(file: UploadFile = File(...)):
    """Upload resume"""
    if not file.filename.endswith(('.pdf', '.doc', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF, DOC, DOCX files allowed")
    
    # Mock resume parsing
    resume_data = {
        "id": len(resumes_db) + 1,
        "filename": file.filename,
        "skills": ["Python", "JavaScript", "SQL", "React"],
        "experience": [
            {
                "title": "Software Developer",
                "company": "Previous Company",
                "duration": "2020-2023",
                "description": "Developed web applications"
            }
        ],
        "education": [
            {
                "degree": "Bachelor of Computer Science",
                "institution": "University",
                "year": "2020"
            }
        ],
        "projects": [
            {
                "name": "Portfolio Website",
                "description": "Built personal portfolio using React",
                "technologies": ["React", "Node.js"]
            }
        ]
    }
    
    resumes_db.append(resume_data)
    return resume_data

@app.get("/resumes/")
def list_resumes():
    """List all resumes"""
    return resumes_db

@app.post("/analysis/predict-shortlist/{resume_id}/{job_id}")
def predict_shortlist(resume_id: int, job_id: int):
    """Predict shortlisting probability"""
    return {
        "probability_score": 75.5,
        "confidence_level": "High",
        "key_factors": [
            {
                "factor": "Relevant skills match",
                "impact": "Positive",
                "weight": 0.4,
                "description": "Strong match in required technologies"
            }
        ],
        "recommendations": [
            "Highlight specific project experience",
            "Add more details about recent work"
        ]
    }

@app.post("/analysis/skill-gap/{resume_id}/{job_id}")
def analyze_skill_gap(resume_id: int, job_id: int):
    """Analyze skill gaps"""
    return {
        "missing_skills": [
            {
                "skill": "Docker",
                "importance": "High",
                "category": "Tool",
                "learning_priority": 1,
                "estimated_learning_time": "2-4 weeks"
            }
        ],
        "weak_skills": [
            {
                "skill": "Machine Learning",
                "current_level": "Beginner",
                "required_level": "Intermediate",
                "improvement_needed": "Moderate"
            }
        ],
        "learning_recommendations": [
            {
                "skill": "Docker",
                "resources": [
                    {
                        "platform": "Docker Official Tutorial",
                        "course": "Docker Fundamentals",
                        "url": "https://docker.com/tutorial",
                        "duration": "3 weeks",
                        "cost": "Free"
                    }
                ],
                "practice_projects": ["Containerize existing application"]
            }
        ],
        "estimated_improvement_time": "2-3 months"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)