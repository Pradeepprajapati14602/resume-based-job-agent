"""
Configuration file for Job Search Agent
Customize your preferences here

HOW TO USE:
1. Place your resume PDF in the project folder
2. Update RESUME_PDF with your filename
3. Optionally customize JOB_TITLES and LOCATIONS (or leave empty for auto-detection)
4. Run: python main_agent.py
"""

# ============================================================================
# RESUME CONFIGURATION - CHANGE THIS FOR ANY CANDIDATE
# ============================================================================
# Just put your resume PDF filename here - the system will auto-extract everything!
RESUME_PDF = "PradeepKumar_Prajapati_Resume.pdf"

# ============================================================================
# JOB SEARCH PREFERENCES
# ============================================================================
# Leave empty [] to auto-generate from resume skills, or specify custom titles
JOB_TITLES = [
    "Backend Developer",
    "Python Developer",
    "Full Stack Developer",
    "Software Engineer",
    "Node.js Developer",
    "API Developer"
]

# Leave empty [] to search all locations, or specify preferred cities
LOCATIONS = [
    "Remote",
    "Mumbai",
    "Bangalore",
    "Pune",
    "Hyderabad"
]

# Salary expectations (optional - not used in current version)
SALARY_MIN = 800000  # 8 LPA
SALARY_MAX = 1200000  # 12 LPA

# Technologies/Keywords to target (Based on Pradeepkumar's skills)
TARGET_TECHNOLOGIES = [
    "Python",
    "Node.js",
    "JavaScript",
    "Django",
    "Flask",
    "React",
    "REST API",
    "MySQL",
    "PostgreSQL",
    "Redis",
    "AWS",
    "Docker",
    "Jenkins",
    "CI/CD",
    "Git",
    "Linux",
    "Go",
    "Java"
]

# Job seniority
EXPERIENCE_LEVEL = "Senior (5+ years)"

# Search limits
MAX_JOBS_TO_PROCESS = 50  # Increased to include more Perplexity jobs
MAX_JOBS_PER_SOURCE = 3   # Maximum jobs to fetch from each source per search
MIN_SKILL_MATCHES = 2     # Minimum skill matches for job to be relevant

# Output
OUTPUT_JSON_FILE = "job_applications.json"

# Advanced settings
ENABLE_INDEED = True
ENABLE_LINKEDIN = True
ENABLE_NAUKRI = True
ENABLE_COMPANY_PORTALS = True  # Search company career pages directly
ENABLE_PERPLEXITY_AI = True  # Use Perplexity AI for intelligent search

# Perplexity AI API Key (get from https://www.perplexity.ai/settings/api)
# Set as environment variable: PERPLEXITY_API_KEY
# Or uncomment and add here:
# PERPLEXITY_API_KEY = "your-api-key-here"

# Companies to search (you can customize this list)
TARGET_COMPANIES = [
    # IT Services
    'TCS', 'Infosys', 'Wipro', 'HCL', 'Tech Mahindra', 'Cognizant',
    
    # Consulting (Big 4)
    'Accenture', 'Deloitte', 'EY', 'PwC India', 'KPMG India', 'Capgemini',
    
    # Investment Banks & Financial Services
    'JP Morgan', 'Morgan Stanley', 'Goldman Sachs', 'Citi', 'Bank of America',
    'Deutsche Bank', 'Barclays', 'HSBC', 'Standard Chartered', 'American Express',
    
    # Tech Giants (FAANG+)
    'Google India', 'Amazon India', 'Microsoft India', 'Apple', 'Meta',
    'Netflix', 'IBM India',
    
    # Indian Startups
    'Flipkart', 'Paytm', 'Zomato', 'Swiggy', 'PhonePe', 'Razorpay',
    'CRED', 'Meesho', 'Ola', 'OYO',
    
    # Product Companies
    'Freshworks', 'Zoho', 'Postman', 'Thoughtworks', 'Atlassian'
]

# User agent for web scraping
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
