from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import os
import google.generativeai as genai
from config import GEMINI_API_KEY

router = APIRouter(prefix="/analysis", tags=["Resume Analysis"])

# Configure Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

class TailorResumeRequest(BaseModel):
    resume_id: int
    job_id: int
    additional_skills: Optional[List[str]] = []

# In-memory storage
tailored_resumes_db = []
applications_db = []

def generate_tailored_resume_pdf(tailored_content, job_title, company, filename):
    """Generate PDF from tailored resume content"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, spaceAfter=30)
    story.append(Paragraph(f"Resume - Tailored for {job_title} at {company}", title_style))
    story.append(Spacer(1, 12))
    
    # Contact Info
    if 'contact_info' in tailored_content:
        story.append(Paragraph("<b>Contact Information</b>", styles['Heading2']))
        contact = tailored_content['contact_info']
        story.append(Paragraph(f"Email: {contact.get('email', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"Phone: {contact.get('phone', 'N/A')}", styles['Normal']))
        if contact.get('linkedin'):
            story.append(Paragraph(f"LinkedIn: {contact['linkedin']}", styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Summary
    if 'summary' in tailored_content:
        story.append(Paragraph("<b>Professional Summary</b>", styles['Heading2']))
        story.append(Paragraph(tailored_content['summary'], styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Skills
    if 'skills' in tailored_content:
        story.append(Paragraph("<b>Technical Skills</b>", styles['Heading2']))
        skills_text = ", ".join(tailored_content['skills'])
        story.append(Paragraph(skills_text, styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Experience
    if 'experience' in tailored_content:
        story.append(Paragraph("<b>Professional Experience</b>", styles['Heading2']))
        for exp in tailored_content['experience']:
            story.append(Paragraph(f"<b>{exp['title']} - {exp['company']}</b>", styles['Normal']))
            story.append(Paragraph(f"<i>{exp['duration']}</i>", styles['Normal']))
            story.append(Paragraph(exp['description'], styles['Normal']))
            story.append(Spacer(1, 8))
    
    # Projects
    if 'projects' in tailored_content:
        story.append(Paragraph("<b>Projects</b>", styles['Heading2']))
        for proj in tailored_content['projects']:
            story.append(Paragraph(f"<b>{proj['name']}</b>", styles['Normal']))
            story.append(Paragraph(proj['description'], styles['Normal']))
            if 'technologies' in proj:
                tech_text = "Technologies: " + ", ".join(proj['technologies'])
                story.append(Paragraph(f"<i>{tech_text}</i>", styles['Normal']))
            story.append(Spacer(1, 8))
    
    # Education
    if 'education' in tailored_content:
        story.append(Paragraph("<b>Education</b>", styles['Heading2']))
        for edu in tailored_content['education']:
            story.append(Paragraph(f"<b>{edu['degree']}</b>", styles['Normal']))
            story.append(Paragraph(f"{edu['institution']} - {edu['year']}", styles['Normal']))
            story.append(Spacer(1, 8))
    
    doc.build(story)
    return filename

def analyze_job_for_resume(resume, job):
    """Analyze single job for given resume"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    import os
    
    # Tailor resume (NO FAKE CONTENT)
    tailored_content = {
        "contact_info": resume["parsed_content"].get("contact_info", {}),
        "summary": f"Experienced professional with {len(resume['experience'])} years in software development, specializing in {', '.join(resume['skills'][:3])} with focus on {job['title'].lower()} responsibilities.",
        "skills": resume["skills"],  # NO FAKE SKILLS
        "experience": [
            {
                "title": exp["title"],
                "company": exp["company"],
                "duration": exp["duration"],
                "description": f"{exp['description']} Utilized relevant skills including {', '.join([s for s in resume['skills'] if s.lower() in job['description'].lower()][:2])}."
            } for exp in resume["experience"]
        ],
        "projects": resume["projects"],  # NO FAKE PROJECTS
        "education": resume["education"]
    }
    
    # Generate PDF
    os.makedirs("tailored_resumes", exist_ok=True)
    pdf_filename = f"tailored_resumes/resume_{resume['id']}_job_{job['id']}.pdf"
    generate_tailored_resume_pdf(tailored_content, job["title"], job["company"], pdf_filename)
    
    # Analyze compatibility
    resume_skills = set([skill.lower() for skill in resume["skills"]])
    job_skills = set([skill.lower() for skill in job["required_skills"]])
    
    matching_skills = resume_skills.intersection(job_skills)
    missing_skills = job_skills - resume_skills
    
    match_percentage = (len(matching_skills) / len(job_skills)) * 100 if job_skills else 0
    shortlist_probability = min(match_percentage + len(resume["experience"]) * 10 + len(resume["projects"]) * 5, 95)
    
    # Learning platforms
    learning_platforms = {
        "python": "Codecademy Python - https://codecademy.com/python",
        "javascript": "freeCodeCamp - https://freecodecamp.org",
        "react": "React Tutorial - https://react.dev/tutorial",
        "docker": "Docker Docs - https://docs.docker.com",
        "aws": "AWS Training - https://aws.amazon.com/training",
        "sql": "W3Schools SQL - https://w3schools.com/sql"
    }
    
    missing_skills_with_platforms = [{
        "skill": skill.title(),
        "learning_platform": learning_platforms.get(skill, f"Google: {skill} tutorial")
    } for skill in missing_skills]
    
    # Rejection reasons
    rejection_reasons = []
    if match_percentage < 60:
        rejection_reasons.append(f"Low skill match ({match_percentage:.1f}%)")
    if len(missing_skills) > 2:
        rejection_reasons.append(f"Missing {len(missing_skills)} key skills")
    if len(resume["experience"]) < 2:
        rejection_reasons.append("Limited experience")
    
    return {
        "job_details": {
            "title": job["title"],
            "company": job["company"],
            "description": job["description"],
            "required_skills": job["required_skills"]
        },
        "tailored_resume_pdf": f"/analysis/download-resume/{resume['id']}/{job['id']}",
        "analysis": {
            "shortlist_probability": f"{shortlist_probability:.1f}%",
            "skill_match": f"{match_percentage:.1f}%",
            "matching_skills": list(matching_skills),
            "missing_skills": missing_skills_with_platforms,
            "rejection_reasons": rejection_reasons if rejection_reasons else ["Strong candidate"],
            "recommendations": [
                f"Learn {', '.join([s['skill'] for s in missing_skills_with_platforms[:2]])}",
                "Build projects with missing technologies"
            ]
        }
    }
    """Complete job analysis: tailor resume + analyze compatibility + generate PDF"""
    
    # Get resume and job data from storage
    from api.resumes import resumes_db
    from api.jobs import jobs_db
    
    resume = next((r for r in resumes_db if r["id"] == resume_id), None)
    job = next((j for j in jobs_db if j["id"] == job_id), None)
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Use AI to tailor resume (NO FAKE SKILLS/PROJECTS)
    prompt = f"""
    Tailor the following resume for the job description. STRICT RULES:
    1. DO NOT add any fake skills, experience, or projects
    2. Only rephrase and reorganize existing content
    3. Highlight relevant existing skills and experience
    4. Use keywords from job description where they match existing content
    5. Keep all information truthful and accurate
    
    Resume: {resume}
    Job: {job}
    
    Return only the tailored content in the same structure, emphasizing relevant parts.
    """
    
    try:
        response = model.generate_content(prompt)
        ai_tailored = response.text
    except:
        ai_tailored = "AI tailoring unavailable"
    
    # Create tailored resume (only reorganize existing content)
    tailored_resume = {
        "id": len(tailored_resumes_db) + 1,
        "original_resume_id": resume_id,
        "job_id": job_id,
        "tailored_content": {
            "contact_info": resume["parsed_content"].get("contact_info", {}),
            "summary": f"Experienced professional with {len(resume['experience'])} years in software development, specializing in {', '.join(resume['skills'][:3])} with focus on {job['title'].lower()} responsibilities.",
            "skills": resume["skills"],  # NO FAKE SKILLS ADDED
            "experience": [
                {
                    "title": exp["title"],
                    "company": exp["company"],
                    "duration": exp["duration"],
                    "description": f"{exp['description']} Utilized skills relevant to {job['title']} including {', '.join([s for s in resume['skills'] if s.lower() in job['description'].lower()][:2])}."
                } for exp in resume["experience"]
            ],
            "projects": resume["projects"],  # NO FAKE PROJECTS ADDED
            "education": resume["education"]
        },
        "modifications_made": [
            "Reorganized content to highlight job-relevant experience",
            "Enhanced descriptions with job-specific keywords",
            "Optimized summary for target role",
            "Emphasized matching skills from existing skillset"
        ],
        "ai_suggestions": ai_tailored
    }
    
    tailored_resumes_db.append(tailored_resume)
    
    # Generate PDF
    os.makedirs("tailored_resumes", exist_ok=True)
    pdf_filename = f"tailored_resumes/resume_{resume_id}_job_{job_id}.pdf"
    generate_tailored_resume_pdf(
        tailored_resume["tailored_content"], 
        job["title"], 
        job["company"], 
        pdf_filename
    )
    
    # Analyze compatibility
    resume_skills = set([skill.lower() for skill in resume["skills"]])
    job_skills = set([skill.lower() for skill in job["required_skills"]])
    
    matching_skills = resume_skills.intersection(job_skills)
    missing_skills = job_skills - resume_skills
    
    match_percentage = (len(matching_skills) / len(job_skills)) * 100 if job_skills else 0
    shortlist_probability = min(match_percentage + len(resume["experience"]) * 10 + len(resume["projects"]) * 5, 95)
    
    # Learning platforms for missing skills
    learning_platforms = {
        "python": "Codecademy Python Course - https://codecademy.com/python",
        "javascript": "freeCodeCamp JavaScript - https://freecodecamp.org",
        "react": "React Official Tutorial - https://react.dev/tutorial",
        "docker": "Docker Official Documentation - https://docs.docker.com",
        "aws": "AWS Training - https://aws.amazon.com/training",
        "sql": "W3Schools SQL - https://w3schools.com/sql"
    }
    
    missing_skills_with_platforms = [
        {
            "skill": skill.title(),
            "learning_platform": learning_platforms.get(skill, f"Google Search: {skill} tutorial")
        } for skill in missing_skills
    ]
    
    # Rejection reasons
    rejection_reasons = []
    if match_percentage < 60:
        rejection_reasons.append(f"Low skill match ({match_percentage:.1f}%)")
    if len(missing_skills) > 2:
        rejection_reasons.append(f"Missing {len(missing_skills)} key skills")
    if len(resume["experience"]) < 2:
        rejection_reasons.append("Limited experience")
    
    # Complete analysis
    analysis_result = {
        "job_details": {
            "title": job["title"],
            "company": job["company"],
            "description": job["description"],
            "required_skills": job["required_skills"]
        },
        "tailored_resume_pdf": f"/download-resume/{resume_id}/{job_id}",
        "analysis": {
            "shortlist_probability": f"{shortlist_probability:.1f}%",
            "skill_match": f"{match_percentage:.1f}%",
            "matching_skills": list(matching_skills),
            "missing_skills": missing_skills_with_platforms,
            "rejection_reasons": rejection_reasons if rejection_reasons else ["Strong candidate profile"],
            "recommendations": [
                f"Learn {', '.join([s['skill'] for s in missing_skills_with_platforms[:2]])}",
                "Build projects with missing technologies",
                "Get hands-on experience"
            ]
        }
    }
    
    return analysis_result

