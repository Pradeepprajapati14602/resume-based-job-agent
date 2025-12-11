"""
Resume Extractor Module
Extracts text and structured information from PDF resume
"""
import PyPDF2
import fitz  # PyMuPDF
import re
from typing import Dict, List


class ResumeExtractor:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.raw_text = ""
        self.structured_data = {}
    
    def extract_text_pypdf2(self) -> str:
        """Extract text using PyPDF2"""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            print(f"PyPDF2 extraction failed: {e}")
            return ""
    
    def extract_text_pymupdf(self) -> str:
        """Extract text using PyMuPDF (more reliable)"""
        try:
            doc = fitz.open(self.pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            print(f"PyMuPDF extraction failed: {e}")
            return ""
    
    def extract_text(self) -> str:
        """Extract text using the best available method"""
        # Try PyMuPDF first (more reliable)
        text = self.extract_text_pymupdf()
        if not text:
            text = self.extract_text_pypdf2()
        
        self.raw_text = text
        return text
    
    def extract_contact_info(self) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, self.raw_text)
        if emails:
            contact['email'] = emails[0]
        
        # Extract phone
        phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(phone_pattern, self.raw_text)
        if phones:
            contact['phone'] = phones[0].strip()
        
        # Extract LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin = re.findall(linkedin_pattern, self.raw_text, re.IGNORECASE)
        if linkedin:
            contact['linkedin'] = f"https://{linkedin[0]}"
        
        # Extract GitHub
        github_pattern = r'github\.com/[\w-]+'
        github = re.findall(github_pattern, self.raw_text, re.IGNORECASE)
        if github:
            contact['github'] = f"https://{github[0]}"
        
        # Extract name (usually first line)
        lines = self.raw_text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line.split()) <= 4 and not any(char.isdigit() for char in line):
                contact['name'] = line
                break
        
        return contact
    
    def extract_skills(self) -> List[str]:
        """Extract technical skills"""
        skills = []
        
        # Common skill keywords
        skill_keywords = [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust', 'php',
            'react', 'angular', 'vue', 'node', 'express', 'django', 'flask', 'fastapi', 'spring',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins', 'ci/cd',
            'git', 'linux', 'rest', 'api', 'graphql', 'microservices', 'agile', 'scrum',
            'machine learning', 'deep learning', 'ai', 'data science', 'pandas', 'numpy',
            'tensorflow', 'pytorch', 'scikit-learn', 'nlp', 'computer vision'
        ]
        
        text_lower = self.raw_text.lower()
        
        for skill in skill_keywords:
            if skill in text_lower:
                skills.append(skill.title())
        
        # Remove duplicates while preserving order
        skills = list(dict.fromkeys(skills))
        
        return skills
    
    def extract_experience_years(self) -> str:
        """Extract years of experience"""
        # Look for patterns like "2 years", "3+ years", "2-4 years"
        exp_pattern = r'(\d+)[\+\-\s]*(?:to|-)?\s*(\d+)?\s*(?:years?|yrs?)'
        matches = re.findall(exp_pattern, self.raw_text, re.IGNORECASE)
        
        if matches:
            if matches[0][1]:  # Range like "2-4 years"
                return f"{matches[0][0]}-{matches[0][1]} years"
            else:
                return f"{matches[0][0]}+ years"
        
        return "Entry level"
    
    def extract_education(self) -> List[str]:
        """Extract education details"""
        education = []
        
        # Common degree keywords
        degrees = ['b.tech', 'btech', 'b.e', 'be', 'bachelor', 'master', 'm.tech', 'mtech', 
                   'mba', 'mca', 'bca', 'phd', 'diploma']
        
        lines = self.raw_text.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(degree in line_lower for degree in degrees):
                edu_info = line.strip()
                # Try to get next line too (might have university name)
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if next_line and len(next_line) < 100:
                        edu_info += " - " + next_line
                education.append(edu_info)
        
        return education
    
    def analyze_resume(self) -> Dict:
        """Complete resume analysis"""
        if not self.raw_text:
            self.extract_text()
        
        self.structured_data = {
            'raw_text': self.raw_text,
            'contact': self.extract_contact_info(),
            'skills': self.extract_skills(),
            'experience': self.extract_experience_years(),
            'education': self.extract_education()
        }
        
        return self.structured_data
    
    def get_summary(self) -> str:
        """Get a formatted summary of the resume"""
        data = self.structured_data if self.structured_data else self.analyze_resume()
        
        summary = f"""
Resume Analysis Summary:
========================
Name: {data['contact'].get('name', 'N/A')}
Email: {data['contact'].get('email', 'N/A')}
Phone: {data['contact'].get('phone', 'N/A')}
LinkedIn: {data['contact'].get('linkedin', 'N/A')}
GitHub: {data['contact'].get('github', 'N/A')}

Experience: {data['experience']}

Key Skills ({len(data['skills'])}):
{', '.join(data['skills'][:20])}

Education:
{chr(10).join(data['education']) if data['education'] else 'N/A'}
"""
        return summary


if __name__ == "__main__":
    # Test the extractor
    extractor = ResumeExtractor("PradeepKumar_Prajapati_Resume.pdf")
    data = extractor.analyze_resume()
    print(extractor.get_summary())
