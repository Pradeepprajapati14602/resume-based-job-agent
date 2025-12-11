"""
Remote Jobs Only Search Script
Run this script to search ONLY for Remote jobs.
"""
from main_agent import JobSearchAgent

def main():
    print("\n" + "="*60)
    print("REMOTE JOBS SEARCH MODE")
    print("="*60)
    
    # Configuration
    RESUME_PDF = "PradeepKumar_Prajapati_Resume.pdf"
    
    # Force location to Remote only
    LOCATIONS = ["Remote"]
    
    # Keep dynamic titles (empty list) or define specific ones
    # An empty list will extract skills from your resume, just like the main agent
    JOB_TITLES = []
    
    # Settings
    MAX_JOBS = 1000
    MAX_JOBS_PER_SEARCH = 10
    MIN_SKILL_MATCHES = 2
    
    # Create and run agent
    agent = JobSearchAgent(RESUME_PDF)
    
    result = agent.run_complete_workflow(
        job_titles=JOB_TITLES,
        locations=LOCATIONS,
        max_jobs=MAX_JOBS,
        max_jobs_per_search=MAX_JOBS_PER_SEARCH,
        min_skill_matches=MIN_SKILL_MATCHES,
        search_company_portals=True,
        use_perplexity=True
    )
    
    if result:
        print(f"\n[+] Success! Remote jobs saved to {result}")
    else:
        print("\n[-] Workflow failed.")

if __name__ == "__main__":
    main()