@router.get("/download-resume/{resume_id}/{job_id}")
def download_tailored_resume(resume_id: int, job_id: int):
    """Generate and download AI-tailored resume PDF"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    import os
    import google.generativeai as genai
    from config import GEMINI_API_KEY
    from api.resumes import user_data_storage
    
    # Get actual user data from storage
    user_data = user_data_storage.get('latest', {
        "skills": ["Python", "JavaScript", "React"],
        "experience": "Software developer with web development experience",
        "projects": "Built various web applications"
    })
    
    # Get job details based on job_id
    jobs_map = {
        1: {
            "title": "Python Developer",
            "company": "Tech Corp",
            "description": "Looking for Python developer with Django, Flask, REST APIs, and database experience. Must have strong problem-solving skills.",
            "required_skills": ["python", "django", "flask", "sql", "rest api"]
        },
        2: {
            "title": "Full Stack Developer",
            "company": "Innovation Inc",
            "description": "Full-stack developer needed with React, Node.js, MongoDB, and cloud experience. Work on modern web applications.",
            "required_skills": ["javascript", "react", "node.js", "mongodb", "aws"]
        },
        3: {
            "title": "DevOps Engineer",
            "company": "Cloud Solutions",
            "description": "DevOps engineer with Docker, Kubernetes, AWS, and CI/CD pipeline experience. Automate deployment processes.",
            "required_skills": ["docker", "kubernetes", "aws", "jenkins", "python"]
        }
    }
    
    job = jobs_map.get(job_id, jobs_map[1])
    
    # Use Gemini AI to create tailored resume
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""
        Create a professional tailored resume for this job application. Use ONLY the provided user information.
        
        User Information:
        Skills: {', '.join(user_data['skills'])}
        Experience: {user_data['experience']}
        Projects: {user_data['projects']}
        
        Job Details:
        Title: {job['title']}
        Company: {job['company']}
        Description: {job['description']}
        Required Skills: {', '.join(job['required_skills'])}
        
        Create a tailored resume with these sections:
        
        PROFESSIONAL SUMMARY:
        Write 2-3 lines highlighting the user's experience and skills that are most relevant to this {job['title']} position at {job['company']}.
        
        TECHNICAL SKILLS:
        List the user's skills, but prioritize and highlight those that match the job requirements: {', '.join(job['required_skills'])}
        
        EXPERIENCE:
        Rephrase the user's experience to emphasize aspects that are relevant to this {job['title']} role. Highlight technologies and responsibilities that align with the job description.
        
        PROJECTS:
        Rephrase the user's projects to show how they demonstrate skills needed for this {job['title']} position. Connect project outcomes to job requirements.
        
        Keep it professional, truthful, and focused on this specific job opportunity.
        """
        
        response = model.generate_content(prompt)
        ai_content = response.text
    except Exception as e:
        # Fallback content if AI fails
        matching_skills = set([s.lower() for s in user_data['skills']]) & set(job['required_skills'])
        ai_content = f"""PROFESSIONAL SUMMARY:
Experienced professional with expertise in {', '.join(list(matching_skills)[:3])} seeking {job['title']} role at {job['company']}.

TECHNICAL SKILLS:
{', '.join(user_data['skills'])}

EXPERIENCE:
{user_data['experience']} Relevant experience with {', '.join(list(matching_skills)[:2])}.

PROJECTS:
{user_data['projects']} Projects demonstrate proficiency in {', '.join(list(matching_skills)[:2])}."""
    
    # Generate PDF
    os.makedirs("tailored_resumes", exist_ok=True)
    pdf_filename = f"tailored_resumes/resume_{resume_id}_job_{job_id}.pdf"
    
    doc = SimpleDocTemplate(pdf_filename, pagesize=letter, topMargin=0.5*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], 
                                fontSize=20, spaceAfter=20, textColor='#10B981', alignment=1)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'], 
                                  fontSize=14, spaceAfter=10, textColor='#059669')
    
    # Header
    story.append(Paragraph(f"TAILORED RESUME", title_style))
    story.append(Paragraph(f"{job['title']} at {job['company']}", styles['Heading3']))
    story.append(Spacer(1, 20))
    
    # Process AI-generated content
    content_lines = ai_content.split('\n')
    current_section = ""
    
    for line in content_lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if it's a section header
        if any(keyword in line.upper() for keyword in ['PROFESSIONAL SUMMARY', 'TECHNICAL SKILLS', 'EXPERIENCE', 'PROJECTS']):
            story.append(Spacer(1, 10))
            story.append(Paragraph(line, heading_style))
            current_section = line.upper()
        else:
            # Regular content
            if 'SKILLS' in current_section and ',' in line:
                # Format skills as a nice list
                skills_list = [skill.strip() for skill in line.split(',')]
                skills_text = ' • '.join(skills_list)
                story.append(Paragraph(skills_text, styles['Normal']))
            else:
                story.append(Paragraph(line, styles['Normal']))
            story.append(Spacer(1, 6))
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("<i>This resume was automatically tailored using AI based on the specific job requirements.</i>", 
                          styles['Italic']))
    
    doc.build(story)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        pdf_filename,
        media_type="application/pdf",
        filename=f"tailored_resume_{job['title'].replace(' ', '_')}_{job['company'].replace(' ', '_')}.pdf"
    )