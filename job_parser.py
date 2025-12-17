import re
import json
from typing import Dict, Any, List
import pdfplumber

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF file using pdfplumber."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def clean_skills(skills_text: str) -> list:
    """Clean and process skills text to extract only skills."""
    # Remove bullet points and other markers
    skills_text = re.sub(r'[●•▪️]', '', skills_text)
    
    # Split by newlines and common delimiters
    skills = []
    for line in skills_text.split('\n'):
        # Skip lines containing responsibilities or other non-skill content
        if any(x in line.lower() for x in ['responsibilities', 'stipend', 'start date', 'who can apply']):
            continue
        # Split by commas and semicolons
        parts = re.split(r'[,;]', line)
        for part in parts:
            skill = part.strip()
            if skill and not any(x in skill.lower() for x in ['responsibilities', 'stipend', 'start date', 'who can apply']):
                skills.append(skill)
    
    # Remove duplicates and sort
    return sorted(set(skills))

def extract_stipend(text: str) -> str:
    """Extract stipend information from text."""
    stipend_pattern = r'(?i)Stipend:\s*([^\n]+)'
    stipend_match = re.search(stipend_pattern, text)
    if stipend_match:
        return stipend_match.group(1).strip()
    return None

def normalize_job_education(education_text: str) -> List[str]:
    """Normalize and split job education requirements into individual degrees."""
    if not education_text:
        return []
    
    # Degree mapping for normalization
    degree_mapping = {
        # Bachelor degrees
        'b.tech': 'B.Tech', 'btech': 'B.Tech', 'b tech': 'B.Tech', 'bachelor of technology': 'B.Tech',
        'b.e.': 'B.E.', 'be': 'B.E.', 'bachelor of engineering': 'B.E.',
        'b.sc': 'B.Sc', 'bsc': 'B.Sc', 'b sc': 'B.Sc', 'bachelor of science': 'B.Sc',
        'b.com': 'B.Com', 'bcom': 'B.Com', 'b com': 'B.Com', 'bachelor of commerce': 'B.Com',
        'bca': 'BCA', 'bachelor of computer applications': 'BCA',
        'bba': 'BBA', 'bachelor of business administration': 'BBA',
        
        # Master degrees
        'm.tech': 'M.Tech', 'mtech': 'M.Tech', 'm tech': 'M.Tech', 'master of technology': 'M.Tech',
        'm.e.': 'M.E.', 'me': 'M.E.', 'master of engineering': 'M.E.',
        'm.sc': 'M.Sc', 'msc': 'M.Sc', 'm sc': 'M.Sc', 'master of science': 'M.Sc',
        'm.com': 'M.Com', 'mcom': 'M.Com', 'm com': 'M.Com', 'master of commerce': 'M.Com',
        'mca': 'MCA', 'master of computer applications': 'MCA',
        'mba': 'MBA', 'master of business administration': 'MBA',
        
        # Other degrees
        'phd': 'Ph.D.', 'ph.d': 'Ph.D.', 'doctor of philosophy': 'Ph.D.',
        'diploma': 'Diploma', 'certificate': 'Certificate'
    }
    
    # Normalize the education text
    education_lower = education_text.lower()
    
    # Split by different separators
    degrees = []
    
    # Handle "or equivalent" and similar phrases
    education_lower = education_lower.replace('or equivalent', '').replace('or similar', '').replace('or related', '')
    
    # Split by different separators in order of preference
    if '/' in education_lower:
        parts = education_lower.split('/')
    elif ',' in education_lower:
        parts = education_lower.split(',')
    elif ' or ' in education_lower:
        parts = education_lower.split(' or ')
    elif ' and ' in education_lower:
        parts = education_lower.split(' and ')
    else:
        parts = [education_lower]
    
    # Process each part
    for part in parts:
        part = part.strip()
        if not part:
            continue
            
        # Try to match with degree mapping
        normalized_degree = None
        for pattern, normalized in degree_mapping.items():
            if pattern in part:
                normalized_degree = normalized
                break
        
        if normalized_degree:
            degrees.append(normalized_degree)
        else:
            # If no exact match, keep the original part
            degrees.append(part.title())
    
    return degrees

def parse_job_post(text: str) -> Dict[str, Any]:
    result = {}
    label_map = {
        'job_title': 'Job Title:',
        'company_name': 'Company:',
        'location': 'Location:',
        'job_type': 'Job Type:',
        'experience': 'Experience',
        'education': 'Education',
        'apply_by': 'Apply By:',
    }
    
    # First extract all the labeled fields
    for line in text.splitlines():
        for key, label in label_map.items():
            if line.strip().lower().startswith(label.lower()):
                # Clean the extracted value by removing the label and any leading/trailing whitespace
                value = line.split(label, 1)[1].strip() if label in line else line.split(label.lower(), 1)[1].strip()
                # Remove any leading colons or special characters
                value = re.sub(r'^[:;\s]+', '', value)
                result[key] = value
    
    # Normalize education requirements
    if 'education' in result:
        result['education_degrees'] = normalize_job_education(result['education'])
    
    # Extract skills section
    skills_pattern = r'(?i)Skills Required:\s*(.*?)(?=\n\s*(?:Responsibilities:|Stipend:|Start Date:|Who Can Apply:|$))'
    skills_match = re.search(skills_pattern, text, re.DOTALL)
    if skills_match:
        skills_text = skills_match.group(1).strip()
        result['skills'] = clean_skills(skills_text)
    else:
        result['skills'] = []
    
    # Extract stipend
    stipend = extract_stipend(text)
    if stipend:
        result['stipend'] = stipend
    
    return result

def extract_job_post(file_path: str) -> Dict[str, Any]:
    """Detect file type and extract job info."""
    if file_path.lower().endswith('.pdf'):
        text = extract_text_from_pdf(file_path)
    else:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    return parse_job_post(text)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python job_parser.py <job_post_file>")
        exit(1)
    file_path = sys.argv[1]
    job_info = extract_job_post(file_path)
    print(json.dumps(job_info, indent=4, ensure_ascii=False)) 