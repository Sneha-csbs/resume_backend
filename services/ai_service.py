import google.generativeai as genai
import json
from typing import Dict, List, Any, Optional
import logging
from config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def tailor_resume(self, resume_data: Dict[str, Any], job_description: str, additional_skills: List[str] = None) -> Dict[str, Any]:
        """Tailor resume content to match job requirements"""
        
        prompt = f"""
        You are an expert resume writer. Tailor the following resume to match the job description.
        
        STRICT RULES:
        1. DO NOT add fake skills, experience, or qualifications
        2. Only rephrase and reorganize existing content
        3. Highlight relevant skills and experience
        4. Use keywords from job description where appropriate
        5. Maintain truthfulness and accuracy
        
        Resume Data:
        {json.dumps(resume_data, indent=2)}
        
        Job Description:
        {job_description}
        
        Additional Skills to Consider (if applicable):
        {additional_skills or []}
        
        Return a JSON response with:
        {{
            "tailored_content": {{
                "summary": "Professional summary tailored to the job",
                "skills": ["list of relevant skills from resume"],
                "experience": [{{
                    "title": "job title",
                    "company": "company name",
                    "duration": "duration",
                    "description": "tailored description emphasizing relevant aspects"
                }}],
                "projects": [{{
                    "name": "project name",
                    "description": "tailored project description",
                    "technologies": ["relevant technologies"]
                }}]
            }},
            "modifications_made": ["list of changes made"],
            "relevance_score": 85
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text)
            return result
        except Exception as e:
            logger.error(f"Error tailoring resume: {e}")
            return {
                "tailored_content": resume_data,
                "modifications_made": ["Error occurred during tailoring"],
                "relevance_score": 0
            }
    
    def predict_shortlist_probability(self, resume_data: Dict[str, Any], job_description: str) -> Dict[str, Any]:
        """Predict probability of getting shortlisted"""
        
        prompt = f"""
        Analyze the resume against the job description and predict shortlisting probability.
        
        Resume Data:
        {json.dumps(resume_data, indent=2)}
        
        Job Description:
        {job_description}
        
        Provide analysis in JSON format:
        {{
            "probability_score": 75,
            "confidence_level": "High/Medium/Low",
            "key_factors": [
                {{
                    "factor": "Relevant experience",
                    "impact": "Positive/Negative",
                    "weight": 0.3,
                    "description": "Detailed explanation"
                }}
            ],
            "matching_skills": ["skill1", "skill2"],
            "missing_skills": ["skill1", "skill2"],
            "experience_match": "Strong/Moderate/Weak",
            "recommendations": ["specific recommendations"]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text)
            return result
        except Exception as e:
            logger.error(f"Error predicting shortlist probability: {e}")
            return {
                "probability_score": 0,
                "confidence_level": "Low",
                "key_factors": [],
                "matching_skills": [],
                "missing_skills": [],
                "experience_match": "Weak",
                "recommendations": ["Error occurred during analysis"]
            }
    
    def analyze_skill_gaps(self, resume_data: Dict[str, Any], job_description: str) -> Dict[str, Any]:
        """Analyze skill gaps and provide learning recommendations"""
        
        prompt = f"""
        Analyze skill gaps between the resume and job requirements.
        
        Resume Data:
        {json.dumps(resume_data, indent=2)}
        
        Job Description:
        {job_description}
        
        Provide detailed skill gap analysis in JSON format:
        {{
            "missing_skills": [
                {{
                    "skill": "Python",
                    "importance": "High/Medium/Low",
                    "category": "Programming/Framework/Tool/Soft Skill",
                    "learning_priority": 1,
                    "estimated_learning_time": "2-4 weeks"
                }}
            ],
            "weak_skills": [
                {{
                    "skill": "Machine Learning",
                    "current_level": "Beginner/Intermediate",
                    "required_level": "Advanced",
                    "improvement_needed": "Significant/Moderate/Minor"
                }}
            ],
            "learning_recommendations": [
                {{
                    "skill": "Python",
                    "resources": [
                        {{
                            "platform": "Coursera",
                            "course": "Python for Everybody",
                            "url": "https://coursera.org/...",
                            "duration": "4 weeks",
                            "cost": "Free/Paid"
                        }}
                    ],
                    "practice_projects": ["Build a web scraper", "Create a REST API"]
                }}
            ],
            "overall_gap_score": 65,
            "improvement_timeline": "3-6 months"
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text)
            return result
        except Exception as e:
            logger.error(f"Error analyzing skill gaps: {e}")
            return {
                "missing_skills": [],
                "weak_skills": [],
                "learning_recommendations": [],
                "overall_gap_score": 0,
                "improvement_timeline": "Unknown"
            }
    
    def generate_rejection_reasons(self, resume_data: Dict[str, Any], job_description: str) -> List[str]:
        """Generate likely rejection reasons and improvement suggestions"""
        
        prompt = f"""
        Based on the resume and job description, identify potential rejection reasons and improvement suggestions.
        
        Resume Data:
        {json.dumps(resume_data, indent=2)}
        
        Job Description:
        {job_description}
        
        Provide response in JSON format:
        {{
            "likely_rejection_reasons": [
                "Lack of specific technology experience",
                "Insufficient years of experience",
                "Missing required certifications"
            ],
            "improvement_suggestions": [
                "Gain hands-on experience with required technologies",
                "Obtain relevant certifications",
                "Build portfolio projects demonstrating skills"
            ],
            "quick_wins": [
                "Update LinkedIn profile",
                "Add relevant keywords to resume",
                "Complete online courses in missing skills"
            ],
            "long_term_improvements": [
                "Gain 2+ years experience in required domain",
                "Lead a project using required technologies",
                "Obtain advanced certifications"
            ]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text)
            return result
        except Exception as e:
            logger.error(f"Error generating rejection reasons: {e}")
            return {
                "likely_rejection_reasons": ["Error occurred during analysis"],
                "improvement_suggestions": [],
                "quick_wins": [],
                "long_term_improvements": []
            }
    
    def generate_project_recommendations(self, missing_skills: List[str], experience_level: str) -> List[Dict[str, Any]]:
        """Generate project recommendations to fill skill gaps"""
        
        prompt = f"""
        Generate project recommendations to help learn these missing skills: {missing_skills}
        Experience level: {experience_level}
        
        Provide response in JSON format:
        {{
            "projects": [
                {{
                    "name": "E-commerce API",
                    "description": "Build a REST API for an e-commerce platform",
                    "skills_covered": ["Python", "FastAPI", "PostgreSQL"],
                    "difficulty": "Beginner/Intermediate/Advanced",
                    "estimated_time": "2-3 weeks",
                    "key_features": ["User authentication", "Product catalog", "Order management"],
                    "learning_outcomes": ["API design", "Database modeling", "Authentication"]
                }}
            ]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text)
            return result.get("projects", [])
        except Exception as e:
            logger.error(f"Error generating project recommendations: {e}")
            return []

ai_service = AIService()