"""
Company Career Portals Scraper
Searches jobs directly from company career pages
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import time


class CompanyPortalScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Major IT, Financial Services, and Consulting companies career portals
        self.company_portals = {
            # IT Services & Consulting
            'TCS': 'https://ibegin.tcsapps.com/candidate/jobs/search',
            'Infosys': 'https://www.infosys.com/careers/',
            'Wipro': 'https://careers.wipro.com/',
            'HCL': 'https://www.hcltech.com/careers',
            'Tech Mahindra': 'https://www.techmahindra.com/careers',
            'Cognizant': 'https://careers.cognizant.com/',
            'Accenture': 'https://www.accenture.com/in-en/careers',
            'Capgemini': 'https://www.capgemini.com/careers/',
            'EY': 'https://www.ey.com/en_in/careers',
            'Deloitte': 'https://www2.deloitte.com/in/en/careers/careers.html',
            'PwC India': 'https://www.pwc.in/careers.html',
            'KPMG India': 'https://home.kpmg/in/en/home/careers.html',
            
            # Financial Services & Banks
            'JP Morgan': 'https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/jobs?location=India&locationId=300000000289360&locationLevel=country&mode=location',
            'Morgan Stanley': 'https://morganstanley.eightfold.ai/careers?source=mscom&start=0&pid=549795073665&sort_by=timestamp',
            'Goldman Sachs': 'https://higher.gs.com/results?LOCATION=Bengaluru|Hyderabad|Mumbai&page=1&sort=RELEVANCE',
            'Citi': 'https://jobs.citi.com/search-jobs/India/287/2/1269750/22/79/50/2',
            'Bank of America': 'https://careers.bankofamerica.com/',
            'Deutsche Bank': 'https://careers.db.com/',
            'Barclays': 'https://search.jobs.barclays/search-jobs?orgIds=13015&ac=79683&glat=23.0334&glon=72.558',
            'HSBC': 'https://www.hsbc.com/careers',
            'Standard Chartered': 'https://www.sc.com/en/careers/',
            'American Express': 'https://careers.americanexpress.com/',
            'Wells Fargo': 'https://www.wellsfargo.com/about/careers/',
            'UBS': 'https://www.ubs.com/global/en/careers.html',
            'Credit Suisse': 'https://www.credit-suisse.com/careers/en.html',
            
            # Tech Giants
            'IBM India': 'https://www.ibm.com/in-en/employment/',
            'Microsoft India': 'https://careers.microsoft.com/professionals/us/en',
            'Google India': 'https://careers.google.com/',
            'Amazon India': 'https://www.amazon.jobs/en/',
            'Apple': 'https://www.apple.com/careers/in/',
            'Meta': 'https://www.metacareers.com/',
            'Netflix': 'https://jobs.netflix.com/',
            'LinkedIn': 'https://careers.linkedin.com/',
            'Twitter': 'https://careers.twitter.com/',
            'Uber': 'https://www.uber.com/in/en/careers/',
            
            # Indian Startups & Product Companies
            'Flipkart': 'https://www.flipkartcareers.com/',
            'Paytm': 'https://paytm.com/careers',
            'Zomato': 'https://www.zomato.com/careers',
            'Swiggy': 'https://careers.swiggy.com/',
            'PhonePe': 'https://www.phonepe.com/careers/',
            'Razorpay': 'https://razorpay.com/jobs/',
            'CRED': 'https://careers.cred.club/',
            'Meesho': 'https://www.meesho.com/careers',
            'Ola': 'https://www.olacabs.com/careers',
            'OYO': 'https://www.oyorooms.com/careers/',
            'Byju\'s': 'https://byjus.com/careers/',
            'Unacademy': 'https://unacademy.com/careers',
            'Sharechat': 'https://sharechat.com/careers',
            'Dream11': 'https://www.dream11.com/careers',
            
            # Software Product Companies
            'Freshworks': 'https://www.freshworks.com/company/careers/',
            'Zoho': 'https://www.zoho.com/careers/',
            'Postman': 'https://www.postman.com/company/careers/',
            'CleverTap': 'https://clevertap.com/careers/',
            'InMobi': 'https://www.inmobi.com/company/careers',
            'Druva': 'https://www.druva.com/careers/',
            
            # Tech & Enterprise
            'Thoughtworks': 'https://www.thoughtworks.com/careers/jobs',
            # 'Thoughtworks': 'https://www.thoughtworks.com/careers',
            'Atlassian': 'https://www.atlassian.com/company/careers',
            'Oracle India': 'https://www.oracle.com/in/corporate/careers/',
            'SAP India': 'https://www.sap.com/india/about/careers.html',
            'Adobe India': 'https://www.adobe.com/careers.html',
            'Salesforce India': 'https://www.salesforce.com/company/careers/',
            'VMware India': 'https://careers.vmware.com/',
            'Cisco India': 'https://jobs.cisco.com/',
            'Dell India': 'https://jobs.dell.com/',
            'HP India': 'https://jobs.hp.com/',
            'Intel India': 'https://jobs.intel.com/',
            'Nvidia': 'https://www.nvidia.com/en-in/about-nvidia/careers/',
            'Qualcomm': 'https://www.qualcomm.com/company/careers',
            
            # E-commerce & Retail
            'Walmart': 'https://careers.walmart.com/',
            'Target': 'https://corporate.target.com/careers',
            'Myntra': 'https://www.myntra.com/careers',
            'Nykaa': 'https://www.nykaa.com/careers',
            
            # Fintech
            'Stripe': 'https://stripe.com/jobs',
            'PayPal': 'https://www.paypal.com/careers',
            'Visa': 'https://usa.visa.com/careers.html',
            'Mastercard': 'https://www.mastercard.us/en-us/about-mastercard/careers.html',
        }
    
    def search_lever_jobs(self, company_name: str, lever_url: str, keywords: List[str], location: str = "") -> List[Dict]:
        """Search jobs on Lever-based career pages (used by many startups)"""
        jobs = []
        try:
            # Lever API endpoint
            api_url = lever_url.replace('/careers', '/careers/api')
            if not api_url.endswith('/api'):
                api_url = lever_url.rstrip('/') + '/api'
            
            response = requests.get(api_url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                for posting in data.get('postings', []):
                    title = posting.get('text', '')
                    job_location = posting.get('categories', {}).get('location', '')
                    
                    # Filter by keywords and location
                    if any(kw.lower() in title.lower() for kw in keywords):
                        if not location or location.lower() in job_location.lower():
                            jobs.append({
                                'title': title,
                                'company': company_name,
                                'location': job_location,
                                'link': posting.get('hostedUrl', ''),
                                'source': f'{company_name} Careers',
                                'description': posting.get('description', '')
                            })
            
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching from Lever ({company_name}): {e}")
        
        return jobs
    
    def search_greenhouse_jobs(self, company_name: str, greenhouse_url: str, keywords: List[str], location: str = "") -> List[Dict]:
        """Search jobs on Greenhouse-based career pages"""
        jobs = []
        try:
            # Try to find Greenhouse embed
            response = requests.get(greenhouse_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Common Greenhouse selectors
            job_elements = soup.find_all('div', class_='opening')
            
            for job_elem in job_elements:
                try:
                    title_elem = job_elem.find('a')
                    location_elem = job_elem.find('span', class_='location')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        job_location = location_elem.get_text(strip=True) if location_elem else ""
                        
                        if any(kw.lower() in title.lower() for kw in keywords):
                            if not location or location.lower() in job_location.lower():
                                jobs.append({
                                    'title': title,
                                    'company': company_name,
                                    'location': job_location,
                                    'link': title_elem.get('href', ''),
                                    'source': f'{company_name} Careers',
                                    'description': ''
                                })
                except Exception as e:
                    continue
            
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching from Greenhouse ({company_name}): {e}")
        
        return jobs
    
    def search_workday_jobs(self, company_name: str, workday_url: str, keywords: List[str], location: str = "") -> List[Dict]:
        """Search jobs on Workday-based career pages (used by many large companies)"""
        jobs = []
        try:
            response = requests.get(workday_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Workday job listings
            job_elements = soup.find_all('li', class_='css-1q2dra3')
            
            for job_elem in job_elements[:10]:
                try:
                    title_elem = job_elem.find('a')
                    location_elem = job_elem.find('dd', class_='css-129m7dg')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        job_location = location_elem.get_text(strip=True) if location_elem else ""
                        
                        if any(kw.lower() in title.lower() for kw in keywords):
                            if not location or location.lower() in job_location.lower():
                                jobs.append({
                                    'title': title,
                                    'company': company_name,
                                    'location': job_location,
                                    'link': title_elem.get('href', ''),
                                    'source': f'{company_name} Careers',
                                    'description': ''
                                })
                except Exception as e:
                    continue
            
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching from Workday ({company_name}): {e}")
        
        return jobs
    
    def search_generic_career_page(self, company_name: str, url: str, keywords: List[str], location: str = "") -> List[Dict]:
        """Generic scraper for company career pages"""
        jobs = []
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for common job listing patterns
            job_elements = soup.find_all(['div', 'li', 'article'], class_=lambda x: x and ('job' in x.lower() or 'position' in x.lower() or 'opening' in x.lower()))
            
            for job_elem in job_elements[:10]:
                try:
                    # Try to find title
                    title_elem = job_elem.find(['a', 'h2', 'h3', 'h4'])
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        
                        # Look for location
                        location_elem = job_elem.find(text=lambda x: x and any(loc in x.lower() for loc in ['bangalore', 'mumbai', 'pune', 'hyderabad', 'delhi', 'remote']))
                        job_location = location_elem.strip() if location_elem else ""
                        
                        # Get link
                        link_elem = job_elem.find('a')
                        job_link = link_elem.get('href', '') if link_elem else ""
                        if job_link and not job_link.startswith('http'):
                            from urllib.parse import urljoin
                            job_link = urljoin(url, job_link)
                        
                        if any(kw.lower() in title.lower() for kw in keywords):
                            if not location or location.lower() in str(job_location).lower():
                                jobs.append({
                                    'title': title,
                                    'company': company_name,
                                    'location': job_location or 'India',
                                    'link': job_link,
                                    'source': f'{company_name} Careers',
                                    'description': ''
                                })
                except Exception as e:
                    continue
            
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching from {company_name}: {e}")
        
        return jobs
    
    def search_all_company_portals(self, keywords: List[str], location: str = "", max_companies: int = 10) -> List[Dict]:
        """Search multiple company career portals"""
        all_jobs = []
        
        print(f"\nSearching company career portals for: {', '.join(keywords)}")
        if location:
            print(f"Location filter: {location}")
        
        companies_searched = 0
        
        for company, url in list(self.company_portals.items())[:max_companies]:
            if companies_searched >= max_companies:
                break
            
            print(f"\n[{companies_searched + 1}/{max_companies}] Searching {company}...")
            
            try:
                # Try different scraping methods
                jobs = []
                
                # Check if it's a Lever page
                if 'lever.co' in url or 'jobs.lever.co' in url:
                    jobs = self.search_lever_jobs(company, url, keywords, location)
                
                # Check if it's a Greenhouse page
                elif 'greenhouse.io' in url or 'boards.greenhouse.io' in url:
                    jobs = self.search_greenhouse_jobs(company, url, keywords, location)
                
                # Check if it's a Workday page
                elif 'myworkdayjobs.com' in url:
                    jobs = self.search_workday_jobs(company, url, keywords, location)
                
                # Generic scraper
                else:
                    jobs = self.search_generic_career_page(company, url, keywords, location)
                
                if jobs:
                    all_jobs.extend(jobs)
                    print(f"   ✓ Found {len(jobs)} jobs")
                else:
                    print(f"   - No matching jobs found")
                
                companies_searched += 1
                
            except Exception as e:
                print(f"   ✗ Error: {e}")
                companies_searched += 1
                continue
        
        print(f"\n✓ Total jobs from company portals: {len(all_jobs)}")
        
        return all_jobs
    
    def add_custom_company_portal(self, company_name: str, portal_url: str):
        """Add a custom company portal to search"""
        self.company_portals[company_name] = portal_url
        print(f"✓ Added {company_name} portal: {portal_url}")


if __name__ == "__main__":
    # Test the scraper
    scraper = CompanyPortalScraper()
    
    keywords = ["Python Developer", "Backend Developer", "Software Engineer"]
    location = "Bangalore"
    
    jobs = scraper.search_all_company_portals(keywords, location, max_companies=5)
    
    for i, job in enumerate(jobs, 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Company: {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   Link: {job['link']}")
