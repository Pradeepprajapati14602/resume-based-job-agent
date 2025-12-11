"""
Test script for remote job boards integration
"""
from job_scraper import JobScraper

def test_remote_boards():
    scraper = JobScraper()
    
    print("=" * 70)
    print("TESTING REMOTE JOB BOARDS INTEGRATION")
    print("=" * 70)
    
    # Test individual remote job boards
    keywords = "Python Developer"
    
    print("\n\n1. Testing WeWorkRemotely...")
    print("-" * 70)
    wwr_jobs = scraper.search_weworkremotely(keywords, max_results=3)
    print(f"Results: {len(wwr_jobs)} jobs found")
    for job in wwr_jobs:
        print(f"  • {job['title']} at {job['company']}")
    
    print("\n\n2. Testing Remotive...")
    print("-" * 70)
    remotive_jobs = scraper.search_remotive(keywords, max_results=3)
    print(f"Results: {len(remotive_jobs)} jobs found")
    for job in remotive_jobs:
        print(f"  • {job['title']} at {job['company']}")
    
    print("\n\n3. Testing JustRemote...")
    print("-" * 70)
    justremote_jobs = scraper.search_justremote(keywords, max_results=3)
    print(f"Results: {len(justremote_jobs)} jobs found")
    for job in justremote_jobs:
        print(f"  • {job['title']} at {job['company']}")
    
    print("\n\n4. Testing search_all_sources() integration...")
    print("-" * 70)
    all_jobs = scraper.search_all_sources(keywords, "Remote", max_per_source=2)
    print(f"\nFinal Results: {len(all_jobs)} unique jobs")
    
    # Count by source
    sources = {}
    for job in all_jobs:
        source = job.get('source', 'Unknown')
        sources[source] = sources.get(source, 0) + 1
    
    print("\nJobs by source:")
    for source, count in sources.items():
        print(f"  {source}: {count}")
    
    print("\n" + "=" * 70)
    print("✓ TEST COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    test_remote_boards()
