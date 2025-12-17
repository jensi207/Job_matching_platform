import os
import json
from pathlib import Path
from job_parser import extract_job_post

def process_job_posts(input_dir='job_post', output_dir='parsed_job_post'):
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Process each file in the input directory
    for file_path in Path(input_dir).glob('*.pdf'):
        print(f"Processing {file_path.name}...")
        
        # Extract job information from PDF
        job_info = extract_job_post(str(file_path))
        
        # Save to JSON file
        output_file = Path(output_dir) / f"{file_path.stem}_parsed.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(job_info, f, indent=4, ensure_ascii=False)
        print(f"Saved parsed data to {output_file}")

if __name__ == "__main__":
    process_job_posts() 