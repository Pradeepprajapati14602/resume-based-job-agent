"""
ATS Resume Generator Module
Generates customized, ATS-friendly resumes based on job descriptions
Following Be10x ATS Resume Generator principles
"""
from typing import Dict, List
import re


class ATSResumeGenerator:
    def __init__(self, base_resume_data: Dict):
        self.base_data = base_resume_data
        self.contact = base_resume_data.get('contact', {})
        self.skills = base_resume_data.get('skills', [])
        self.raw_resume = base_resume_data.get('raw_text', '')
    
    def extract_keywords_from_job(self, job_description: str) -> Dict[str, List[str]]:
        """Extract key requirements and skills from job description"""
        jd_lower = job_description.lower()
        
        keywords = {
            'technical_skills': [],
            'soft_skills': [],
            'responsibilities': [],
            'requirements': []
        }
        
        # Common technical keywords
        tech_keywords = [
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node', 'django', 'flask', 'fastapi', 'spring', 'sql', 'nosql',
            'mysql', 'postgresql', 'mongodb', 'redis', 'aws', 'azure', 'gcp',
            'docker', 'kubernetes', 'ci/cd', 'jenkins', 'git', 'linux',
            'rest api', 'microservices', 'agile', 'scrum', 'machine learning',
            'data structures', 'algorithms', 'system design', 'testing'
        ]
        
        for tech in tech_keywords:
            if tech in jd_lower:
                keywords['technical_skills'].append(tech.title())
        
        # Soft skills
        soft_keywords = [
            'communication', 'teamwork', 'leadership', 'problem solving',
            'analytical', 'collaborative', 'self-motivated', 'detail-oriented'
        ]
        
        for soft in soft_keywords:
            if soft in jd_lower:
                keywords['soft_skills'].append(soft.title())
        
        return keywords
    
    def create_targeted_summary(self, job_title: str, job_keywords: Dict) -> str:
        """Create a professional summary tailored to the job"""
        experience = self.base_data.get('experience', 'Entry level')
        tech_skills = job_keywords.get('technical_skills', [])[:5]
        
        # Extract role type
        role_type = "Software Developer"
        if 'backend' in job_title.lower():
            role_type = "Backend Developer"
        elif 'frontend' in job_title.lower():
            role_type = "Frontend Developer"
        elif 'full stack' in job_title.lower():
            role_type = "Full Stack Developer"
        elif 'data' in job_title.lower():
            role_type = "Data Engineer"
        
        summary = f"{role_type} with {experience} of experience in designing, developing, and deploying scalable applications. "
        
        if tech_skills:
            summary += f"Proficient in {', '.join(tech_skills[:3])} "
            if len(tech_skills) > 3:
                summary += f"and {', '.join(tech_skills[3:5])}. "
        
        summary += "Strong problem-solving abilities with a focus on writing clean, maintainable code and delivering high-quality solutions. "
        summary += "Experienced in agile methodologies and collaborative team environments."
        
        return summary
    
    def create_targeted_skills_section(self, job_keywords: Dict) -> str:
        """Create skills section optimized for the job"""
        skills_section = "TECHNICAL SKILLS\n" + "="*50 + "\n\n"
        
        job_skills = set(s.lower() for s in job_keywords.get('technical_skills', []))
        user_skills = set(s.lower() for s in self.skills)
        
        # Matching skills (priority)
        matching_skills = sorted(list(job_skills & user_skills))
        
        # Other user skills
        other_skills = sorted(list(user_skills - job_skills))
        
        # Combine with matching skills first
        all_skills = [s.title() for s in matching_skills] + [s.title() for s in other_skills]
        
        # Group by category
        languages = [s for s in all_skills if any(lang in s.lower() for lang in ['python', 'java', 'javascript', 'c++', 'go', 'ruby', 'typescript'])]
        frameworks = [s for s in all_skills if any(fw in s.lower() for fw in ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'fastapi'])]
        databases = [s for s in all_skills if any(db in s.lower() for db in ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra', 'elasticsearch'])]
        cloud_devops = [s for s in all_skills if any(cd in s.lower() for cd in ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'terraform', 'ci/cd'])]
        other = [s for s in all_skills if s not in languages + frameworks + databases + cloud_devops]
        
        if languages:
            skills_section += f"Programming Languages: {', '.join(languages)}\n"
        if frameworks:
            skills_section += f"Frameworks & Libraries: {', '.join(frameworks)}\n"
        if databases:
            skills_section += f"Databases: {', '.join(databases)}\n"
        if cloud_devops:
            skills_section += f"Cloud & DevOps: {', '.join(cloud_devops)}\n"
        if other:
            skills_section += f"Other: {', '.join(other)}\n"
        
        return skills_section
    
    def extract_experience_section(self) -> str:
        """Extract and format experience section from raw resume"""
        # Look for experience section in raw resume
        lines = self.raw_resume.split('\n')
        experience_section = []
        in_experience = False
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in ['experience', 'work history', 'employment']):
                in_experience = True
                experience_section.append(line)
                continue
            
            if in_experience:
                # Stop if we hit another section
                if any(keyword in line_lower for keyword in ['education', 'projects', 'skills', 'certifications']):
                    if len(experience_section) > 3:  # Only break if we have some content
                        break
                experience_section.append(line)
        
        return '\n'.join(experience_section) if experience_section else ""
    
    def extract_projects_section(self) -> str:
        """Extract projects section from raw resume"""
        lines = self.raw_resume.split('\n')
        projects_section = []
        in_projects = False
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in ['projects', 'personal projects', 'academic projects']):
                in_projects = True
                projects_section.append(line)
                continue
            
            if in_projects:
                if any(keyword in line_lower for keyword in ['education', 'skills', 'certifications', 'experience']):
                    if len(projects_section) > 3:
                        break
                projects_section.append(line)
        
        return '\n'.join(projects_section) if projects_section else ""
    
    def extract_education_section(self) -> str:
        """Extract education section from raw resume"""
        education = self.base_data.get('education', [])
        
        if education:
            edu_section = "EDUCATION\n" + "="*50 + "\n\n"
            for edu in education:
                edu_section += f"{edu}\n"
            return edu_section
        
        return ""
    
    def generate_ats_resume(self, job_title: str, job_description: str, company: str) -> str:
        """Generate ATS-optimized resume by updating original resume with job-specific keywords"""
        
        # Extract keywords from job description
        job_keywords = self.extract_keywords_from_job(job_description)
        
        # Get matching skills
        matching_skills = set(s.lower() for s in job_keywords.get('technical_skills', []))
        user_skills_lower = [s.lower() for s in self.skills]
        matched = []
        for skill in job_keywords.get('technical_skills', [])[:15]:
            if skill.lower() in user_skills_lower:
                matched.append(skill)
        
        # Build customized resume with original structure
        lines = self.raw_resume.split('\n')
        resume_parts = []
        
        # 1. HEADER - Name and Contact
        if lines:
            # First line is name
            resume_parts.append(lines[0].strip() + "\n")
            
            # Second line is contact info
            if len(lines) > 1:
                resume_parts.append(lines[1].strip() + "\n")
        
        # 2. JOB TARGETING (add after contact)
        if matched:
            resume_parts.append(f"[TARGETING: {job_title} at {company}]\n")
            resume_parts.append(f"[KEY SKILLS MATCH: {', '.join(matched[:8])}]\n\n")
        
        resume_parts.append(f"Applying for: {job_title}\n\n")
        
        # 3. Extract and add all sections from original resume
        current_section = None
        section_content = []
        
        for i, line in enumerate(lines[2:], 2):  # Start from line 3 (after name and contact)
            line_stripped = line.strip()
            
            # Check if this is a section header
            if line_stripped in ['Professional Summary', 'Technologies', 'Work Experience', 'Education', 'Projects']:
                # Save previous section if exists
                if current_section and section_content:
                    resume_parts.append(f"\n{current_section}\n")
                    resume_parts.extend([l + "\n" for l in section_content])
                
                # Start new section
                current_section = line_stripped
                section_content = []
            else:
                # Add to current section content
                if current_section:
                    section_content.append(line)
        
        # Add last section
        if current_section and section_content:
            resume_parts.append(f"\n{current_section}\n")
            resume_parts.extend([l + "\n" for l in section_content])
        
        return ''.join(resume_parts)
    
    def generate_multiple_resumes(self, jobs: List[Dict]) -> List[Dict]:
        """Generate customized resumes for multiple jobs"""
        results = []
        
        for job in jobs:
            try:
                title = job.get('title', 'Software Developer')
                company = job.get('company', 'Company')
                link = job.get('link', '')
                description = job.get('description', '')
                location = job.get('location', 'Not specified')
                
                # Generate customized resume
                custom_resume = self.generate_ats_resume(title, description, company)
                
                results.append({
                    'company': company,
                    'jd': description,
                    'link': link,
                    'updated_resume': custom_resume,
                    'title': title,
                    'location': location
                })
            except Exception as e:
                print(f"Error generating resume for {job.get('title', 'Unknown')}: {e}")
                continue
        
        return results


if __name__ == "__main__":
    # Test with dummy data
    base_data = {
        'contact': {
            'name': 'John Doe',
            'email': 'john@example.com',
            'phone': '+91-9876543210'
        },
        'skills': ['Python', 'Django', 'React', 'AWS', 'Docker'],
        'experience': '3 years',
        'raw_text': 'Sample resume text...'
    }
    
    generator = ATSResumeGenerator(base_data)
    job_desc = "Looking for Python developer with Django and AWS experience"
    resume = generator.generate_ats_resume("Python Developer", job_desc, "TechCorp")
    print(resume)
