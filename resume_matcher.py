import os
import json
import re
from typing import Dict, List, Any, Tuple
from pathlib import Path
import spacy
from difflib import SequenceMatcher
from job_parser import extract_job_post, normalize_job_education
from resume_parser import ResumeParser

class ResumeMatcher:
    def __init__(self):
        """Initialize the ResumeMatcher with necessary components."""
        self.resume_parser = ResumeParser()
        self.nlp = spacy.load("en_core_web_sm")
        
        # Create necessary directories if they don't exist
        self.dirs = {
            'resumes': 'resumes',
            'parsed_resumes': 'parsed_resumes',
            'matching_results': 'matching_results',
            'job_posts': 'job_post',
            'parsed_job_posts': 'parsed_job_post'
        }
        for dir_path in self.dirs.values():
            Path(dir_path).mkdir(exist_ok=True)

    def preprocess_text(self, text: str) -> str:
        """Clean and normalize text for comparison."""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters and extra whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        text = ' '.join(text.split())
        return text

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text strings."""
        text1 = self.preprocess_text(text1)
        text2 = self.preprocess_text(text2)
        return SequenceMatcher(None, text1, text2).ratio()

    def match_skills(self, resume_skills: List[str], job_skills: List[str]) -> Tuple[float, List[str]]:
        """Match skills between resume and job description."""
        resume_skills = [self.preprocess_text(skill) for skill in resume_skills]
        job_skills = [self.preprocess_text(skill) for skill in job_skills]
        
        matching_skills = []
        
        for job_skill in job_skills:
            for resume_skill in resume_skills:
                if self.calculate_similarity(job_skill, resume_skill) > 0.8:  # 80% similarity threshold
                    matching_skills.append(job_skill)
                    break
        
        match_percentage = (len(matching_skills) / len(job_skills)) * 100 if job_skills else 0
        return match_percentage, matching_skills

    def is_higher_education(self, degree: str) -> bool:
        """Check if the degree is a bachelor's or master's degree."""
        degree = degree.lower()
        # Expanded list of degree patterns
        degree_patterns = [
            'bachelor', 'master', 'b.tech', 'm.tech', 'b.e.', 'm.e.', 'b.sc', 'm.sc',
            'b.eng', 'm.eng', 'b.com', 'm.com', 'bca', 'mca', 'bba', 'mba',
            'b.arch', 'm.arch', 'b.pharm', 'm.pharm', 'b.des', 'm.des',
            'b.fine', 'm.fine', 'b.arts', 'm.arts', 'b.science', 'm.science'
        ]
        return any(pattern in degree for pattern in degree_patterns)

    def match_education(self, resume_education: List[Dict], job_data: Dict) -> Tuple[float, List[str]]:
        """Match education requirements."""
        job_education = job_data.get('education', '')
        job_degrees = job_data.get('education_degrees', [])
        
        if not job_education and not job_degrees:
            return 100.0, ['Not Defined']  # No education requirement specified
            
        matching_degrees = []
        
        # Debug output
        print(f"\nJob Education Requirement: '{job_education}'")
        print(f"Job Normalized Degrees: {job_degrees}")
        print("Resume Education Entries:")
        for edu in resume_education:
            print(f"- Degree: '{edu.get('degree', '')}'")
            print(f"  Institute: '{edu.get('institute', '')}'")
        
        # If no normalized degrees, try to create them from the original education text
        if not job_degrees and job_education:
            job_degrees = normalize_job_education(job_education)
            print(f"Generated job degrees: {job_degrees}")
        
        for edu in resume_education:
            degree = edu.get('degree', '')
            # Only consider bachelor's and master's degrees
            if self.is_higher_education(degree):
                degree_text = self.preprocess_text(degree)
                
                # Check against each job degree requirement using multiple matching strategies
                for job_degree in job_degrees:
                    job_degree_text = self.preprocess_text(job_degree)
                    
                    # Strategy 1: Exact match after preprocessing
                    if degree_text == job_degree_text:
                        matching_degrees.append(degree)
                        print(f"Found exact match: '{degree}' matches '{job_degree}'")
                        break
                    
                    # Strategy 2: Substring matching (degree contains job requirement or vice versa)
                    elif (degree_text in job_degree_text or job_degree_text in degree_text) and len(degree_text) > 2 and len(job_degree_text) > 2:
                        matching_degrees.append(degree)
                        print(f"Found substring match: '{degree}' contains '{job_degree}' or vice versa")
                        break
                    
                    # Strategy 3: Similarity matching with lower threshold
                    else:
                        match_score = self.calculate_similarity(degree_text, job_degree_text)
                        if match_score > 0.5:  # 50% similarity threshold
                            matching_degrees.append(degree)
                            print(f"Found similarity match: '{degree}' matches '{job_degree}' (Score: {match_score:.2f})")
                            break
        
        # Calculate match percentage based on whether any matching degrees were found
        match_percentage = 100.0 if matching_degrees else 0.0
        return match_percentage, matching_degrees if matching_degrees else ['Not Defined']

    def match_experience(self, resume_experience: List[str], job_experience: str) -> float:
        """Match experience requirements."""
        if not job_experience:
            return 100.0  # No experience requirement specified
            
        job_exp = self.preprocess_text(job_experience)
        highest_match = 0.0
        
        for exp in resume_experience:
            match_score = self.calculate_similarity(exp, job_exp)
            highest_match = max(highest_match, match_score)
        
        return highest_match * 100

    def calculate_match_score(self, resume_data: Dict, job_data: Dict) -> Dict:
        """Calculate overall match score and matching details."""
        # Match skills (60% weight)
        skills_match, matching_skills = self.match_skills(
            resume_data.get('skills', []),
            job_data.get('skills', [])
        )
        
        # Match education (10% weight)
        education_match, matching_degrees = self.match_education(
            resume_data.get('education', []),
            job_data
        )
        
        # Match experience (30% weight)
        experience_match = self.match_experience(
            resume_data.get('experience_titles', []),
            job_data.get('experience', '')
        )
        
        # Calculate weighted total
        total_score = (
            (skills_match * 0.6) +
            (education_match * 0.1) +
            (experience_match * 0.3)
        )
        
        return {
            'match_score': round(total_score, 2),
            'matching_skills': matching_skills if matching_skills else ['Not Defined'],
            'matching_education': matching_degrees
        }

    def process_resumes(self):
        """Process all resumes and match them against all job posts."""
        # Get all job posts
        job_posts = {}
        for job_file in os.listdir(self.dirs['job_posts']):
            if not job_file.lower().endswith('.pdf'):
                continue
            job_path = os.path.join(self.dirs['job_posts'], job_file)
            job_data = extract_job_post(job_path)
            job_posts[job_file] = job_data

        # Process each resume
        for resume_file in os.listdir(self.dirs['resumes']):
            if not resume_file.lower().endswith('.pdf'):
                continue
                
            resume_path = os.path.join(self.dirs['resumes'], resume_file)
            
            # Parse resume
            resume_data = self.resume_parser.parse_resume(resume_path)
            
            # Save parsed resume data (overwrite if exists)
            parsed_resume_path = os.path.join(
                self.dirs['parsed_resumes'],
                f"{os.path.splitext(resume_file)[0]}_parsed.json"
            )
            with open(parsed_resume_path, 'w', encoding='utf-8') as f:
                json.dump(resume_data, f, indent=4, ensure_ascii=False)
            
            # Match against all job posts
            job_matches = []
            for job_file, job_data in job_posts.items():
                match_result = self.calculate_match_score(resume_data, job_data)
                match_result.update({
                    'resume_name': resume_file,
                    'job_post': job_file,
                    'job_title': job_data.get('job_title', 'Not Defined'),
                    'company_name': job_data.get('company_name', 'Not Defined')
                })
                job_matches.append(match_result)
            
            # Sort matches by score
            job_matches.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Save all matches (overwrite if exists)
            result_path = os.path.join(
                self.dirs['matching_results'],
                f"{os.path.splitext(resume_file)[0]}_matches.json"
            )
            with open(result_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'resume_name': resume_file,
                    'candidate_name': resume_data.get('full_name', 'Not Defined'),
                    'best_match': job_matches[0] if job_matches else None,  # Only the highest match
                    'all_matches': job_matches
                }, f, indent=4, ensure_ascii=False)
            
            # Print summary for the resume
            print(f"\nMatching Results for {resume_data.get('full_name', resume_file)}:")
            
            # Print all matches first
            print("\nAll Job Matches:")
            for match in job_matches:
                job_title = match['job_title'] if match['job_title'] != 'Not Defined' else 'Position Not Defined'
                company = match['company_name'] if match['company_name'] != 'Not Defined' else 'Company Not Defined'
                print(f"- {job_title} at {company} (Match: {match['match_score']}%)")
            
            # Print only the best match (highest score)
            if job_matches:
                best_match = job_matches[0]
                print(f"\nBest Match (Highest Score):")
                if best_match['job_title'] != 'Not Defined':
                    print(f"Position: {best_match['job_title']}")
                if best_match['company_name'] != 'Not Defined':
                    print(f"Company: {best_match['company_name']}")
                print(f"Match Score: {best_match['match_score']}%")
                
                # Print matching education if available
                if best_match['matching_education'] != ['Not Defined']:
                    print("\nMatching Education:")
                    for degree in best_match['matching_education']:
                        print(f"- {degree}")
                
                print("\nMatching Skills:")
                if best_match['matching_skills'] == ['Not Defined']:
                    print("- Not Defined")
                else:
                    for skill in best_match['matching_skills']:
                        print(f"- {skill}")

def main():
    matcher = ResumeMatcher()
    matcher.process_resumes()

if __name__ == "__main__":
    main() 