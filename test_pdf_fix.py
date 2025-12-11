from pdf_generator import PDFResumeGenerator
from ats_resume_generator import ATSResumeGenerator
from resume_extractor import ResumeExtractor

# Extract resume
re = ResumeExtractor('PradeepKumar_Prajapati_Resume.pdf')
data = re.analyze_resume()

# Generate text resume
gen = ATSResumeGenerator(data)
resume_text = gen.generate_ats_resume('Backend Developer', 'Java Spring Node AWS Docker', 'Test Company')

print('Resume length:', len(resume_text))
print('\nSections in resume:')
for section in ['Professional Summary', 'Technologies', 'Work Experience', 'Projects', 'Education']:
    print(f'  - {section}:', section in resume_text)

# Generate PDF
pdf = PDFResumeGenerator()
pdf.generate_pdf(resume_text, 'test_check.pdf', 'Backend Developer')

print('\n✓ Test PDF generated: test_check.pdf')
print('Please open test_check.pdf to verify all sections are present')
