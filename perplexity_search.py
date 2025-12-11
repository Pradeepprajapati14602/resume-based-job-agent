"""
Perplexity AI Job Search Integration
Uses Perplexity API for intelligent job search across the web
"""
import requests
import json
from typing import List, Dict
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class PerplexityJobSearch:
    def __init__(self, api_key: str = None):
        """
        Initialize Perplexity search
        Get API key from: https://www.perplexity.ai/settings/api
        """
        self.api_key = api_key or os.getenv('PERPLEXITY_API_KEY')
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def search_jobs_with_perplexity(self, job_titles: List[str], locations: List[str], 
                                   skills: List[str], experience: str = "") -> List[Dict]:
        """
        Use Perplexity to search for current job openings
        """
        if not self.api_key:
            print("⚠️  Perplexity API key not found. Set PERPLEXITY_API_KEY environment variable.")
            print("   Get your key from: https://www.perplexity.ai/settings/api")
            return []
        
        jobs = []
        
        for title in job_titles[:2]:  # Limit to avoid API costs
            for location in locations[:2]:
                
                # Construct intelligent search prompt
                prompt = f"""Find current job openings for {title} positions in {location} (India or Remote).

Search criteria:
- Job Title: {title}
- Location: {location}
- Required Skills: {', '.join(skills[:10])}
- Experience Level: {experience if experience else 'Any'}

Please find real, current job postings from:
1. Remote Job Boards (We Work Remotely, FlexJobs, Remote.co, JustRemote, Remotive, Wellfound, Upwork, Toptal, Working Nomads, Hubstaff Talent, The Muse, Dribbble)
2. Company career pages (Google, Amazon, Microsoft, JP Morgan, Goldman Sachs, Deloitte, PwC, KPMG, etc.)
3. Traditional Job boards (LinkedIn, Naukri, Indeed)
4. Startup career pages (Razorpay, CRED, Swiggy, Zomato, Stripe, etc.)

For each job found, provide:
- Job Title
- Company Name
- Location
- Direct Application Link
- Brief Description (1-2 lines)

Format as JSON array:
[
  {{
    "title": "Job Title",
    "company": "Company Name",
    "location": "City, Country",
    "link": "https://...",
    "description": "Brief description"
  }}
]

Focus on jobs posted in the last 30 days. Provide actual, clickable job links."""

                try:
                    print(f"\n🔍 Searching with Perplexity: {title} in {location}")
                    
                    payload = {
                        "model": "sonar-pro",  # Updated to correct model name
                        "messages": [
                            {
                                "role": "system",
                                "content": "You are a job search assistant. Find real, current job postings with actual application links."
                            },
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    }
                    
                    response = requests.post(
                        self.base_url,
                        json=payload,
                        headers=self.headers,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        content = result['choices'][0]['message']['content']
                        
                        # Try to extract JSON from response
                        jobs_found = self._extract_jobs_from_response(content, title, location)
                        
                        if jobs_found:
                            jobs.extend(jobs_found)
                            print(f"   ✓ Found {len(jobs_found)} jobs via Perplexity")
                        else:
                            print(f"   - No jobs extracted from Perplexity response")
                    
                    elif response.status_code == 401:
                        print("   ✗ Invalid Perplexity API key")
                        return jobs
                    elif response.status_code == 400:
                        error_msg = response.json().get('error', {}).get('message', 'Bad request')
                        print(f"   ✗ Perplexity API error 400: {error_msg}")
                        # Try with simpler model on next iteration
                        continue
                    else:
                        print(f"   ✗ Perplexity API error: {response.status_code}")
                        print(f"      Response: {response.text[:200]}")
                
                except Exception as e:
                    print(f"   ✗ Error with Perplexity: {e}")
                    continue
        
        return jobs
    
    def _extract_jobs_from_response(self, content: str, job_title: str, location: str) -> List[Dict]:
        """Extract job listings from Perplexity response"""
        jobs = []
        
        try:
            # Try to find JSON in the response
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = content[start_idx:end_idx]
                parsed_jobs = json.loads(json_str)
                
                for job in parsed_jobs:
                    if isinstance(job, dict):
                        jobs.append({
                            'title': job.get('title', job_title),
                            'company': job.get('company', 'Unknown'),
                            'location': job.get('location', location),
                            'link': job.get('link', ''),
                            'source': 'Perplexity AI',
                            'description': job.get('description', '')
                        })
            
            # Fallback: Parse structured text
            if not jobs:
                jobs = self._parse_text_response(content, job_title, location)
        
        except json.JSONDecodeError:
            # Try to parse as text
            jobs = self._parse_text_response(content, job_title, location)
        except Exception as e:
            print(f"   Error parsing Perplexity response: {e}")
        
        return jobs
    
    def _parse_text_response(self, content: str, job_title: str, location: str) -> List[Dict]:
        """Parse text-based response from Perplexity"""
        jobs = []
        
        # Look for patterns like:
        # 1. Job Title at Company
        # Link: https://...
        
        lines = content.split('\n')
        current_job = {}
        
        for line in lines:
            line = line.strip()
            
            # Look for job title patterns
            if ' at ' in line and (job_title.lower() in line.lower() or 'developer' in line.lower()):
                if current_job and current_job.get('title'):
                    jobs.append(current_job)
                
                parts = line.split(' at ')
                current_job = {
                    'title': parts[0].strip('1234567890.- '),
                    'company': parts[1].strip() if len(parts) > 1 else 'Unknown',
                    'location': location,
                    'link': '',
                    'source': 'Perplexity AI',
                    'description': ''
                }
            
            # Look for links
            elif line.startswith('http') or 'Link:' in line or 'URL:' in line:
                if current_job:
                    link = line.replace('Link:', '').replace('URL:', '').strip()
                    current_job['link'] = link
        
        if current_job and current_job.get('title'):
            jobs.append(current_job)
        
        return jobs
    
    def get_company_specific_jobs(self, company_name: str, job_title: str, location: str = "") -> List[Dict]:
        """Search for jobs at a specific company using Perplexity"""
        
        if not self.api_key:
            return []
        
        prompt = f"""Find current job openings at {company_name} for {job_title} positions.

Location preference: {location if location else 'Any location in India or Remote'}

Please search:
1. {company_name} official career page
2. {company_name} jobs on LinkedIn
3. Recent job postings

Provide actual job listings with:
- Job Title
- Location
- Direct application link
- Brief description

Return as JSON array with fields: title, company, location, link, description"""

        try:
            payload = {
                "model": "sonar-pro",  # Updated model name
                "messages": [
                    {"role": "system", "content": "Find real current job postings with actual links."},
                    {"role": "user", "content": prompt}
                ]
            }
            
            response = requests.post(self.base_url, json=payload, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                return self._extract_jobs_from_response(content, job_title, location)
        
        except Exception as e:
            print(f"Error searching {company_name}: {e}")
        
        return []


def setup_perplexity_api():
    """Helper to set up Perplexity API key"""
    print("\n" + "="*70)
    print("PERPLEXITY AI SETUP")
    print("="*70)
    print("\nTo use Perplexity AI for enhanced job search:")
    print("\n1. Get API key from: https://www.perplexity.ai/settings/api")
    print("2. Set environment variable:")
    print("\n   Windows (PowerShell):")
    print('   $env:PERPLEXITY_API_KEY="your-api-key-here"')
    print("\n   Or add to .env file:")
    print('   PERPLEXITY_API_KEY=your-api-key-here')
    print("\n3. Restart the agent")
    print("\n" + "="*70)


if __name__ == "__main__":
    # Test Perplexity integration
    api_key = os.getenv('PERPLEXITY_API_KEY')
    
    if not api_key:
        setup_perplexity_api()
    else:
        searcher = PerplexityJobSearch(api_key)
        jobs = searcher.search_jobs_with_perplexity(
            job_titles=["Python Developer"],
            locations=["Bangalore"],
            skills=["Python", "Django", "AWS"],
            experience="3-5 years"
        )
        
        print(f"\nFound {len(jobs)} jobs:")
        for job in jobs:
            print(f"\n- {job['title']} at {job['company']}")
            print(f"  Location: {job['location']}")
            print(f"  Link: {job['link']}")
