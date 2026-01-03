from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ResumeUpload(BaseModel):
    additional_skills: Optional[List[str]] = []
    additional_projects: Optional[List[Dict[str, Any]]] = []

class ResumeResponse(BaseModel):
    id: int
    filename: str
    parsed_content: Dict[str, Any]
    skills: List[str]
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    projects: List[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

class JobSearch(BaseModel):
    keywords: str
    location: Optional[str] = None
    experience_level: Optional[str] = None
    max_results: Optional[int] = 50

class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    role: str
    link: str
    description: str
    required_skills: List[str]
    experience_level: Optional[str]
    location: Optional[str]
    salary_range: Optional[str]
    posted_date: Optional[datetime]
    source: str
    
    class Config:
        from_attributes = True

class TailorResumeRequest(BaseModel):
    resume_id: int
    job_id: int
    additional_skills: Optional[List[str]] = []

class TailoredResumeResponse(BaseModel):
    id: int
    tailored_content: Dict[str, Any]
    modifications_made: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ShortlistPredictionResponse(BaseModel):
    probability_score: float
    confidence_level: str
    key_factors: List[Dict[str, Any]]
    recommendations: List[str]

class SkillGapAnalysis(BaseModel):
    missing_skills: List[Dict[str, Any]]
    weak_skills: List[Dict[str, Any]]
    learning_recommendations: List[Dict[str, Any]]
    estimated_improvement_time: str

class JobApplicationResponse(BaseModel):
    id: int
    job: JobResponse
    shortlist_probability: float
    skill_gap_analysis: Dict[str, Any]
    improvement_suggestions: List[str]
    rejection_reasons: List[str]
    learning_recommendations: List[Dict[str, Any]]
    applied_at: datetime
    status: str
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None