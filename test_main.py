import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from config import get_db, Base
import tempfile
import os

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user():
    return {
        "email": "test@example.com",
        "password": "testpassword",
        "full_name": "Test User"
    }

@pytest.fixture
def auth_headers(client, test_user):
    # Register user
    client.post("/auth/register", json=test_user)
    
    # Login and get token
    response = client.post("/auth/login", data={
        "username": test_user["email"],
        "password": test_user["password"]
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

class TestAuth:
    def test_register_user(self, client, test_user):
        response = client.post("/auth/register", json=test_user)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user["email"]
        assert data["full_name"] == test_user["full_name"]
        assert "id" in data

    def test_register_duplicate_email(self, client, test_user):
        # Register first user
        client.post("/auth/register", json=test_user)
        
        # Try to register again with same email
        response = client.post("/auth/register", json=test_user)
        assert response.status_code == 400

    def test_login_success(self, client, test_user):
        # Register user first
        client.post("/auth/register", json=test_user)
        
        # Login
        response = client.post("/auth/login", data={
            "username": test_user["email"],
            "password": test_user["password"]
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, client, test_user):
        response = client.post("/auth/login", data={
            "username": test_user["email"],
            "password": "wrongpassword"
        })
        assert response.status_code == 401

class TestJobs:
    def test_search_jobs(self, client, auth_headers):
        search_data = {
            "keywords": "python developer",
            "location": "New York",
            "max_results": 10
        }
        response = client.post("/jobs/search", json=search_data, headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_jobs(self, client):
        response = client.get("/jobs/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

class TestResumes:
    def test_upload_resume_pdf(self, client, auth_headers):
        # Create a dummy PDF file
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_file:
            tmp_file.write(b"Dummy PDF content")
            tmp_file_path = tmp_file.name

        try:
            with open(tmp_file_path, "rb") as f:
                response = client.post(
                    "/resumes/upload",
                    files={"file": ("test_resume.pdf", f, "application/pdf")},
                    headers=auth_headers
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["filename"] == "test_resume.pdf"
            assert "parsed_content" in data
        finally:
            os.unlink(tmp_file_path)

    def test_upload_invalid_file_type(self, client, auth_headers):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp_file:
            tmp_file.write(b"Text content")
            tmp_file_path = tmp_file.name

        try:
            with open(tmp_file_path, "rb") as f:
                response = client.post(
                    "/resumes/upload",
                    files={"file": ("test.txt", f, "text/plain")},
                    headers=auth_headers
                )
            
            assert response.status_code == 400
        finally:
            os.unlink(tmp_file_path)

    def test_list_resumes(self, client, auth_headers):
        response = client.get("/resumes/", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)

class TestAnalysis:
    def test_predict_shortlist_unauthorized(self, client):
        response = client.post("/analysis/predict-shortlist/1/1")
        assert response.status_code == 401

    def test_skill_gap_analysis_unauthorized(self, client):
        response = client.post("/analysis/skill-gap/1/1")
        assert response.status_code == 401

class TestHealthCheck:
    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

# Integration Tests
class TestIntegration:
    def test_complete_workflow(self, client, test_user):
        # 1. Register user
        response = client.post("/auth/register", json=test_user)
        assert response.status_code == 200

        # 2. Login
        response = client.post("/auth/login", data={
            "username": test_user["email"],
            "password": test_user["password"]
        })
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Search jobs
        search_data = {"keywords": "python", "max_results": 5}
        response = client.post("/jobs/search", json=search_data, headers=headers)
        assert response.status_code == 200

        # 4. Upload resume
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_file:
            tmp_file.write(b"Dummy resume content")
            tmp_file_path = tmp_file.name

        try:
            with open(tmp_file_path, "rb") as f:
                response = client.post(
                    "/resumes/upload",
                    files={"file": ("resume.pdf", f, "application/pdf")},
                    headers=headers
                )
            assert response.status_code == 200
        finally:
            os.unlink(tmp_file_path)

if __name__ == "__main__":
    pytest.main([__file__])