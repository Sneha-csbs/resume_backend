from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from typing import List
from schemas import JobSearch, JobResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs", tags=["Jobs"])

# In-memory job storage
jobs_db = []

@router.post("/search", response_model=List[JobResponse])
def search_jobs(search_params: JobSearch):
    """Search and scrape jobs from multiple sources"""
    
    # Mock job data based on search
    mock_jobs = [
        {
            "id": 1,
            "title": f"{search_params.keywords} Developer",
            "company": "Tech Corp",
            "role": f"Senior {search_params.keywords} Developer",
            "link": "https://indeed.com/job/1",
            "description": f"We are looking for an experienced {search_params.keywords} developer with 3+ years of experience. Must have strong problem-solving skills and experience with modern frameworks.",
            "required_skills": [search_params.keywords.lower(), "git", "agile"],
            "experience_level": "Mid Level",
            "location": search_params.location or "Remote",
            "salary_range": "$80,000 - $120,000",
            "posted_date": "2024-01-01T00:00:00Z",
            "source": "Indeed"
        },
        {
            "id": 2,
            "title": f"{search_params.keywords} Engineer",
            "company": "Innovation Inc",
            "role": f"{search_params.keywords} Software Engineer",
            "link": "https://linkedin.com/job/2",
            "description": f"Join our dynamic team as a {search_params.keywords} engineer. Work on cutting-edge projects and collaborate with cross-functional teams.",
            "required_skills": [search_params.keywords.lower(), "docker", "kubernetes"],
            "experience_level": "Senior Level",
            "location": search_params.location or "New York, NY",
            "salary_range": "$100,000 - $150,000",
            "posted_date": "2024-01-02T00:00:00Z",
            "source": "LinkedIn"
        },
        {
            "id": 3,
            "title": f"Lead {search_params.keywords} Developer",
            "company": "StartupXYZ",
            "role": f"Lead {search_params.keywords} Developer",
            "link": "https://glassdoor.com/job/3",
            "description": f"Lead a team of developers working with {search_params.keywords}. Mentor junior developers and architect scalable solutions.",
            "required_skills": [search_params.keywords.lower(), "leadership", "architecture"],
            "experience_level": "Senior Level",
            "location": search_params.location or "San Francisco, CA",
            "salary_range": "$130,000 - $180,000",
            "posted_date": "2024-01-03T00:00:00Z",
            "source": "Glassdoor"
        }
    ]
    
    # Store in memory
    jobs_db.extend(mock_jobs)
    
    # Return limited results
    return mock_jobs[:search_params.max_results or 50]

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int):
    """Get specific job details"""
    for job in jobs_db:
        if job["id"] == job_id:
            return job
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Job not found"
    )

@router.get("/", response_model=List[JobResponse])
def list_jobs(skip: int = 0, limit: int = 100):
    """List all available jobs"""
    return jobs_db[skip:skip + limit]