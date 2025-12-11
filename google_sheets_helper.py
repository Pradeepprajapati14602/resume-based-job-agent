"""
Google Sheets Helper
This script helps you import the job_applications.json into Google Sheets
"""
import json
import csv


def json_to_csv(json_file='job_applications.json', csv_file='job_applications.csv'):
    """Convert JSON to CSV for easy Google Sheets import"""
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not data:
        print("No data found in JSON file")
        return
    
    # Write to CSV
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['jb', 'title', 'location', 'link', 'updated_resume'])
        writer.writeheader()
        writer.writerows(data)
    
    print(f"✓ Converted to CSV: {csv_file}")
    print(f"✓ Total rows: {len(data)}")
    print("\nYou can now:")
    print("1. Open Google Sheets")
    print("2. File > Import > Upload")
    print(f"3. Upload {csv_file}")
    print("4. Data will populate in columns: jb, link, updated_resume, title")


def print_summary(json_file='job_applications.json'):
    """Print a summary of all jobs"""
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("\n" + "="*70)
    print("JOB APPLICATIONS SUMMARY")
    print("="*70)
    
    for i, job in enumerate(data, 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Company: {job['jb']}")
        print(f"   Location: {job.get('location', 'Not specified')}")
        print(f"   Link: {job['link'][:60]}...")
        print(f"   Resume Length: {len(job['updated_resume'])} characters")
    
    print(f"\n{'='*70}")
    print(f"Total Applications: {len(data)}")
    print("="*70)


def extract_single_resume(json_file='job_applications.json', index=0, output_file=None):
    """Extract a single resume to a text file"""
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if index >= len(data):
        print(f"Error: Index {index} out of range. Only {len(data)} jobs available.")
        return
    
    job = data[index]
    
    if not output_file:
        output_file = f"resume_{job['jb'].replace(' ', '_')}_{job['title'].replace(' ', '_')}.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(job['updated_resume'])
    
    print(f"✓ Extracted resume for: {job['title']} at {job['jb']}")
    print(f"✓ Saved to: {output_file}")


def extract_all_resumes(json_file='job_applications.json', output_dir='resumes'):
    """Extract all resumes to individual text files"""
    import os
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\nExtracting {len(data)} resumes to '{output_dir}' folder...")
    
    for i, job in enumerate(data, 1):
        # Create safe filename
        company = job['jb'].replace(' ', '_').replace('/', '_')
        title = job['title'].replace(' ', '_').replace('/', '_')
        filename = f"{i:02d}_{company}_{title}.txt"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(job['updated_resume'])
        
        print(f"   {i}. {filename}")
    
    print(f"\n✓ All resumes extracted to '{output_dir}' folder")


if __name__ == "__main__":
    import sys
    
    print("\n" + "="*70)
    print("GOOGLE SHEETS HELPER TOOL")
    print("="*70)
    
    # Check if JSON file exists
    try:
        with open('job_applications.json', 'r') as f:
            pass
    except FileNotFoundError:
        print("\n✗ Error: job_applications.json not found!")
        print("Please run main_agent.py first to generate the job data.")
        sys.exit(1)
    
    # Menu
    print("\nWhat would you like to do?")
    print("1. Convert JSON to CSV (for Google Sheets)")
    print("2. Print summary of all jobs")
    print("3. Extract a single resume to text file")
    print("4. Extract all resumes to separate files")
    print("5. Exit")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == '1':
        json_to_csv()
    elif choice == '2':
        print_summary()
    elif choice == '3':
        print_summary()
        index = int(input("\nEnter job number to extract (1-10): ")) - 1
        extract_single_resume(index=index)
    elif choice == '4':
        extract_all_resumes()
    else:
        print("Exiting...")
