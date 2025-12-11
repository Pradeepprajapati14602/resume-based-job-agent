
from job_scraper import JobScraper
import time

def test_portals():
    scraper = JobScraper()
    keywords = "Python"
    
    print("Testing FlexJobs...")
    try:
        jobs = scraper.search_flexjobs(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

    print("Testing Remote.co...")
    try:
        jobs = scraper.search_remote_co(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)
    
    print("Testing Wellfound...")
    try:
        jobs = scraper.search_wellfound(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

    print("Testing Upwork...")
    try:
        jobs = scraper.search_upwork(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

    print("Testing Working Nomads...")
    try:
        jobs = scraper.search_workingmads(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)
    
    print("Testing Hubstaff Talent...")
    try:
        jobs = scraper.search_hubstaff_talent(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

    print("Testing The Muse...")
    try:
        jobs = scraper.search_themuse(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

    print("Testing Dribbble...")
    try:
        jobs = scraper.search_dribbble(keywords, 3)
        print(f"Found: {len(jobs)} jobs")
        for j in jobs[:1]: print(f" - {j['title']} at {j['company']}")
    except Exception as e:
        print(f"Failed: {e}")
    print("-" * 20)

if __name__ == "__main__":
    test_portals()
