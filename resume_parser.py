#!/usr/bin/env python3
import os
import re
import json
import logging
import pdfplumber
from pathlib import Path
from typing import Dict, Optional, List,Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ResumeParser:
    def __init__(self):
        """Initialize the ResumeParser with necessary patterns."""
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(?:\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from a PDF file."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = ' '.join(page.extract_text() for page in pdf.pages if page.extract_text())
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF {pdf_path}: {str(e)}")
            return ""

    def extract_email(self, text: str) -> Optional[str]:
        emails = re.findall(self.email_pattern, text)
        return emails[0] if emails else None

    def extract_phone(self, text: str) -> Optional[str]:
        phones = re.findall(self.phone_pattern, text)
        return phones[0] if phones else None

    def extract_name(self, text: str) -> Optional[str]:
        # Consider the first 10 lines for name extraction
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        top_lines = lines[:10]
        
        # 1. Look for 'Name:' label in first 10 lines
        for line in top_lines:
            if line.lower().startswith("name:"):
                possible = line.split(":", 1)[-1].strip()
                words = possible.split()
                if 1 <= len(words) <= 5 and all(any(c.isalpha() for c in w) for w in words):
                    return ' '.join(words)
        
        for line in top_lines:
            words = line.split()
            if (
                1 < len(words) <= 5
                and sum(any(c.isalpha() for c in w) and w[0].isupper() for w in words) >= len(words) - 1
                and not line.isupper()
                and all(any(c.isalpha() for c in w) for w in words)
                and not any(x in line.lower() for x in [
                    "curriculum", "vitae", "resume", "summary", "profile", "education", "experience", "skills", "projects", "contact", "email", "phone"
                ])
            ):
                return ' '.join(words)
        
        # 3. Fallback: first plausible line in first 10 lines
        for line in top_lines:
            words = line.split()
            if 1 < len(words) <= 5 and all(any(c.isalpha() for c in w) for w in words):
                return ' '.join(words)
        return None

    def extract_education(self, text: str) -> List[dict]:
        import re

        section_titles = [
            "education", "academic background", "academic qualifications", "academics", "educational qualifications",
            "qualification", "qualifications", "academic qualification", "academic qualifications"
        ]
        end_markers = ["experience", "projects", "certifications", "skills", "work history", "internships", "summary"]

        lower_text = text.lower()
        start_index = -1
        for title in section_titles:
            idx = lower_text.find(title)
            if idx != -1:
                start_index = idx
                break

        if start_index == -1:
            return []

        sliced_text = text[start_index:]
        end_index = len(sliced_text)
        for marker in end_markers:
            marker_idx = sliced_text.lower().find(marker)
            if marker_idx != -1 and marker_idx > 0:
                end_index = marker_idx
                break
        edu_block = sliced_text[:end_index]
        lines = [line.strip() for line in edu_block.split('\n') if line.strip()]

        # Skip section title lines
        lines = [line for line in lines if line.lower() not in section_titles and not line.lower().startswith(tuple(section_titles))]

        # Degree mapping for normalization
        degree_mapping = {
            # Bachelor degrees
            'b.tech': 'B.Tech', 'btech': 'B.Tech', 'b tech': 'B.Tech', 'bachelor of technology': 'B.Tech',
            'b.e.': 'B.E.', 'be': 'B.E.', 'bachelor of engineering': 'B.E.',
            'b.sc': 'B.Sc', 'bsc': 'B.Sc', 'b sc': 'B.Sc', 'bachelor of science': 'B.Sc',
            'b.com': 'B.Com', 'bcom': 'B.Com', 'b com': 'B.Com', 'bachelor of commerce': 'B.Com',
            'bca': 'BCA', 'bachelor of computer applications': 'BCA',
            'bba': 'BBA', 'bachelor of business administration': 'BBA',
            'b.arch': 'B.Arch', 'barch': 'B.Arch', 'bachelor of architecture': 'B.Arch',
            'b.pharm': 'B.Pharm', 'bpharm': 'B.Pharm', 'bachelor of pharmacy': 'B.Pharm',
            'b.des': 'B.Des', 'bdes': 'B.Des', 'bachelor of design': 'B.Des',
            'b.arts': 'B.A.', 'barts': 'B.A.', 'bachelor of arts': 'B.A.',
            
            # Master degrees
            'm.tech': 'M.Tech', 'mtech': 'M.Tech', 'm tech': 'M.Tech', 'master of technology': 'M.Tech',
            'm.e.': 'M.E.', 'me': 'M.E.', 'master of engineering': 'M.E.',
            'm.sc': 'M.Sc', 'msc': 'M.Sc', 'm sc': 'M.Sc', 'master of science': 'M.Sc',
            'm.com': 'M.Com', 'mcom': 'M.Com', 'm com': 'M.Com', 'master of commerce': 'M.Com',
            'mca': 'MCA', 'master of computer applications': 'MCA',
            'mba': 'MBA', 'master of business administration': 'MBA',
            'm.arch': 'M.Arch', 'march': 'M.Arch', 'master of architecture': 'M.Arch',
            'm.pharm': 'M.Pharm', 'mpharm': 'M.Pharm', 'master of pharmacy': 'M.Pharm',
            'm.des': 'M.Des', 'mdes': 'M.Des', 'master of design': 'M.Des',
            'm.arts': 'M.A.', 'marts': 'M.A.', 'master of arts': 'M.A.',
            
            # Other degrees
            'phd': 'Ph.D.', 'ph.d': 'Ph.D.', 'doctor of philosophy': 'Ph.D.',
            'diploma': 'Diploma', 'certificate': 'Certificate'
        }

        # Improved degree pattern to catch more variations
        degree_pattern = re.compile(
            r'\b(?:' + '|'.join([
                r'B\.?Tech(?:[A-Za-z\s]+)?', r'M\.?Tech(?:[A-Za-z\s]+)?',
                r'B\.?E\.?(?:[A-Za-z\s]+)?', r'M\.?E\.?(?:[A-Za-z\s]+)?',
                r'B\.?Sc(?:[A-Za-z\s]+)?', r'M\.?Sc(?:[A-Za-z\s]+)?',
                r'B\.?Com(?:[A-Za-z\s]+)?', r'M\.?Com(?:[A-Za-z\s]+)?',
                r'BCA', r'MCA', r'BBA', r'MBA',
                r'B\.?Arch(?:[A-Za-z\s]+)?', r'M\.?Arch(?:[A-Za-z\s]+)?',
                r'B\.?Pharm(?:[A-Za-z\s]+)?', r'M\.?Pharm(?:[A-Za-z\s]+)?',
                r'B\.?Des(?:[A-Za-z\s]+)?', r'M\.?Des(?:[A-Za-z\s]+)?',
                r'B\.?Arts(?:[A-Za-z\s]+)?', r'M\.?Arts(?:[A-Za-z\s]+)?',
                r'Ph\.?D(?:[A-Za-z\s]+)?', r'Diploma', r'Certificate',
                r'Bachelor(?:[A-Za-z\s]+)?', r'Master(?:[A-Za-z\s]+)?'
            ]) + r')\b', re.IGNORECASE
        )

        education_entries = []
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Patterns
            year_pattern = re.compile(r'(\d{4})\s*[-to–]+\s*(\d{4}|present|[A-Za-z]+)', re.IGNORECASE)
            score_pattern = re.compile(r'(CGPA|GPA|Score|Marks|Percentage|Grade)[^\n\r:]*[:\-\s]*([\d\.]+%?|[A-Za-z]+)', re.IGNORECASE)

            # Try to extract degree from the line
            duration = ""
            score = ""
            degree = ""
            institute = ""
            
            duration_match = year_pattern.search(line)
            if duration_match:
                duration = duration_match.group(0).strip()
            
            score_match = score_pattern.search(line)
            if score_match:
                score = f"{score_match.group(1)}: {score_match.group(2)}"
            
            # Extract degree using improved pattern
            degree_match = degree_pattern.search(line)
            if degree_match:
                degree = degree_match.group(0).strip()
                # Normalize the degree using mapping
                degree_lower = degree.lower()
                for pattern, normalized in degree_mapping.items():
                    if pattern in degree_lower:
                        degree = normalized
                        break

            # Heuristic: if line has at least 2 capitalized words and no numbers, treat as institute
            words = line.split()
            capital_words = [w for w in words if w and w[0].isupper()]
            has_number = any(char.isdigit() for char in line)
            if len(capital_words) >= 2 and not has_number:
                institute = line
                # If next line exists and has degree/score/duration, pair them
                if i+1 < len(lines):
                    next_line = lines[i+1]
                    duration_match2 = year_pattern.search(next_line)
                    score_match2 = score_pattern.search(next_line)
                    degree_match2 = degree_pattern.search(next_line)
                    
                    degree2 = degree_match2.group(0).strip() if degree_match2 else ""
                    duration2 = duration_match2.group(0).strip() if duration_match2 else ""
                    score2 = f"{score_match2.group(1)}: {score_match2.group(2)}" if score_match2 else ""
                    
                    # Normalize degree2
                    if degree2:
                        degree2_lower = degree2.lower()
                        for pattern, normalized in degree_mapping.items():
                            if pattern in degree2_lower:
                                degree2 = normalized
                                break
                    
                    education_entries.append({
                        "institute": institute,
                        "degree": degree2,
                        "duration": duration2,
                        "score": score2
                    })
                    i += 2
                    continue
                else:
                    education_entries.append({
                        "institute": institute,
                        "degree": "",
                        "duration": "",
                        "score": ""
                    })
                    i += 1
                    continue
            
            # If all info is in one line
            if degree or duration or score:
                # Remove degree, duration, score from line to get institute
                temp_line = line
                if degree:
                    temp_line = temp_line.replace(degree, '')
                if duration:
                    temp_line = temp_line.replace(duration, '')
                if score_match:
                    temp_line = temp_line.replace(score_match.group(0), '')
                institute = temp_line.strip(',;:- \/')
                education_entries.append({
                    "institute": institute,
                    "degree": degree,
                    "duration": duration,
                    "score": score
                })
                i += 1
                continue
            
            # Otherwise, treat as possible institute only
            education_entries.append({
                "institute": line,
                "degree": "",
                "duration": "",
                "score": ""
            })
            i += 1
        
        return education_entries

    def extract_skills(self, text: str) -> List[str]:
        section_titles = ["skills", "technical skills", "core competencies", "technologies", "tools"]
        lower_text = text.lower()
        start_index = -1
        for title in section_titles:
            idx = lower_text.find(title)
            if idx != -1:
                start_index = idx
                break
        if start_index == -1:
            return []
        sliced_text = text[start_index:]
        end_markers = ["education", "experience", "projects", "certifications", "work history", "summary"]
        end_index = len(sliced_text)
        for marker in end_markers:
            marker_idx = sliced_text.lower().find(marker)
            if marker_idx != -1 and marker_idx > 0:
                end_index = marker_idx
                break
        skills_block = sliced_text[:end_index]
        lines = skills_block.split('\n')
        inside_titles = {"languages", "database", "misc", "tools", "frameworks", "platforms", "libraries", "software", "systems"}
        cleaned_lines = []
        for line in lines:
            line_clean = line.strip().lower()
            if not line_clean or line_clean in section_titles or line_clean in inside_titles:
                continue
            cleaned_lines.append(line.strip())
        cleaned_block = '\n'.join(cleaned_lines)
        cleaned_block = re.sub(r'[•▪️●■]', '\n', cleaned_block)
        cleaned_block = re.sub(r'[,:;|]', '\n', cleaned_block)
        cleaned_block = re.sub(r'[\r\t]', '', cleaned_block)
        skill_candidates = [line.strip() for line in cleaned_block.split('\n')]
        # Filter out dates, numbers, and common non-skill/personal info words
        date_pattern = re.compile(r'\b(19|20)\d{2}\b|\b\d{1,2}[/-][A-Za-z]{3,9}[/-](19|20)\d{2}\b|\b\d{1,2}[/-]\d{1,2}[/-](19|20)\d{2}\b|\b\d{4}-\d{4}\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b', re.IGNORECASE)
        blacklist = {
            'language', 'languages', 'proficiency', 'proficient', 'knowledge', 'familiar', 'good', 'excellent', 'basic', 'intermediate', 'advanced', 'date', 'dates', 'year', 'years', 'duration', 'period', 'since', 'till', 'to', 'from', 'and', 'with', 'the', 'a', 'an', 'in', 'on', 'of', 'for', 'as', 'by', 'at', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            # Personal info
            'date of birth', 'dob', 'gender', 'male', 'female', 'other', 'nationality', 'religion', 'place', 'personal details', 'signature', 'details', 'address', 'contact', 'marital status', 'single', 'married', 'divorced', 'widowed', 'have a strong desire to work with children', 'kaniyapuram', 'indian', 'muslim', 'skills', 'personal', 'details', 'place', 'signature', 'online tests', 'internet surfing', 'powerpoint presentations', 'excel etc.', 'word'
        }
        final_skills = []
        for line in skill_candidates:
            l = line.strip()
            if not l:
                continue
            if date_pattern.search(l):
                continue
            if l.lower() in blacklist:
                continue
            # Only allow plausible skill terms: alphabetic, or common tech terms (allow C++, C#, .NET, Node.js, etc)
            if re.match(r'^[A-Za-z0-9 .#+\-]{2,50}$', l):
                # Exclude if mostly numbers
                if sum(c.isdigit() for c in l) > len(l) // 2:
                    continue
                final_skills.append(l)
        return sorted(set(final_skills))

    def extract_experience_titles(self, text: str) -> List[str]:
        """
        Extracts the Experience section and returns a list of lines that are likely project or company titles (not descriptions or bullets).
        """
        section_titles = [
            "experience", "work experience", "employment", "professional experience", "work history"
        ]
        end_markers = [
            "education", "skills", "projects", "certifications", "summary", "academic"
        ]
        # Find section start
        lower_text = text.lower()
        start_index = -1
        for title in section_titles:
            idx = lower_text.find(title)
            if idx != -1:
                start_index = idx
                break
        if start_index == -1:
            return []
        sliced_text = text[start_index:]
        # Find section end
        end_index = len(sliced_text)
        for marker in end_markers:
            marker_idx = sliced_text.lower().find(marker)
            if marker_idx != -1 and marker_idx > 0:
                end_index = marker_idx
                break
        exp_block = sliced_text[:end_index]
        lines = [line.strip() for line in exp_block.split('\n') if line.strip()]

        filtered = []
        year_pattern = re.compile(r'(\d{4})\s*[-to–]+\s*(\d{4}|present|[A-Za-z]+)', re.IGNORECASE)
        skill_keywords = ["technical skills", "languages", "database", "misc", "tools", "frameworks", "platforms", "libraries", "software", "systems"]
        title_keywords = [
            "project", "company", "solution", "care", "tracker", "prediction", "system", "hackathon", "title", "engineer", "developer", "manager", "intern", "consultant", "analyst", "lead", "founder", "co-founder", "director", "technologies", "labs", "studio", "inc", "llc", "pvt", "limited", "university", "college", "school", "institute"
        ]
        i = 0
        while i < len(lines):
            line = lines[i]
            lline = line.lower()
            words = line.split()
            # Skip section titles and skill sections
            if lline in section_titles or any(k in lline for k in skill_keywords):
                i += 1
                continue
            # Skip bullets
            if line.startswith(('•', '-', '*')):
                # Also skip the next line if it is short (likely a continuation)
                if i+1 < len(lines) and len(lines[i+1].split()) <= 8:
                    i += 2
                else:
                    i += 1
                continue
            # Stricter title heuristics
            if len(words) > 12:
                i += 1
                continue
            if line.endswith('.'):
                i += 1
                continue
            if line and line[0].islower():
                i += 1
                continue
            is_title = (
                year_pattern.search(line)
                or any(x in lline for x in title_keywords)
                or (sum(1 for w in words if w and w[0].isupper()) >= max(2, len(words) // 2) and not line.endswith('.'))
            )
            if is_title:
                filtered.append(line)
            i += 1
        return filtered

    def parse_resume(self, pdf_path: str) -> Dict[str, Any]:
        logger.info(f"Parsing resume: {pdf_path}")
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            logger.error(f"Could not extract text from {pdf_path}")
            return {}

        return {
            "full_name": self.extract_name(text),
            "email": self.extract_email(text),
            "phone": self.extract_phone(text),
            "education": self.extract_education(text),
            "skills": self.extract_skills(text),
            "experience_titles": self.extract_experience_titles(text)
        }
