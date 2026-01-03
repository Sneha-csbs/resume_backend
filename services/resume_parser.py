import PyPDF2
from docx import Document
import re
import json
from typing import Dict, List, Any, Optional
import logging
from io import BytesIO

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        self.skills_keywords = [
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node.js', 'express', 'django', 'flask', 'fastapi', 'spring', 'hibernate',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
            'html', 'css', 'bootstrap', 'tailwind', 'sass', 'less',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
            'pandas', 'numpy', 'matplotlib', 'seaborn', 'jupyter',
            'rest api', 'graphql', 'microservices', 'devops', 'ci/cd',
            'agile', 'scrum', 'jira', 'confluence', 'slack'
        ]
    
    def extract_text_from_pdf(self, file_content: bytes) -> str:
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, file_content: bytes) -> str:
        try:
            doc_file = BytesIO(file_content)
            doc = Document(doc_file)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            return ""
    
    def parse_resume(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        file_extension = filename.lower().split('.')[-1]
        
        if file_extension == 'pdf':
            text = self.extract_text_from_pdf(file_content)
        elif file_extension in ['doc', 'docx']:
            text = self.extract_text_from_docx(file_content)
        else:
            raise ValueError("Unsupported file format")
        
        parsed_data = {
            'raw_text': text,
            'contact_info': self.extract_contact_info(text),
            'skills': self.extract_skills(text),
            'experience': self.extract_experience(text),
            'education': self.extract_education(text),
            'projects': self.extract_projects(text),
            'certifications': self.extract_certifications(text)
        }
        
        return parsed_data
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        contact_info = {}
        
        # Email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact_info['email'] = email_match.group()
        
        # Phone
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact_info['phone'] = phone_match.group()
        
        # LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            contact_info['linkedin'] = linkedin_match.group()
        
        # GitHub
        github_pattern = r'github\.com/[\w-]+'
        github_match = re.search(github_pattern, text, re.IGNORECASE)
        if github_match:
            contact_info['github'] = github_match.group()
        
        return contact_info
    
    def extract_skills(self, text: str) -> List[str]:
        found_skills = []
        text_lower = text.lower()
        
        for skill in self.skills_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        # Extract skills from skills section
        skills_section_pattern = r'(?i)skills?\s*:?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*:|\n\s*\n|$)'
        skills_match = re.search(skills_section_pattern, text, re.DOTALL)
        
        if skills_match:
            skills_text = skills_match.group(1)
            # Split by common delimiters
            additional_skills = re.split(r'[,•\n\t|]', skills_text)
            for skill in additional_skills:
                skill = skill.strip()
                if skill and len(skill) > 2 and skill not in found_skills:
                    found_skills.append(skill)
        
        return list(set(found_skills))
    
    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        experience = []
        
        # Pattern to match experience entries
        exp_pattern = r'(?i)(.*?)\s*(?:at|@)\s*(.*?)\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*(?:at|@)|$)'
        
        # Look for experience section
        exp_section_pattern = r'(?i)(?:experience|work\s+experience|employment)\s*:?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*:|\n\s*\n|$)'
        exp_section_match = re.search(exp_section_pattern, text, re.DOTALL)
        
        if exp_section_match:
            exp_text = exp_section_match.group(1)
            
            # Split by date patterns or job titles
            job_entries = re.split(r'\n(?=\d{4}|\w+\s+\d{4})', exp_text)
            
            for entry in job_entries:
                if len(entry.strip()) > 20:  # Filter out short entries
                    lines = entry.strip().split('\n')
                    if len(lines) >= 2:
                        job_data = {
                            'title': lines[0].strip(),
                            'company': lines[1].strip() if len(lines) > 1 else '',
                            'duration': self.extract_duration(entry),
                            'description': '\n'.join(lines[2:]) if len(lines) > 2 else ''
                        }
                        experience.append(job_data)
        
        return experience
    
    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        education = []
        
        # Look for education section
        edu_pattern = r'(?i)education\s*:?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*:|\n\s*\n|$)'
        edu_match = re.search(edu_pattern, text, re.DOTALL)
        
        if edu_match:
            edu_text = edu_match.group(1)
            
            # Common degree patterns
            degree_patterns = [
                r'(Bachelor|Master|PhD|B\.S\.|M\.S\.|B\.A\.|M\.A\.|B\.Tech|M\.Tech).*?(?=\n|$)',
                r'(Diploma|Certificate).*?(?=\n|$)'
            ]
            
            for pattern in degree_patterns:
                matches = re.findall(pattern, edu_text, re.IGNORECASE)
                for match in matches:
                    edu_data = {
                        'degree': match.strip(),
                        'institution': '',
                        'year': self.extract_year(match)
                    }
                    education.append(edu_data)
        
        return education
    
    def extract_projects(self, text: str) -> List[Dict[str, Any]]:
        projects = []
        
        # Look for projects section
        proj_pattern = r'(?i)projects?\s*:?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*:|\n\s*\n|$)'
        proj_match = re.search(proj_pattern, text, re.DOTALL)
        
        if proj_match:
            proj_text = proj_match.group(1)
            
            # Split by bullet points or project names
            project_entries = re.split(r'\n(?=•|\*|-|\d+\.)', proj_text)
            
            for entry in project_entries:
                if len(entry.strip()) > 10:
                    lines = entry.strip().split('\n')
                    proj_data = {
                        'name': lines[0].strip().lstrip('•*-0123456789. '),
                        'description': '\n'.join(lines[1:]) if len(lines) > 1 else '',
                        'technologies': self.extract_technologies_from_text(entry)
                    }
                    projects.append(proj_data)
        
        return projects
    
    def extract_certifications(self, text: str) -> List[str]:
        certifications = []
        
        # Look for certifications section
        cert_pattern = r'(?i)certifications?\s*:?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*:|\n\s*\n|$)'
        cert_match = re.search(cert_pattern, text, re.DOTALL)
        
        if cert_match:
            cert_text = cert_match.group(1)
            cert_lines = cert_text.split('\n')
            
            for line in cert_lines:
                line = line.strip().lstrip('•*-')
                if line and len(line) > 5:
                    certifications.append(line)
        
        return certifications
    
    def extract_duration(self, text: str) -> str:
        # Extract date ranges like "Jan 2020 - Dec 2022"
        date_pattern = r'(\w+\s+\d{4}\s*-\s*\w+\s+\d{4}|\d{4}\s*-\s*\d{4}|\w+\s+\d{4}\s*-\s*Present)'
        match = re.search(date_pattern, text, re.IGNORECASE)
        return match.group() if match else ''
    
    def extract_year(self, text: str) -> str:
        year_pattern = r'\b(19|20)\d{2}\b'
        match = re.search(year_pattern, text)
        return match.group() if match else ''
    
    def extract_technologies_from_text(self, text: str) -> List[str]:
        technologies = []
        text_lower = text.lower()
        
        for skill in self.skills_keywords:
            if skill.lower() in text_lower:
                technologies.append(skill)
        
        return technologies

resume_parser = ResumeParser()