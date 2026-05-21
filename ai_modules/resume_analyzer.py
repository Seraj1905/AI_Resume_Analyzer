import re
import os
import pdfplumber
from docx import Document

# A comprehensive dictionary of standard industry skills across domains
SKILLS_DICTIONARY = {
    # Programming Languages
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "java": "Java",
    "c++": "C++", "c#": "C#", "ruby": "Ruby", "php": "PHP", "go": "Go", "golang": "Go",
    "rust": "Rust", "swift": "Swift", "kotlin": "Kotlin", "r": "R", "scala": "Scala",
    "html": "HTML", "css": "CSS", "sass": "Sass", "sql": "SQL", "shell": "Shell Scripting",
    "bash": "Bash", "powershell": "PowerShell",
    
    # Frameworks & Libraries
    "react": "React.js", "vue": "Vue.js", "angular": "Angular", "django": "Django",
    "flask": "Flask", "fastapi": "FastAPI", "spring boot": "Spring Boot", "express": "Express.js",
    "laravel": "Laravel", "asp.net": "ASP.NET", "jquery": "jQuery", "bootstrap": "Bootstrap",
    "tailwind": "TailwindCSS", "next.js": "Next.js", "node.js": "Node.js", "nodejs": "Node.js",
    
    # Cloud & DevOps
    "aws": "Amazon Web Services (AWS)", "azure": "Microsoft Azure", "gcp": "Google Cloud Platform (GCP)",
    "docker": "Docker", "kubernetes": "Kubernetes", "jenkins": "Jenkins", "git": "Git",
    "github": "GitHub", "gitlab": "GitLab", "ci/cd": "CI/CD Pipelines", "ansible": "Ansible",
    "terraform": "Terraform", "linux": "Linux", "nginx": "Nginx", "apache": "Apache",
    
    # Databases & Caching
    "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB", "redis": "Redis",
    "sqlite": "SQLite", "oracle": "Oracle DB", "mariadb": "MariaDB", "cassandra": "Cassandra",
    "dynamodb": "DynamoDB", "elasticsearch": "Elasticsearch",
    
    # Data Science & Machine Learning
    "numpy": "NumPy", "pandas": "Pandas", "scikit-learn": "Scikit-Learn", "sklearn": "Scikit-Learn",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch", "keras": "Keras", "nltk": "NLTK",
    "spacy": "spaCy", "opencv": "OpenCV", "tableau": "Tableau", "power bi": "Power BI",
    "excel": "Microsoft Excel", "data analysis": "Data Analysis", "machine learning": "Machine Learning",
    "deep learning": "Deep Learning", "nlp": "Natural Language Processing",
    
    # Soft Skills & Methodology
    "agile": "Agile Methodology", "scrum": "Scrum", "project management": "Project Management",
    "communication": "Communication Skills", "leadership": "Leadership", "teamwork": "Teamwork",
    "problem solving": "Problem Solving", "time management": "Time Management",
    "analytical": "Analytical Thinking", "critical thinking": "Critical Thinking"
}

def extract_text_from_pdf(file_path):
    """Extract text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
        # Secondary fallback using simple file reading (if text-based PDF or failed)
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e2:
            print(f"Alternative PDF reader failed: {e2}")
    return text.strip()

def extract_text_from_docx(file_path):
    """Extract text from a DOCX file using python-docx."""
    text = ""
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
    except Exception as e:
        print(f"Error reading DOCX: {e}")
    return text.strip()

def extract_text(file_path):
    """Helper to route extraction based on file extension."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext == '.docx':
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

