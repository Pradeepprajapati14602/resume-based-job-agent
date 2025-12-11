"""
Main Job Search & ATS Resume Agent
Orchestrates the complete workflow:
1. Extract resume data
2. Search for relevant jobs (job boards + company portals + Perplexity AI)
3. Generate customized ATS resumes
4. Output JSON for Google Sheets
"""
import json
import sys
import os
from typing import List, Dict
from resume_extractor import ResumeExtractor
from job_scraper import JobScraper
from company_portals_scraper import CompanyPortalScraper
from perplexity_search import PerplexityJobSearch
from ats_resume_generator import ATSResumeGenerator
from pdf_generator import PDFResumeGenerator


class JobSearchAgent:
    def __init__(self, resume_pdf_path: str):
        self.resume_path = resume_pdf_path
        self.resume_data = {}
        self.jobs = []
        self.results = []
    
    def step1_extract_resume(self):
        """Step 1: Extract and analyze resume"""
        print("\n" + "="*60)
        print("STEP 1: EXTRACTING RESUME DATA")
        print("="*60)
        
        extractor = ResumeExtractor(self.resume_path)
        self.resume_data = extractor.analyze_resume()
        
        print(extractor.get_summary())
        
        return self.resume_data
    
    def step2_search_jobs(self, job_titles: List[str], locations: List[str], max_jobs_per_search: int = 3, 
                         search_company_portals: bool = True, use_perplexity: bool = True):
        """Step 2: Search for relevant jobs from job boards, company portals, and Perplexity AI"""
        print("\n" + "="*60)
        print("STEP 2: SEARCHING FOR JOBS")
        print("="*60)
        
        # Dynamic Title Generation
        if not job_titles:
            print("\n⚠ No job titles provided. Generating from resume skills...")
            skills = self.resume_data.get('skills', [])
            if skills:
                # Take top 3 skills and append "Developer" or "Engineer"
                top_skills = skills[:3]
                job_titles = [f"{skill} Developer" for skill in top_skills]
                print(f"✓ Generated titles: {', '.join(job_titles)}")
            else:
                print("⚠ No skills found in resume. Defaulting to 'Software Engineer'")
                job_titles = ["Software Engineer"]
        
        all_jobs = []
        
        # Part A: Search job boards (Indeed, LinkedIn, Naukri)
        print("\n--- Part A: Job Boards ---")
        scraper = JobScraper()
        
        for title in job_titles:
            for location in locations:
                print(f"\nSearching: {title} in {location}")
                jobs = scraper.search_all_sources(title, location, max_per_source=max_jobs_per_search)
                all_jobs.extend(jobs)
        
        # Part B: Search company career portals
        if search_company_portals:
            print("\n--- Part B: Company Career Portals ---")
            portal_scraper = CompanyPortalScraper()
            
            for location in locations:
                print(f"\nSearching company portals for location: {location}")
                portal_jobs = portal_scraper.search_all_company_portals(
                    keywords=job_titles,
                    location=location,
                    max_companies=20  # Increased to search more companies
                )
                all_jobs.extend(portal_jobs)
        
        # Part C: Search with Perplexity AI (if API key available)
        if use_perplexity:
            print("\n--- Part C: Perplexity AI Search ---")
            perplexity = PerplexityJobSearch()
            
            if perplexity.api_key:
                print("🤖 Using Perplexity AI for intelligent job search...")
                
                # Get user skills for better search
                user_skills = self.resume_data.get('skills', [])
                user_experience = self.resume_data.get('experience', '')
                
                perplexity_jobs = perplexity.search_jobs_with_perplexity(
                    job_titles=job_titles,
                    locations=locations,
                    skills=user_skills,
                    experience=user_experience
                )
                
                if perplexity_jobs:
                    all_jobs.extend(perplexity_jobs)
                    print(f"\n✓ Perplexity AI found {len(perplexity_jobs)} additional jobs")
                else:
                    print("\n- No additional jobs from Perplexity AI")
            else:
                print("\n⚠️  Perplexity API key not configured")
                print("   To enable AI-powered search:")
                print('   Set environment variable: $env:PERPLEXITY_API_KEY="your-key"')
                print("   Get key from: https://www.perplexity.ai/settings/api")
        
        # Remove duplicates based on link
        unique_jobs = []
        seen_links = set()
        for job in all_jobs:
            link = job.get('link', '')
            if link and link not in seen_links:
                seen_links.add(link)
                unique_jobs.append(job)
        
        self.jobs = unique_jobs
        
        print(f"\n✓ Total unique jobs found: {len(self.jobs)}")
        
        return self.jobs
    
    def step3_fetch_job_descriptions(self, max_jobs: int = 10):
        """Step 3: Fetch detailed job descriptions"""
        print("\n" + "="*60)
        print("STEP 3: FETCHING JOB DESCRIPTIONS")
        print("="*60)
        
        scraper = JobScraper()
        
        # Don't limit Perplexity jobs - process all of them
        perplexity_jobs = [j for j in self.jobs if j.get('source') == 'Perplexity AI']
        other_jobs = [j for j in self.jobs if j.get('source') != 'Perplexity AI']
        
        # Limit other jobs but keep ALL Perplexity jobs
        jobs_to_process = perplexity_jobs + other_jobs[:max(1, max_jobs - len(perplexity_jobs))]
        
        print(f"\nProcessing {len(jobs_to_process)} jobs:")
        print(f"  - Perplexity AI: {len(perplexity_jobs)} jobs")
        print(f"  - Other sources: {len(jobs_to_process) - len(perplexity_jobs)} jobs")
        
        for i, job in enumerate(jobs_to_process, 1):
            print(f"\n[{i}/{len(jobs_to_process)}] Fetching description for: {job['title']}")
            
            # Perplexity jobs already have descriptions, skip fetching
            if job.get('source') == 'Perplexity AI':
                if job.get('description'):
                    print(f"   ✓ Description already available ({len(job['description'])} characters)")
                else:
                    print(f"   - No description available")
            elif job.get('link'):
                description = scraper.get_job_description(job['link'])
                job['description'] = description
                print(f"   ✓ Got {len(description)} characters")
            else:
                print("   ✗ No link available")
        
        self.jobs = jobs_to_process
        
        return self.jobs
    
    def step4_filter_relevant_jobs(self, min_skill_matches: int = 2):
        """Step 4: Filter jobs based on skill matching"""
        print("\n" + "="*60)
        print("STEP 4: FILTERING RELEVANT JOBS")
        print("="*60)
        
        scraper = JobScraper()
        user_skills = self.resume_data.get('skills', [])
        
        print(f"User skills: {', '.join(user_skills[:10])}")
        print(f"Minimum skill matches required: {min_skill_matches}")
        
        # Separate Perplexity and other jobs
        perplexity_jobs = [j for j in self.jobs if j.get('source') == 'Perplexity AI']
        other_jobs = [j for j in self.jobs if j.get('source') != 'Perplexity AI']
        
        # Filter other jobs by skill matching
        filtered_other_jobs = scraper.filter_jobs_by_skills(other_jobs, user_skills, min_skill_matches)
        
        # Keep ALL Perplexity jobs (they are already AI-filtered and relevant)
        # But still mark skill matches for sorting
        for job in perplexity_jobs:
            job_text = (job.get('title', '') + ' ' + job.get('description', '')).lower()
            matches = sum(1 for skill in user_skills if skill.lower() in job_text)
            job['skill_matches'] = max(matches, min_skill_matches)  # Ensure they pass filter
        
        # Combine: Perplexity jobs + filtered other jobs
        filtered_jobs = perplexity_jobs + filtered_other_jobs
        
        # Sort by skill matches
        filtered_jobs.sort(key=lambda x: x.get('skill_matches', 0), reverse=True)
        
        print(f"\n✓ Total relevant jobs: {len(filtered_jobs)}")
        print(f"  - Perplexity AI: {len(perplexity_jobs)} jobs (all kept)")
        print(f"  - Other sources: {len(filtered_other_jobs)} jobs (filtered)")
        
        # Show top jobs
        for i, job in enumerate(filtered_jobs[:15], 1):
            source_label = f"[{job.get('source', 'Unknown')}]"
            print(f"   {i}. {job['title']} at {job['company']} {source_label} (Matches: {job.get('skill_matches', 0)})")
        
        if len(filtered_jobs) > 15:
            print(f"   ... and {len(filtered_jobs) - 15} more jobs")
        
        self.jobs = filtered_jobs
        
        return filtered_jobs
    
    def step5_generate_resumes(self):
        """Step 5: Generate ATS-optimized resumes for each job"""
        print("\n" + "="*60)
        print("STEP 5: GENERATING CUSTOMIZED RESUMES")
        print("="*60)
        
        generator = ATSResumeGenerator(self.resume_data)
        
        print(f"Generating {len(self.jobs)} customized resumes...")
        
        self.results = generator.generate_multiple_resumes(self.jobs)
        
        print(f"\n✓ Generated {len(self.results)} ATS-optimized resumes")
        
        return self.results
    
    def step6_generate_pdfs(self, output_dir: str = "resumes"):
        """Step 6: Generate PDF files for each resume"""
        print("\n" + "="*60)
        print("STEP 6: GENERATING PDF RESUMES")
        print("="*60)
        
        pdf_generator = PDFResumeGenerator()
        
        print(f"Creating PDF files in '{output_dir}' directory...")
        
        self.results = pdf_generator.generate_multiple_pdfs(self.results, output_dir)
        
        # Count successful PDFs
        pdf_count = sum(1 for r in self.results if r.get('resume_pdf_path'))
        
        print(f"\n✓ Generated {pdf_count} PDF files")
        
        return self.results
    
    def step7_export_json(self, output_file: str = "job_applications.json"):
        """Step 7: Export results as JSON"""
        print("\n" + "="*60)
        print("STEP 7: EXPORTING TO JSON")
        print("="*60)
        
        # Ensure all resumes have required fields
        for result in self.results:
            if not result.get('company'):
                result['company'] = 'Unknown Company'
            if not result.get('jd'):
                result['jd'] = ''
            if not result.get('link'):
                result['link'] = ''
            if not result.get('updated_resume'):
                result['updated_resume'] = ''
            if not result.get('title'):
                result['title'] = 'Unknown Position'
            if not result.get('location'):
                result['location'] = 'Not specified'
            if not result.get('resume_pdf_path'):
                result['resume_pdf_path'] = ''
        
        # Write to file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Exported to: {output_file}")
        print(f"✓ Total records: {len(self.results)}")
        
        # Count by source
        perplexity_count = sum(1 for r in self.results if 'Perplexity' in str(r.get('link', '')))
        linkedin_count = sum(1 for r in self.results if 'linkedin' in str(r.get('link', '')))
        pdf_count = sum(1 for r in self.results if r.get('resume_pdf_path'))
        
        print(f"\nBreakdown by source:")
        print(f"  - Perplexity AI: {perplexity_count} jobs")
        print(f"  - LinkedIn: {linkedin_count} jobs")
        print(f"  - Other: {len(self.results) - perplexity_count - linkedin_count} jobs")
        print(f"\nResume PDFs generated: {pdf_count}/{len(self.results)}")
        
        # Print summary
        print("\n" + "="*60)
        print("SUMMARY (Showing first 15)")
        print("="*60)
        for i, result in enumerate(self.results[:15], 1):
            print(f"\n{i}. {result['title']} at {result.get('company', 'Unknown')}")
            print(f"   Location: {result.get('location', 'Not specified')}")
            print(f"   Link: {result['link'][:80]}...")
            print(f"   JD length: {len(result.get('jd', ''))} characters")
            print(f"   Resume length: {len(result['updated_resume'])} characters")
            if result.get('resume_pdf_path'):
                print(f"   PDF: {result['resume_pdf_path']}")
        
        if len(self.results) > 15:
            print(f"\n... and {len(self.results) - 15} more jobs in the JSON file")
        
        return output_file
    
    def run_complete_workflow(self, 
                            job_titles: List[str], 
                            locations: List[str], 
                            max_jobs: int = 10,
                            max_jobs_per_search: int = 3,
                            min_skill_matches: int = 2,
                            search_company_portals: bool = True,
                            use_perplexity: bool = True):
        """Run the complete job search and resume generation workflow"""
        
        print("\n")
        print("*"*60)
        print("*" + " "*58 + "*")
        print("*" + "  JOB SEARCH & ATS RESUME AGENT".center(58) + "*")
        print("*" + " "*58 + "*")
        print("*"*60)
        
        try:
            # Step 1: Extract resume
            self.step1_extract_resume()
            
            # Step 2: Search jobs (job boards + company portals + Perplexity AI)
            self.step2_search_jobs(job_titles, locations, max_jobs_per_search, search_company_portals, use_perplexity)
            
            if not self.jobs:
                print("\n✗ No jobs found. Please try different search criteria.")
                return None
            
            # Step 3: Fetch job descriptions
            self.step3_fetch_job_descriptions(max_jobs)
            
            # Step 4: Filter relevant jobs
            self.step4_filter_relevant_jobs(min_skill_matches)
            
            if not self.jobs:
                print("\n✗ No relevant jobs found after filtering.")
                return None
            
            # Step 5: Generate resumes
            self.step5_generate_resumes()
            
            # Step 6: Generate PDF files
            self.step6_generate_pdfs()
            
            # Step 7: Export JSON
            output_file = self.step7_export_json()
            
            print("\n" + "="*60)
            print("✓ WORKFLOW COMPLETED SUCCESSFULLY!")
            print("="*60)
            print(f"\nResults saved to: {output_file}")
            print("Resume PDFs saved in: resumes/ directory")
            print("\nYou can now:")
            print("1. Import the JSON file into Google Sheets")
            print("2. Use the PDF resumes to apply for jobs")
            print("3. Run the agent again with different criteria")
            
            return output_file
            
        except Exception as e:
            print(f"\n[X] Error in workflow: {e}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Main entry point with example usage"""
    
    # Configuration
    RESUME_PDF = "PradeepKumar_Prajapati_Resume.pdf"
    
    # User preferences (customize these)
    JOB_TITLES = []  # Empty to trigger dynamic generation from resume
    
    LOCATIONS = [
        "Remote",
        "Bangalore",
        "Pune"
    ]
    
    MAX_JOBS = 1000  # Set to high number to capture all results
    MAX_JOBS_PER_SEARCH = 10  # Increased to get more results per source
    MIN_SKILL_MATCHES = 2  # Minimum skill matches for relevance
    SEARCH_COMPANY_PORTALS = True  # Enable company career portal search
    USE_PERPLEXITY_AI = True  # Enable Perplexity AI for intelligent search
    
    # Create and run agent
    agent = JobSearchAgent(RESUME_PDF)
    
    result = agent.run_complete_workflow(
        job_titles=JOB_TITLES,
        locations=LOCATIONS,
        max_jobs=MAX_JOBS,
        max_jobs_per_search=MAX_JOBS_PER_SEARCH,
        min_skill_matches=MIN_SKILL_MATCHES,
        search_company_portals=SEARCH_COMPANY_PORTALS,
        use_perplexity=USE_PERPLEXITY_AI
    )
    
    if result:
        print(f"\n[+] Success! Check {result} for results.")
    else:
        print("\n[-] Workflow failed. Please check the errors above.")


if __name__ == "__main__":
    main()
