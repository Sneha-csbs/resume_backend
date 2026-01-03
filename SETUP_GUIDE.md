# Resume Automation Backend Setup Guide

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Redis (for background tasks)
- Chrome/Chromium (for web scraping)

## Installation

1. **Clone and Setup Environment**
```bash
cd d:\backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Database Setup**
```bash
# Create PostgreSQL database
createdb resume_automation

# Copy environment file
copy .env.example .env
# Edit .env with your database credentials
```

3. **Environment Variables**
Edit `.env` file:
```
DATABASE_URL=postgresql://username:password@localhost:5432/resume_automation
GEMINI_API_KEY=your-gemini-api-key
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GOOGLE_CLOUD_STORAGE_BUCKET=your-bucket-name
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
```

4. **Database Migration**
```bash
# Initialize Alembic
alembic init alembic

# Create and run migrations
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

5. **Create Upload Directories**
```bash
mkdir uploads
mkdir uploads\resumes
```

## Running the Application

### Development
```bash
python main.py
# or
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Testing

Access the interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Google Cloud Setup

1. **Create Google Cloud Project**
2. **Enable APIs**
   - Cloud Storage API
   - Vertex AI API (for Gemini)

3. **Create Service Account**
   - Download JSON key file
   - Set GOOGLE_APPLICATION_CREDENTIALS path

4. **Create Storage Bucket**
```bash
gsutil mb gs://your-bucket-name
```

## Background Tasks Setup

1. **Install Redis**
```bash
# Windows (using Chocolatey)
choco install redis-64

# Start Redis
redis-server
```

2. **Start Celery Worker**
```bash
celery -A main.celery worker --loglevel=info
```

## Monitoring and Logging

Logs are configured to output to console. For production:

1. **Configure Log Files**
```python
import logging
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)
```

2. **Health Check Endpoint**
```
GET /health
```

## Security Considerations

1. **Environment Variables**
   - Never commit .env files
   - Use strong SECRET_KEY
   - Rotate API keys regularly

2. **Database Security**
   - Use connection pooling
   - Enable SSL for production
   - Regular backups

3. **File Upload Security**
   - Validate file types
   - Scan for malware
   - Limit file sizes

4. **API Security**
   - Rate limiting
   - CORS configuration
   - Input validation

## Performance Optimization

1. **Database Indexing**
```sql
CREATE INDEX idx_jobs_title ON jobs(title);
CREATE INDEX idx_jobs_company ON jobs(company);
CREATE INDEX idx_resumes_user_id ON resumes(user_id);
```

2. **Caching**
   - Redis for session storage
   - Cache job search results
   - Cache AI responses

3. **Background Processing**
   - Async job scraping
   - Queue resume processing
   - Batch AI requests

## Troubleshooting

### Common Issues

1. **Database Connection Error**
```
Check DATABASE_URL format
Ensure PostgreSQL is running
Verify credentials
```

2. **File Upload Issues**
```
Check upload directory permissions
Verify file size limits
Ensure supported file types
```

3. **AI Service Errors**
```
Verify API keys
Check rate limits
Monitor API quotas
```

4. **Web Scraping Issues**
```
Update Chrome driver
Check website structure changes
Implement retry logic
```

### Debug Mode
```bash
export DEBUG=True
python main.py
```

## Scaling Considerations

1. **Horizontal Scaling**
   - Load balancer
   - Multiple app instances
   - Database read replicas

2. **Microservices Architecture**
   - Separate job scraping service
   - Dedicated AI service
   - File processing service

3. **Cloud Deployment**
   - Google Cloud Run
   - Kubernetes
   - Docker containers