# Resume Automation Backend API Documentation

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Job Scrapers  │    │  Resume Parser  │    │   AI Service    │
│                 │    │                 │    │                 │
│ - Indeed        │    │ - PDF Parser    │    │ - Gemini API    │
│ - LinkedIn      │    │ - DOCX Parser   │    │ - Resume Tailor │
│ - Glassdoor     │    │ - Text Extract  │    │ - Skill Gap     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   FastAPI App   │
                    │                 │
                    │ - REST APIs     │
                    │ - Authentication│
                    │ - File Upload   │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   PostgreSQL    │
                    │                 │
                    │ - Users         │
                    │ - Jobs          │
                    │ - Resumes       │
                    │ - Applications  │
                    └─────────────────┘
```

## Database Schema

### Users Table
- id (Primary Key)
- email (Unique)
- hashed_password
- full_name
- created_at

### Jobs Table
- id (Primary Key)
- title
- company
- role
- link
- description
- required_skills (JSON)
- experience_level
- location
- salary_range
- posted_date
- scraped_at
- source

### Resumes Table
- id (Primary Key)
- user_id (Foreign Key)
- filename
- file_path
- parsed_content (JSON)
- skills (JSON Array)
- experience (JSON Array)
- education (JSON Array)
- projects (JSON Array)
- created_at
- updated_at

### Job Applications Table
- id (Primary Key)
- user_id (Foreign Key)
- job_id (Foreign Key)
- resume_id (Foreign Key)
- shortlist_probability
- skill_gap_analysis (JSON)
- improvement_suggestions (JSON)
- rejection_reasons (JSON)
- learning_recommendations (JSON)
- applied_at
- status

## API Endpoints

### Authentication
- POST `/auth/register` - Register new user
- POST `/auth/login` - User login

### Jobs
- POST `/jobs/search` - Search and scrape jobs
- GET `/jobs/{job_id}` - Get job details
- GET `/jobs/` - List all jobs

### Resumes
- POST `/resumes/upload` - Upload and parse resume
- GET `/resumes/` - List user resumes
- GET `/resumes/{resume_id}` - Get resume details
- DELETE `/resumes/{resume_id}` - Delete resume

### Analysis
- POST `/analysis/tailor-resume` - Tailor resume for job
- POST `/analysis/predict-shortlist/{resume_id}/{job_id}` - Predict shortlist probability
- POST `/analysis/skill-gap/{resume_id}/{job_id}` - Analyze skill gaps
- POST `/analysis/apply-job/{resume_id}/{job_id}` - Complete job application analysis
- GET `/analysis/applications` - List user applications

## Request/Response Examples

### Register User
```json
POST /auth/register
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}

Response:
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Search Jobs
```json
POST /jobs/search
{
  "keywords": "python developer",
  "location": "New York",
  "experience_level": "Mid Level",
  "max_results": 50
}

Response:
[
  {
    "id": 1,
    "title": "Senior Python Developer",
    "company": "Tech Corp",
    "role": "Senior Python Developer",
    "link": "https://example.com/job/123",
    "description": "We are looking for...",
    "required_skills": ["python", "django", "postgresql"],
    "experience_level": "Senior Level",
    "location": "New York, NY",
    "salary_range": "$120,000 - $150,000",
    "posted_date": "2024-01-01T00:00:00Z",
    "source": "Indeed"
  }
]
```

### Upload Resume
```
POST /resumes/upload
Content-Type: multipart/form-data

file: resume.pdf
additional_skills: ["docker", "kubernetes"]
additional_projects: [{"name": "Portfolio Website", "description": "Built with React"}]

Response:
{
  "id": 1,
  "filename": "resume.pdf",
  "parsed_content": {...},
  "skills": ["python", "javascript", "docker", "kubernetes"],
  "experience": [...],
  "education": [...],
  "projects": [...],
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Predict Shortlist Probability
```json
POST /analysis/predict-shortlist/1/1

Response:
{
  "probability_score": 75.5,
  "confidence_level": "High",
  "key_factors": [
    {
      "factor": "Relevant Python experience",
      "impact": "Positive",
      "weight": 0.3,
      "description": "5+ years of Python development experience matches job requirements"
    }
  ],
  "recommendations": [
    "Highlight Django framework experience",
    "Add more details about database optimization projects"
  ]
}
```

### Skill Gap Analysis
```json
POST /analysis/skill-gap/1/1

Response:
{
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
      "practice_projects": ["Containerize existing Python application"]
    }
  ],
  "estimated_improvement_time": "2-3 months"
}
```

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Input validation with Pydantic
- File type validation for uploads
- SQL injection prevention with SQLAlchemy ORM

## Error Handling

All endpoints return appropriate HTTP status codes:
- 200: Success
- 400: Bad Request (validation errors)
- 401: Unauthorized
- 404: Not Found
- 500: Internal Server Error

Error responses include detailed messages:
```json
{
  "detail": "Resume not found"
}
```