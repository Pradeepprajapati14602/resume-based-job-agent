"""
Job Scraper Module
Searches and scrapes job postings from multiple sources
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import time
import re
from urllib.parse import quote_plus, urljoin


class JobScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        self.jobs = []
    
    def search_indeed(self, keywords: str, location: str = "", max_results: int = 10) -> List[Dict]:
        """Search jobs on Indeed"""
        jobs = []
        try:
            query = quote_plus(keywords)
            loc = quote_plus(location)
            url = f"https://www.indeed.com/jobs?q={query}&l={loc}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            
            for card in job_cards[:max_results]:
                try:
                    title_elem = card.find('h2', class_='jobTitle')
                    company_elem = card.find('span', class_='companyName')
                    location_elem = card.find('div', class_='companyLocation')
                    
                    if title_elem and company_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True)
                        job_location = location_elem.get_text(strip=True) if location_elem else location
                        
                        # Get job link
                        link_elem = title_elem.find('a')
                        job_link = ""
                        if link_elem and link_elem.get('href'):
                            job_link = urljoin('https://www.indeed.com', link_elem['href'])
                        
                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': job_location,
                            'link': job_link,
                            'source': 'Indeed',
                            'description': ''
                        })
                except Exception as e:
                    print(f"Error parsing job card: {e}")
                    continue
            
            time.sleep(1)  # Be respectful to the server
        except Exception as e:
            print(f"Error scraping Indeed: {e}")
        
        return jobs
    
    def search_linkedin(self, keywords: str, location: str = "", max_results: int = 10) -> List[Dict]:
        """Search jobs on LinkedIn (Note: LinkedIn heavily blocks scraping)"""
        jobs = []
        try:
            query = quote_plus(keywords)
            loc = quote_plus(location)
            url = f"https://www.linkedin.com/jobs/search?keywords={query}&location={loc}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='base-card')
            
            for card in job_cards[:max_results]:
                try:
                    title_elem = card.find('h3', class_='base-search-card__title')
                    company_elem = card.find('h4', class_='base-search-card__subtitle')
                    location_elem = card.find('span', class_='job-search-card__location')
                    
                    if title_elem and company_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True)
                        job_location = location_elem.get_text(strip=True) if location_elem else location
                        
                        link_elem = card.find('a', class_='base-card__full-link')
                        job_link = link_elem['href'] if link_elem and link_elem.get('href') else ""
                        
                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': job_location,
                            'link': job_link,
                            'source': 'LinkedIn',
                            'description': ''
                        })
                except Exception as e:
                    print(f"Error parsing LinkedIn job card: {e}")
                    continue
            
            time.sleep(1)
        except Exception as e:
            print(f"Error scraping LinkedIn: {e}")
        
        return jobs
    
    def search_naukri(self, keywords: str, location: str = "", max_results: int = 10) -> List[Dict]:
        """Search jobs on Naukri.com"""
        jobs = []
        try:
            query = quote_plus(keywords)
            loc = quote_plus(location)
            url = f"https://www.naukri.com/{query}-jobs-in-{loc}"
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('article', class_='jobTuple')
            
            for card in job_cards[:max_results]:
                try:
                    title_elem = card.find('a', class_='title')
                    company_elem = card.find('a', class_='companyInfo')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "N/A"
                        job_link = title_elem['href'] if title_elem.get('href') else ""
                        
                        # Get location
                        loc_elem = card.find('span', class_='location')
                        job_location = loc_elem.get_text(strip=True) if loc_elem else location
                        
                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': job_location,
                            'link': job_link,
                            'source': 'Naukri',
                            'description': ''
                        })
                except Exception as e:
                    print(f"Error parsing Naukri job card: {e}")
                    continue
            
            time.sleep(1)
        except Exception as e:
            print(f"Error scraping Naukri: {e}")
        
        return jobs
    
    def get_job_description(self, job_url: str) -> str:
        """Fetch full job description from job URL"""
        try:
            response = requests.get(job_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try common job description containers
            description = ""
            
            # Indeed
            desc_div = soup.find('div', {'id': 'jobDescriptionText'})
            if desc_div:
                description = desc_div.get_text(separator='\n', strip=True)
            
            # LinkedIn
            if not description:
                desc_div = soup.find('div', class_='show-more-less-html__markup')
                if desc_div:
                    description = desc_div.get_text(separator='\n', strip=True)
            
            # Naukri
            if not description:
                desc_div = soup.find('div', class_='job-description')
                if desc_div:
                    description = desc_div.get_text(separator='\n', strip=True)
            
            # Generic fallback
            if not description:
                desc_div = soup.find('div', class_=re.compile('description', re.I))
                if desc_div:
                    description = desc_div.get_text(separator='\n', strip=True)
            
            time.sleep(0.5)
            return description[:5000]  # Limit to 5000 chars
        except Exception as e:
            print(f"Error fetching job description: {e}")
            return ""
    
    def search_weworkremotely(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on We Work Remotely"""
        jobs = []
        try:
            url = "https://weworkremotely.com/remote-jobs/search"
            params = {'term': keywords}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_listings = soup.find_all('li', class_='feature')[:max_results]
            
            for listing in job_listings:
                try:
                    title_elem = listing.find('span', class_='title')
                    company_elem = listing.find('span', class_='company')
                    link_elem = listing.find('a')
                    
                    if title_elem and company_elem:
                        jobs.append({
                            'title': title_elem.get_text(strip=True),
                            'company': company_elem.get_text(strip=True),
                            'location': 'Remote',
                            'link': f"https://weworkremotely.com{link_elem['href']}" if link_elem else '',
                            'source': 'WeWorkRemotely'
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching WeWorkRemotely: {e}")
        
        return jobs
    
    def search_remotive(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Remotive"""
        jobs = []
        try:
            url = f"https://remotive.com/api/remote-jobs?search={quote_plus(keywords)}"
            response = requests.get(url, headers=self.headers, timeout=10)
            data = response.json()
            
            for job in data.get('jobs', [])[:max_results]:
                try:
                    jobs.append({
                        'title': job.get('title', ''),
                        'company': job.get('company_name', ''),
                        'location': 'Remote',
                        'link': job.get('url', ''),
                        'source': 'Remotive'
                    })
                except:
                    continue
        except Exception as e:
            print(f"Error searching Remotive: {e}")
        
        return jobs
    
    def search_justremote(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on JustRemote"""
        jobs = []
        try:
            query = quote_plus(keywords)
            url = f"https://justremote.co/remote-jobs?search={query}"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job-card')[:max_results]
            
            for card in job_cards:
                try:
                    title_elem = card.find('h3')
                    company_elem = card.find('div', class_='company-name')
                    link_elem = card.find('a')
                    
                    if title_elem and company_elem:
                        jobs.append({
                            'title': title_elem.get_text(strip=True),
                            'company': company_elem.get_text(strip=True),
                            'location': 'Remote',
                            'link': urljoin('https://justremote.co', link_elem['href']) if link_elem else '',
                            'source': 'JustRemote'
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching JustRemote: {e}")
        
        return jobs

        return jobs

    def search_flexjobs(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on FlexJobs"""
        jobs = []
        try:
            url = f"https://www.flexjobs.com/search?searchkeyword={quote_plus(keywords)}"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # FlexJobs listings structure might vary, targeting common elements
            job_listings = soup.find_all('li', class_='job')[:max_results]
            if not job_listings:
                 job_listings = soup.find_all('div', class_='job-listing')[:max_results]

            for listing in job_listings:
                try:
                    title_elem = listing.find('a', class_='job-link') or listing.find('a', class_='job-title')
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = urljoin('https://www.flexjobs.com', title_elem['href'])
                        
                        # Company info is often hidden for non-members, but we try
                        company_elem = listing.find('div', class_='job-company')
                        company = company_elem.get_text(strip=True) if company_elem else "Confidential (FlexJobs)"
                        
                        desc_elem = listing.find('div', class_='job-description')
                        description = desc_elem.get_text(strip=True) if desc_elem else ""

                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': 'Remote',
                            'link': link,
                            'source': 'FlexJobs',
                            'description': description
                        })
                except Exception as e:
                    continue
        except Exception as e:
            print(f"Error searching FlexJobs: {e}")
        
        return jobs

    def search_remote_co(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Remote.co"""
        jobs = []
        try:
            # Remote.co generic search
            url = f"https://remote.co/?s={quote_plus(keywords)}&post_type=job_listing"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_listings = soup.find_all('a', class_='card')[:max_results]
            
            for listing in job_listings:
                try:
                    title_elem = listing.find('p', class_='font-weight-bold') # Title usually here
                    company_elem = listing.find('p', class_='text-secondary') # Company often here
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True).split('|')[0].strip() if company_elem else "Remote.co"
                        link = listing['href'] if listing.get('href') else ""
                        
                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': 'Remote',
                            'link': link,
                            'source': 'Remote.co',
                            'description': ''
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching Remote.co: {e}")
        
        return jobs

    def search_wellfound(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Wellfound (formerly AngelList)"""
        # Note: Wellfound is very strict with scraping. This is a best-effort public page fetch.
        jobs = []
        try:
            # Try role-based URL if clear mapping, otherwise general search might need login.
            # Using a public search path if possible.
            path = quote_plus(keywords).replace('+', '-')
            url = f"https://wellfound.com/role/{path}" # Attempt direct role path
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 404:
                # Fallback to general jobs page
                url = "https://wellfound.com/jobs"
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Selectors are dynamic and obfuscated often
            listings = soup.find_all('div', class_=lambda x: x and 'JobCard' in x) 
            if not listings:
                 listings = soup.find_all('div', {'data-test': 'JobCard'})

            for card in listings[:max_results]:
                try:
                    title_elem = card.find('h2') or card.find('a', class_='header')
                    company_elem = card.find('div', class_='header-info') # approximate
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "Wellfound Startup"
                        link_elem = card.find('a')
                        link = urljoin('https://wellfound.com', link_elem['href']) if link_elem else ""

                        jobs.append({
                            'title': title,
                            'company': company,
                            'location': 'Remote/Startup',
                            'link': link,
                            'source': 'Wellfound',
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching Wellfound: {e}")
        return jobs

    def search_upwork(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Upwork"""
        # Note: Upwork is extremely hard to scrape without API.
        jobs = []
        try:
            url = f"https://www.upwork.com/nx/search/jobs/?q={quote_plus(keywords)}"
            # Upwork often requires dynamic rendering. Best effort with requests:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            listings = soup.find_all('section', class_='up-card-section') 

            for card in listings[:max_results]:
                try:
                    title_elem = card.find('a', class_='job-title')
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = urljoin('https://www.upwork.com', title_elem['href'])
                        
                        jobs.append({
                            'title': title,
                            'company': 'Upwork Client',
                            'location': 'Remote',
                            'link': link,
                            'source': 'Upwork',
                            'description': ''
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching Upwork: {e}")
        return jobs

    def search_toptal(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Toptal"""
        # Toptal is a closed network. 
        return [] 

    def search_workingmads(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Working Nomads"""
        jobs = []
        try:
            url = f"https://www.workingnomads.com/jobs?search={quote_plus(keywords)}"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            listings = soup.find_all('a', class_='job_listing') # Approximate class
            
            for listing in listings[:max_results]:
                try:
                    title_elem = listing.find('h4')
                    company_elem = listing.find('div', class_='company_name') 
                    
                    if title_elem:
                        jobs.append({
                            'title': title_elem.get_text(strip=True),
                            'company': company_elem.get_text(strip=True) if company_elem else "Working Nomads",
                            'location': 'Remote',
                            'link': listing['href'] if listing.get('href') else "",
                            'source': 'Working Nomads'
                        })
                except:
                    continue
        except Exception as e:
             print(f"Error searching WorkingNomads: {e}")
        return jobs

    def search_hubstaff_talent(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Simulate search on Hubstaff Talent"""
        jobs = []
        try:
            url = f"https://talent.hubstaff.com/search/jobs?search={quote_plus(keywords)}"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            listings = soup.find_all('div', class_='job-card') # Approximate
            if not listings:
                listings = soup.find_all('a', class_='search-result-link')

            for card in listings[:max_results]:
                 try:
                    title_elem = card.find('div', class_='job-name') or card.find('h4')
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = card['href'] if card.has_attr('href') else ""
                        if link:
                            link = urljoin('https://talent.hubstaff.com', link)
                        
                        jobs.append({
                            'title': title,
                            'company': 'Hubstaff Talent Client',
                            'location': 'Remote',
                            'link': link,
                            'source': 'Hubstaff Talent',
                        })
                 except:
                     continue
        except Exception as e:
            print(f"Error searching Hubstaff Talent: {e}")
        return jobs

    def search_themuse(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on The Muse"""
        jobs = []
        try:
            url = f"https://www.themuse.com/jobs?keyword={quote_plus(keywords)}"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            listings = soup.find_all('div', {'data-widget': 'job-card'}) 
            if not listings:
                 listings = soup.find_all('div', class_=lambda x: x and 'JobCard' in x)

            for card in listings[:max_results]:
                try:
                    title_elem = card.find('h2') or card.find('h3')
                    company_elem = card.find('p', class_='company-name') # approximate
                    link_elem = card.find('a')

                    if title_elem and link_elem:
                        jobs.append({
                            'title': title_elem.get_text(strip=True),
                            'company': company_elem.get_text(strip=True) if company_elem else "The Muse Company",
                            'location': 'Flexible',
                            'link': urljoin('https://www.themuse.com', link_elem['href']),
                            'source': 'The Muse'
                        })
                except:
                    continue
        except Exception as e:
            print(f"Error searching The Muse: {e}")
        return jobs

    def search_dribbble(self, keywords: str, max_results: int = 10) -> List[Dict]:
        """Search jobs on Dribbble"""
        jobs = []
        try:
             url = f"https://dribbble.com/jobs?keyword={quote_plus(keywords)}"
             response = requests.get(url, headers=self.headers, timeout=10)
             soup = BeautifulSoup(response.content, 'html.parser')
             
             listings = soup.find_all('a', class_='job-list-item')
             
             for item in listings[:max_results]:
                 try:
                     title_div = item.find('div', class_='job-title')
                     company_div = item.find('div', class_='company-name')
                     
                     if title_div:
                         jobs.append({
                             'title': title_div.get_text(strip=True),
                             'company': company_div.get_text(strip=True) if company_div else "Dribbble Company",
                             'location': 'Remote',
                             'link': urljoin('https://dribbble.com', item['href']),
                             'source': 'Dribbble'
                         })
                 except:
                     continue
        except Exception as e:
            print(f"Error searching Dribbble: {e}")
        return jobs
        
        # Remove duplicates based on title and company
        unique_jobs = []
        seen = set()
        
        for job in all_jobs:
            key = (job['title'].lower(), job['company'].lower())
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        print(f"\n✓ Total unique jobs found: {len(unique_jobs)} (from {len(all_jobs)} total)")
        
        return unique_jobs
    
    def search_all_sources(self, keywords: str, location: str = "", max_per_source: int = 5) -> List[Dict]:
        """Search across all available job sources"""
        all_jobs = []
        
        print(f"Searching for: {keywords} in {location or 'Any location'}")
        
        # 1. Traditional Job Boards
        print("\n--- Traditional Job Boards ---")
        
        print("[1/15] Searching Indeed...")
        indeed_jobs = self.search_indeed(keywords, location, max_per_source)
        all_jobs.extend(indeed_jobs)
        print(f"Found {len(indeed_jobs)} jobs on Indeed")
        time.sleep(1)
        
        print("[2/15] Searching LinkedIn...")
        linkedin_jobs = self.search_linkedin(keywords, location, max_per_source)
        all_jobs.extend(linkedin_jobs)
        print(f"Found {len(linkedin_jobs)} jobs on LinkedIn")
        time.sleep(1)
        
        print("[3/15] Searching Naukri...")
        naukri_jobs = self.search_naukri(keywords, location, max_per_source)
        all_jobs.extend(naukri_jobs)
        print(f"Found {len(naukri_jobs)} jobs on Naukri")
        time.sleep(1)
        
        # 2. Remote & Specialized Boards
        print("\n--- Remote & Specialized Boards ---")
        
        print("[4/15] Searching WeWorkRemotely...")
        wwr_jobs = self.search_weworkremotely(keywords, max_per_source)
        all_jobs.extend(wwr_jobs)
        print(f"Found {len(wwr_jobs)} jobs on WeWorkRemotely")
        time.sleep(1)
        
        print("[5/15] Searching Remotive...")
        remotive_jobs = self.search_remotive(keywords, max_per_source)
        all_jobs.extend(remotive_jobs)
        print(f"Found {len(remotive_jobs)} jobs on Remotive")
        time.sleep(1)
        
        print("[6/15] Searching JustRemote...")
        justremote_jobs = self.search_justremote(keywords, max_per_source)
        all_jobs.extend(justremote_jobs)
        print(f"Found {len(justremote_jobs)} jobs on JustRemote")
        time.sleep(1)

        print("[7/15] Searching FlexJobs...")
        flex_jobs = self.search_flexjobs(keywords, max_per_source)
        all_jobs.extend(flex_jobs)
        print(f"Found {len(flex_jobs)} jobs on FlexJobs")
        time.sleep(1)

        print("[8/15] Searching Remote.co...")
        remoteco_jobs = self.search_remote_co(keywords, max_per_source)
        all_jobs.extend(remoteco_jobs)
        print(f"Found {len(remoteco_jobs)} jobs on Remote.co")
        time.sleep(1)

        print("[9/15] Searching Wellfound...")
        wellfound_jobs = self.search_wellfound(keywords, max_per_source)
        all_jobs.extend(wellfound_jobs)
        print(f"Found {len(wellfound_jobs)} jobs on Wellfound")
        time.sleep(1)

        print("[10/15] Searching Upwork...")
        upwork_jobs = self.search_upwork(keywords, max_per_source)
        all_jobs.extend(upwork_jobs)
        print(f"Found {len(upwork_jobs)} jobs on Upwork")
        time.sleep(1)

        print("[11/15] Searching Working Nomads...")
        working_jobs = self.search_workingmads(keywords, max_per_source)
        all_jobs.extend(working_jobs)
        print(f"Found {len(working_jobs)} jobs on Working Nomads")
        time.sleep(1)

        print("[12/15] Searching Hubstaff Talent...")
        hubstaff_jobs = self.search_hubstaff_talent(keywords, max_per_source)
        all_jobs.extend(hubstaff_jobs)
        print(f"Found {len(hubstaff_jobs)} jobs on Hubstaff Talent")
        time.sleep(1)

        print("[13/15] Searching The Muse...")
        muse_jobs = self.search_themuse(keywords, max_per_source)
        all_jobs.extend(muse_jobs)
        print(f"Found {len(muse_jobs)} jobs on The Muse")
        time.sleep(1)

        print("[14/15] Searching Dribbble...")
        dribbble_jobs = self.search_dribbble(keywords, max_per_source)
        all_jobs.extend(dribbble_jobs)
        print(f"Found {len(dribbble_jobs)} jobs on Dribbble")
        time.sleep(1)
        
        # Remove duplicates based on title and company
        unique_jobs = []
        seen = set()
        
        for job in all_jobs:
            key = (job['title'].lower(), job['company'].lower())
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        print(f"\n✓ Total unique jobs found: {len(unique_jobs)} (from {len(all_jobs)} total)")
        
        return unique_jobs

    def filter_jobs_by_skills(self, jobs: List[Dict], user_skills: List[str], min_match: int = 2) -> List[Dict]:
        """Filter jobs based on skill matching"""
        filtered = []
        
        for job in jobs:
            # Combine title and description for matching
            job_text = (job.get('title', '') + ' ' + job.get('description', '')).lower()
            
            matches = sum(1 for skill in user_skills if skill.lower() in job_text)
            
            if matches >= min_match:
                job['skill_matches'] = matches
                filtered.append(job)
        
        # Sort by skill matches (descending)
        filtered.sort(key=lambda x: x.get('skill_matches', 0), reverse=True)
        
        return filtered


if __name__ == "__main__":
    # Test the scraper
    scraper = JobScraper()
    jobs = scraper.search_all_sources("Python Developer", "Bangalore", max_per_source=3)
    
    for i, job in enumerate(jobs, 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Company: {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   Link: {job['link']}")
