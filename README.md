# Resume Automation Backend System

A comprehensive backend service that automates job fetching, resume optimization, shortlisting prediction, skill-gap analysis, and improvement recommendations for job applications.

## 🚀 Features

### Core Functionality
- **Job Fetching Service**: Scrapes real job listings from Indeed, LinkedIn, and Glassdoor
- **Resume Upload & Parsing**: Supports PDF/DOC files with intelligent content extraction
- **Automated Resume Editing**: AI-powered resume tailoring for specific job descriptions
- **Shortlisting Probability Prediction**: ML-based analysis of resume-job compatibility
- **Skill Gap Analysis**: Identifies missing skills and provides learning recommendations
- **Rejection Reasoning**: Generates improvement suggestions and project recommendations

### Technical Features
- **RESTful API**: Complete FastAPI-based backend with OpenAPI documentation
- **AI Integration**: Google Gemini API for intelligent resume analysis
- **Real-time Job Scraping**: Selenium-based web scraping with background processing
- **Secure Authentication**: JWT-based user authentication with bcrypt password hashing
- **Database Management**: PostgreSQL with SQLAlchemy ORM and Alembic migrations
- **File Processing**: Intelligent parsing of PDF and DOCX resume files
- **Background Tasks**: Celery with Redis for asynchronous job processing

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Job Scrapers  │    │  Resume Parser  │    │   AI Service    │
│                 │    │                 │    │                 │
│ • Indeed        │    │ • PDF Parser    │    │ • Gemini API    │
│ • LinkedIn      │    │ • DOCX Parser   │    │ • Resume Tailor │
│ • Glassdoor     │    │ • Text Extract  │    │ • Skill Gap     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   FastAPI App   │
                    │                 │
                    │ • REST APIs     │
                    │ • Authentication│
                    │ • File Upload   │
                    │ • Validation    │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   PostgreSQL    │
                    │                 │
                    │ • Users         │
                    │ • Jobs          │
                    │ • Resumes       │
                    │ • Applications  │
                    └─────────────────┘
```

## 📊 Database Schema

### Core Tables
- **Users**: User authentication and profile data
- **Jobs**: Scraped job listings with normalized data
- **Resumes**: Parsed resume content and metadata
- **Job Applications**: Analysis results and recommendations
- **Tailored Resumes**: Job-specific resume versions
- **Skill Gaps**: Detailed skill analysis and learning paths

## 🔧 Technology Stack

- **Backend Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with bcrypt
- **AI/ML**: Google Gemini API
- **Web Scraping**: Selenium + BeautifulSoup
- **File Processing**: PyPDF2, python-docx
- **Background Tasks**: Celery + Redis
- **Validation**: Pydantic
- **Testing**: Pytest
- **Containerization**: Docker + Docker Compose

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Redis
- Chrome/Chromium browser

### Installation
```bash
# Clone repository
git clone <repository-url>
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env
# Edit .env with your configuration

# Setup database
createdb resume_automation
alembic upgrade head

# Create upload directories
mkdir uploads\resumes

# Run application
python main.py
```

### Docker Setup
```bash
# Using Docker Compose
docker-compose up -d

# Access API at http://localhost:8000
```

## 📚 API Documentation

### Authentication Endpoints
```
POST /auth/register    - Register new user
POST /auth/login       - User login
```

### Job Management
```
POST /jobs/search      - Search and scrape jobs
GET  /jobs/{job_id}    - Get job details
GET  /jobs/            - List all jobs
```

### Resume Management
```
POST /resumes/upload   - Upload and parse resume
GET  /resumes/         - List user resumes
GET  /resumes/{id}     - Get resume details
DELETE /resumes/{id}   - Delete resume
```

### Analysis & AI Features
```
POST /analysis/tailor-resume           - Tailor resume for job
POST /analysis/predict-shortlist/{r}/{j} - Predict shortlist probability
POST /analysis/skill-gap/{r}/{j}       - Analyze skill gaps
POST /analysis/apply-job/{r}/{j}       - Complete application analysis
GET  /analysis/applications            - List user applications
```

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔍 Key Features Deep Dive

### 1. Job Scraping Engine
- **Multi-source scraping**: Indeed, LinkedIn, Glassdoor
- **Real-time data**: Fresh job listings with background updates
- **Data normalization**: Consistent job data format across sources
- **Skill extraction**: Automatic identification of required skills

### 2. Resume Intelligence
- **Multi-format support**: PDF, DOC, DOCX parsing
- **Content extraction**: Skills, experience, education, projects
- **Contact information**: Email, phone, LinkedIn, GitHub detection
- **Structured data**: JSON-formatted parsed content

### 3. AI-Powered Analysis
- **Resume tailoring**: Job-specific content optimization
- **Shortlist prediction**: ML-based compatibility scoring
- **Skill gap analysis**: Missing skills identification
- **Learning recommendations**: Personalized improvement paths

### 4. Security & Performance
- **JWT authentication**: Secure user sessions
- **Input validation**: Pydantic schema validation
- **File security**: Type validation and safe storage
- **Background processing**: Non-blocking job operations

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest test_main.py::TestAuth
```

## 📈 Performance Considerations

### Optimization Features
- **Database indexing**: Optimized queries for jobs and resumes
- **Background tasks**: Async job scraping and AI processing
- **Caching**: Redis-based session and result caching
- **Connection pooling**: Efficient database connections

### Scaling Options
- **Horizontal scaling**: Load balancer with multiple instances
- **Microservices**: Separate services for scraping, AI, and file processing
- **Cloud deployment**: Google Cloud Run, Kubernetes support

## 🔒 Security Features

- **Password hashing**: bcrypt with salt
- **JWT tokens**: Secure authentication with expiration
- **Input validation**: Comprehensive request validation
- **File type checking**: Safe file upload handling
- **SQL injection prevention**: ORM-based queries
- **CORS configuration**: Controlled cross-origin requests

## 🌐 Production Deployment

### Environment Setup
```bash
# Production environment variables
DATABASE_URL=postgresql://user:pass@host:5432/db
GEMINI_API_KEY=your-gemini-key
REDIS_URL=redis://host:6379
SECRET_KEY=your-secret-key
```

### Docker Production
```bash
# Build and deploy
docker build -t resume-backend .
docker run -p 8000:8000 resume-backend
```

### Cloud Deployment
- **Google Cloud Run**: Serverless container deployment
- **AWS ECS**: Container orchestration
- **Kubernetes**: Scalable container management

## 📝 API Usage Examples

### Complete Workflow Example
```python
import requests

# 1. Register user
response = requests.post("http://localhost:8000/auth/register", json={
    "email": "user@example.com",
    "password": "password",
    "full_name": "John Doe"
})

# 2. Login and get token
response = requests.post("http://localhost:8000/auth/login", data={
    "username": "user@example.com",
    "password": "password"
})
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 3. Search jobs
response = requests.post("http://localhost:8000/jobs/search", 
    json={"keywords": "python developer", "max_results": 10},
    headers=headers
)
jobs = response.json()

# 4. Upload resume
with open("resume.pdf", "rb") as f:
    response = requests.post("http://localhost:8000/resumes/upload",
        files={"file": f},
        headers=headers
    )
resume = response.json()

# 5. Analyze job compatibility
response = requests.post(f"http://localhost:8000/analysis/apply-job/{resume['id']}/{jobs[0]['id']}",
    headers=headers
)
analysis = response.json()
print(f"Shortlist probability: {analysis['shortlist_probability']}%")
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the setup guide in `SETUP_GUIDE.md`#   r e s u m e _ b a c k e n d  
 #   r e s u m e _ b a c k e n d  
 