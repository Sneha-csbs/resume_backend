import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class JobScraper:
    def __init__(self):
        self.chrome_options = Options()
        self.chrome_options.add_argument("--headless")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
    
    def scrape_indeed_jobs(self, keywords: str, location: str = "", max_results: int = 50) -> List[Dict]:
        jobs = []
        try:
            driver = webdriver.Chrome(options=self.chrome_options)
            base_url = "https://www.indeed.com/jobs"
            params = f"?q={keywords.replace(' ', '+')}&l={location.replace(' ', '+')}"
            
            driver.get(base_url + params)
            time.sleep(3)
            
            job_cards = driver.find_elements(By.CSS_SELECTOR, "[data-jk]")
            
            for i, card in enumerate(job_cards[:max_results]):
                try:
                    title_elem = card.find_element(By.CSS_SELECTOR, "h2 a span")
                    company_elem = card.find_element(By.CSS_SELECTOR, "[data-testid='company-name']")
                    link_elem = card.find_element(By.CSS_SELECTOR, "h2 a")
                    
                    job_link = "https://www.indeed.com" + link_elem.get_attribute("href")
                    
                    # Get job description
                    driver.execute_script("window.open('');")
                    driver.switch_to.window(driver.window_handles[1])
                    driver.get(job_link)
                    time.sleep(2)
                    
                    try:
                        description_elem = driver.find_element(By.CSS_SELECTOR, "[data-testid='jobsearch-jobDescriptionText']")
                        description = description_elem.text
                    except:
                        description = "Description not available"
                    
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    
                    job = {
                        "title": title_elem.text,
                        "company": company_elem.text,
                        "role": title_elem.text,
                        "link": job_link,
                        "description": description,
                        "source": "Indeed",
                        "scraped_at": datetime.now()
                    }
                    jobs.append(job)
                    
                except Exception as e:
                    logger.error(f"Error scraping job {i}: {e}")
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error scraping Indeed: {e}")
        
        return jobs
    
    def scrape_linkedin_jobs(self, keywords: str, location: str = "", max_results: int = 50) -> List[Dict]:
        jobs = []
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            search_url = f"https://www.linkedin.com/jobs/search?keywords={keywords}&location={location}"
            
            response = requests.get(search_url, headers=headers)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job-search-card')[:max_results]
            
            for card in job_cards:
                try:
                    title_elem = card.find('h3', class_='base-search-card__title')
                    company_elem = card.find('h4', class_='base-search-card__subtitle')
                    link_elem = card.find('a', class_='base-card__full-link')
                    
                    if title_elem and company_elem and link_elem:
                        job = {
                            "title": title_elem.text.strip(),
                            "company": company_elem.text.strip(),
                            "role": title_elem.text.strip(),
                            "link": link_elem.get('href'),
                            "description": "LinkedIn job description",
                            "source": "LinkedIn",
                            "scraped_at": datetime.now()
                        }
                        jobs.append(job)
                        
                except Exception as e:
                    logger.error(f"Error parsing LinkedIn job: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {e}")
        
        return jobs
    
    def extract_skills_from_description(self, description: str) -> List[str]:
        common_skills = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql', 'mongodb',
            'aws', 'docker', 'kubernetes', 'git', 'agile', 'scrum', 'machine learning',
            'data science', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'flask',
            'django', 'fastapi', 'rest api', 'graphql', 'microservices', 'devops',
            'ci/cd', 'jenkins', 'terraform', 'ansible', 'linux', 'bash', 'powershell'
        ]
        
        found_skills = []
        description_lower = description.lower()
        
        for skill in common_skills:
            if skill in description_lower:
                found_skills.append(skill)
        
        return found_skills
    
    def normalize_job_data(self, raw_job: Dict) -> Dict:
        normalized = {
            "title": raw_job.get("title", "").strip(),
            "company": raw_job.get("company", "").strip(),
            "role": raw_job.get("role", raw_job.get("title", "")).strip(),
            "link": raw_job.get("link", ""),
            "description": raw_job.get("description", ""),
            "required_skills": self.extract_skills_from_description(raw_job.get("description", "")),
            "experience_level": self.extract_experience_level(raw_job.get("description", "")),
            "location": raw_job.get("location", ""),
            "salary_range": self.extract_salary(raw_job.get("description", "")),
            "posted_date": raw_job.get("posted_date"),
            "source": raw_job.get("source", "Unknown"),
            "scraped_at": raw_job.get("scraped_at", datetime.now())
        }
        return normalized
    
    def extract_experience_level(self, description: str) -> Optional[str]:
        description_lower = description.lower()
        
        if any(term in description_lower for term in ['entry level', 'junior', '0-2 years', 'graduate']):
            return 'Entry Level'
        elif any(term in description_lower for term in ['mid level', 'intermediate', '3-5 years', '2-4 years']):
            return 'Mid Level'
        elif any(term in description_lower for term in ['senior', 'lead', '5+ years', '6+ years', 'expert']):
            return 'Senior Level'
        
        return None
    
    def extract_salary(self, description: str) -> Optional[str]:
        salary_patterns = [
            r'\$[\d,]+\s*-\s*\$[\d,]+',
            r'\$[\d,]+k?\s*-\s*\$[\d,]+k?',
            r'[\d,]+\s*-\s*[\d,]+\s*per\s*year'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group()
        
        return None

job_scraper = JobScraper()