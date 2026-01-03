from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from config import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    resumes = relationship("Resume", back_populates="user")
    job_applications = relationship("JobApplication", back_populates="user")

class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    file_path = Column(String)
    parsed_content = Column(JSON)
    skills = Column(JSON)
    experience = Column(JSON)
    education = Column(JSON)
    projects = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="resumes")
    tailored_resumes = relationship("TailoredResume", back_populates="original_resume")

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    company = Column(String, index=True)
    role = Column(String)
    link = Column(String)
    description = Column(Text)
    required_skills = Column(JSON)
    experience_level = Column(String)
    location = Column(String)
    salary_range = Column(String)
    posted_date = Column(DateTime)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    source = Column(String)
    
    applications = relationship("JobApplication", back_populates="job")

class TailoredResume(Base):
    __tablename__ = "tailored_resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    original_resume_id = Column(Integer, ForeignKey("resumes.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    tailored_content = Column(JSON)
    modifications_made = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    original_resume = relationship("Resume", back_populates="tailored_resumes")
    job = relationship("Job")

class JobApplication(Base):
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    shortlist_probability = Column(Float)
    skill_gap_analysis = Column(JSON)
    improvement_suggestions = Column(JSON)
    rejection_reasons = Column(JSON)
    learning_recommendations = Column(JSON)
    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, default="pending")
    
    user = relationship("User", back_populates="job_applications")
    job = relationship("Job", back_populates="applications")
    resume = relationship("Resume")

class SkillGap(Base):
    __tablename__ = "skill_gaps"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("job_applications.id"))
    missing_skill = Column(String)
    importance_score = Column(Float)
    learning_resources = Column(JSON)
    estimated_learning_time = Column(String)
    
    application = relationship("JobApplication")