def clean_text(text):
    """Remove special characters and extra whitespaces for scanning."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s\+\#\-\.]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_skills(text):
    """Scan cleaned resume text for matches in the skills dictionary."""
    cleaned = clean_text(text)
    extracted = set()
    
    # Word-level checks and phrase-level checks
    for skill_key, skill_name in SKILLS_DICTIONARY.items():
        # Handle special keywords like C++, C#, .NET
        escaped_key = re.escape(skill_key)
        # Word boundary boundaries: boundary can be space, punctuation, or start/end
        pattern = r'(?:^|[\s,.\-\/])' + escaped_key + r'(?:$|[\s,.\-\/])'
        if re.search(pattern, cleaned):
            extracted.add(skill_name)
            
    return sorted(list(extracted))

def calculate_ats_score(text, skills):
    """
    Calculate an ATS score out of 100 based on multiple factors:
    1. Skill density (up to 35 pts)
    2. Document Structure (presence of key headers: Work Experience, Education, Projects) (up to 30 pts)
    3. Formatting constraints (word count, structure) (up to 15 pts)
    4. Contact info present (email/phone/github/linkedin link check) (up to 20 pts)
    """
    score = 0
    details = {
        "skills_score": 0,
        "structure_score": 0,
        "formatting_score": 0,
        "contact_score": 0,
        "missing_sections": [],
        "suggestions": [],
        "missing_skills": []
    }
    
    # 1. Skill Density (35 points max)
    # Give 3.5 points per skill up to 10 skills
    num_skills = len(skills)
    skills_score = min(num_skills * 3.5, 35.0)
    details["skills_score"] = int(skills_score)
    score += skills_score
    
    if num_skills < 5:
        details["suggestions"].append("Add more specific industry skills related to your target role to increase keyword matching.")
    elif num_skills > 15:
        details["suggestions"].append("Excellent skill diversity. Keep them grouped logically in a dedicated skills section.")

    # 2. Section Checks (30 points max)
    sections = {
        "experience": ["experience", "work history", "employment", "career history", "professional experience"],
        "education": ["education", "academic", "university", "college", "qualification"],
        "projects": ["projects", "personal projects", "academic projects", "key projects"]
    }
    
    cleaned_lower = text.lower()
    structure_score = 0
    for section_name, keywords in sections.items():
        found = False
        for kw in keywords:
            # Look for headers (e.g. line starting with keyword or bolded, we search for keyword in text)
            if re.search(r'\b' + re.escape(kw) + r'\b', cleaned_lower):
                found = True
                break
        if found:
            structure_score += 10
        else:
            details["missing_sections"].append(section_name.capitalize())
            details["suggestions"].append(f"Missing section or heading: '{section_name.capitalize()}'. Ensure this section is explicitly labeled.")
            
    details["structure_score"] = structure_score
    score += structure_score

    # 3. Formatting & Length (15 points max)
    words = cleaned_lower.split()
    word_count = len(words)
    formatting_score = 0
    if 250 <= word_count <= 800:
        formatting_score += 15
    elif 150 <= word_count < 250:
        formatting_score += 10
        details["suggestions"].append("Your resume content is slightly short. Expand on your project details and responsibilities.")
    elif 800 < word_count <= 1500:
        formatting_score += 10
        details["suggestions"].append("Your resume is quite long. Try to condense it to 1-2 pages of high-impact descriptions.")
    else:
        formatting_score += 5
        details["suggestions"].append("Extremely short or long word count. Keep your resume length between 300 to 800 words for optimal readability.")
        
    details["formatting_score"] = formatting_score
    score += formatting_score

    # 4. Contact Information (20 points max)
    contact_score = 0
    
    # Email Check
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    if re.search(email_pattern, text):
        contact_score += 5
    else:
        details["suggestions"].append("No valid email address detected. Ensure your contact info is easy to find.")
        
    # Phone Check
    phone_pattern = r'\+?\d{1,4}?[-.\s]?\(?\d{1,3}?\)?[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}'
    if re.search(phone_pattern, text):
        contact_score += 5
    else:
        details["suggestions"].append("No valid phone number detected.")
        
    # LinkedIn / GitHub links
    if "linkedin.com" in cleaned_lower:
        contact_score += 5
    else:
        details["suggestions"].append("Consider adding your LinkedIn profile link to improve professional visibility.")
        
    if "github.com" in cleaned_lower or "gitlab.com" in cleaned_lower:
        contact_score += 5
    else:
        details["suggestions"].append("Adding a link to online repositories (GitHub, GitLab) showcases your coding projects.")
        
    details["contact_score"] = contact_score
    score += contact_score

    # Find Missing Essential Core Skills based on domain guesses
    # Let's say if we detect "javascript" or "react" but not "git" or "docker", recommend them.
    text_lower = text.lower()
    has_web = any(w in text_lower for w in ["javascript", "react", "html", "css", "vue", "angular"])
    has_backend = any(b in text_lower for b in ["python", "django", "flask", "java", "spring", "node", "express"])
    
    missing_skills = []
    if has_web or has_backend:
        if "git" not in text_lower:
            missing_skills.append("Git")
        if "sql" not in text_lower and "mysql" not in text_lower and "postgresql" not in text_lower:
            missing_skills.append("SQL (MySQL / PostgreSQL)")
        if "docker" not in text_lower:
            missing_skills.append("Docker / Containers")
            
    details["missing_skills"] = missing_skills

    return round(score), details
