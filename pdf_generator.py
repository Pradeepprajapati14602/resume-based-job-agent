"""
PDF Resume Generator
Converts text resume to professional PDF format
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from typing import Dict
import os
import re


class PDFResumeGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for resume"""
        # Header style
        self.styles.add(ParagraphStyle(
            name='CustomHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Contact style
        self.styles.add(ParagraphStyle(
            name='Contact',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#333333'),
            spaceAfter=16,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            borderWidth=1,
            borderColor=colors.HexColor('#333333'),
            borderPadding=4
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName='Helvetica',
            leading=14
        ))
    
    def _clean_text(self, text: str) -> str:
        """Clean text for PDF generation"""
        # Remove excessive equals signs
        text = re.sub(r'={3,}', '', text)
        # Replace special characters
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        return text
    
    def _parse_resume_sections(self, resume_text: str) -> Dict[str, str]:
        """Parse resume text into sections"""
        sections = {}
        current_section = 'header'
        current_content = []
        
        lines = resume_text.split('\n')
        
        for line in lines:
            line_stripped = line.strip()
            
            if not line_stripped:
                # Keep empty lines within sections
                if current_section != 'header':
                    current_content.append('')
                continue
            
            # Check if line is a section header (exact match)
            if line_stripped in ['Professional Summary', 'Technologies', 'Work Experience', 
                                'Projects', 'Education', 'Technical Skills', 
                                'Professional Experience', 'Certifications']:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                
                # Map section names to keys
                section_map = {
                    'Professional Summary': 'professional',
                    'Technologies': 'technologies',
                    'Technical Skills': 'technologies',
                    'Work Experience': 'experience',
                    'Professional Experience': 'experience',
                    'Projects': 'projects',
                    'Education': 'education',
                    'Certifications': 'certifications'
                }
                
                current_section = section_map.get(line_stripped, line_stripped.lower())
                current_content = []
            else:
                # Add line to current section
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def generate_pdf(self, resume_text: str, output_path: str, job_title: str = None) -> str:
        """Generate PDF from resume text"""
        try:
            # Create PDF
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.75*inch,
                bottomMargin=0.75*inch
            )
            
            story = []
            
            # Clean text
            resume_text = self._clean_text(resume_text)
            
            # Parse sections
            sections = self._parse_resume_sections(resume_text)
            
            # Add header (name and contact)
            if 'header' in sections:
                header_lines = sections['header'].split('\n')
                if header_lines:
                    # Name
                    name = header_lines[0]
                    story.append(Paragraph(name, self.styles['CustomHeader']))
                    story.append(Spacer(1, 0.1*inch))
                    
                    # Contact info
                    contact_info = ' | '.join(header_lines[1:])
                    story.append(Paragraph(contact_info, self.styles['Contact']))
            
            story.append(Spacer(1, 0.2*inch))
            
            # Add job title if provided
            if job_title:
                story.append(Paragraph(
                    f"<b>Applying for: {job_title}</b>", 
                    self.styles['Contact']
                ))
                story.append(Spacer(1, 0.1*inch))
            
            # Add each section
            section_order = [
                ('professional', 'PROFESSIONAL SUMMARY'),
                ('technologies', 'TECHNOLOGIES'),
                ('experience', 'WORK EXPERIENCE'),
                ('projects', 'PROJECTS'),
                ('education', 'EDUCATION'),
                ('certifications', 'CERTIFICATIONS')
            ]
            
            for section_key, section_title in section_order:
                if section_key in sections:
                    # Section header
                    story.append(Paragraph(section_title, self.styles['SectionHeader']))
                    story.append(Spacer(1, 0.1*inch))
                    
                    # Section content
                    content = sections[section_key]
                    
                    # Split into lines and process
                    lines = content.split('\n')
                    for line in lines:
                        if line.strip():
                            # Handle bullet points
                            if line.strip().startswith('•') or line.strip().startswith('-'):
                                line = '• ' + line.strip().lstrip('•-').strip()
                            
                            story.append(Paragraph(line, self.styles['CustomBody']))
                        else:
                            story.append(Spacer(1, 0.05*inch))
            
            # Build PDF
            doc.build(story)
            
            return output_path
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return None
    
    def generate_multiple_pdfs(self, jobs_with_resumes: list, output_dir: str = "resumes") -> list:
        """Generate PDFs for multiple jobs"""
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        results = []
        
        for i, job in enumerate(jobs_with_resumes, 1):
            try:
                company = job.get('company', 'Company')
                title = job.get('title', 'Position')
                resume_text = job.get('updated_resume', '')
                
                if not resume_text:
                    print(f"[{i}] Skipping {company} - No resume text")
                    continue
                
                # Create safe filename
                safe_company = re.sub(r'[^\w\s-]', '', company).strip()
                safe_title = re.sub(r'[^\w\s-]', '', title).strip()[:50]
                filename = f"{i:03d}_{safe_company}_{safe_title}.pdf"
                output_path = os.path.join(output_dir, filename)
                
                print(f"[{i}] Generating PDF for {company} - {title}")
                
                # Generate PDF
                pdf_path = self.generate_pdf(resume_text, output_path, title)
                
                if pdf_path:
                    # Add PDF path to job data
                    job['resume_pdf_path'] = pdf_path
                    results.append(job)
                    print(f"    ✓ Saved to: {pdf_path}")
                else:
                    print(f"    ✗ Failed to generate PDF")
                    job['resume_pdf_path'] = ''
                    results.append(job)
                
            except Exception as e:
                print(f"[{i}] Error processing {job.get('company', 'Unknown')}: {e}")
                job['resume_pdf_path'] = ''
                results.append(job)
        
        return results


if __name__ == "__main__":
    # Test
    generator = PDFResumeGenerator()
    
    test_resume = """
PRADEEPKUMAR PRAJAPATI
==================================================
Email: pradeep@example.com
Phone: +91-9004819557

PROFESSIONAL SUMMARY
==================================================
Backend Developer with 7+ years of experience in designing, developing, and deploying scalable applications.

TECHNICAL SKILLS
==================================================
Languages: Python, Java, JavaScript, Node.js
Frameworks: Django, FastAPI, Spring Boot, React
Cloud: AWS, Docker, Kubernetes

PROFESSIONAL EXPERIENCE
==================================================
Full Stack Engineer | OPS Combinator Pvt. Ltd. | Mumbai
Apr 2023 – Present
- Developed microservices architecture
- Implemented CI/CD pipelines

EDUCATION
==================================================
B.S.C in Computer Science | Thakur College
2019 - 2022
"""
    
    generator.generate_pdf(test_resume, "test_resume.pdf", "Backend Developer")
    print("Test PDF generated!")
