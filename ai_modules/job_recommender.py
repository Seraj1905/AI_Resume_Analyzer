from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# A list of predefined job roles with description, core skills, and details
JOB_DATABASE = [
    {
        "title": "Frontend Engineer",
        "keywords": "javascript typescript html css react vue angular next.js bootstrap tailwind jquery frontend web developer user interface ui css3 design responsive mobile",
        "description": "Develop and design interactive user interfaces for modern web applications using framework libraries like React, Vue, or Angular. Collaborate with UI/UX designers to create responsive, accessibility-compliant web pages.",
        "skills_required": ["JavaScript", "TypeScript", "React.js", "HTML", "CSS", "TailwindCSS"]
    },
    {
        "title": "Backend Developer",
        "keywords": "python java c# go rust node.js django flask spring boot express databases mysql postgresql mongodb redis api rest restful backend systems server architecture sql microservices",
        "description": "Build, optimize, and maintain server-side applications, database structures, and RESTful APIs. Experience in server administration, caching mechanisms, system security, and scalability is highly desired.",
        "skills_required": ["Python", "Java", "Node.js", "Django", "SQL", "MySQL", "PostgreSQL", "MongoDB"]
    },
    {
        "title": "Full Stack Developer",
        "keywords": "javascript python react node.js html css databases mysql postgresql api web developer backend frontend stack git deployment AWS agile responsive typescript express",
        "description": "Handle both client-side and server-side components. Build scalable web platforms from scratch, integrate databases, orchestrate API communication, and deploy solutions to cloud environments.",
        "skills_required": ["JavaScript", "React.js", "Node.js", "Python", "SQL", "Git"]
    },
    {
        "title": "Data Scientist",
        "keywords": "python r data analysis statistics machine learning deep learning neural networks pandas numpy scikit-learn tensorflow pytorch sql tableau power bi predictive modeling charts math visualization data science",
        "description": "Analyze large datasets to extract meaningful insights, build machine learning models, and create data visualizations. Requires strong statistical foundations and advanced analytics modeling skills.",
        "skills_required": ["Python", "Pandas", "NumPy", "Scikit-Learn", "TensorFlow", "SQL", "Data Analysis"]
    },
    {
        "title": "DevOps & Cloud Engineer",
        "keywords": "aws azure gcp docker kubernetes jenkins git ci/cd terraform ansible linux shell scripting nginx infrastructure systems admin monitoring pipelines cloud computing automation automation setup",
        "description": "Establish and automate continuous integration and deployment pipeline setups. Manage containerized cloud deployments, system networks, infrastructure-as-code, and server operations.",
        "skills_required": ["Docker", "Kubernetes", "AWS", "Git", "CI/CD Pipelines", "Linux", "Shell Scripting"]
    },
    {
        "title": "Mobile App Developer",
        "keywords": "swift kotlin flutter react native mobile app iOS android java xcode cocoapods dart android studio app store deployment push notifications core mobile development",
        "description": "Create cross-platform or native applications for Android and iOS systems. Design performance-oriented mobile interfaces, handle local storage, sync API data, and publish to app marketplaces.",
        "skills_required": ["Swift", "Kotlin", "React.js", "Java", "Git"]
    },
    {
        "title": "Quality Assurance (QA) Engineer",
        "keywords": "testing automated testing manual testing selenium cypress pytest jest mocha quality assurance bugs issues tracking test suite validation unit testing integration test reports lifecycle",
        "description": "Author automated and manual test cases, track software issues, and evaluate overall software product stability, security, and performance criteria.",
        "skills_required": ["Git", "Python", "Selenium", "JavaScript", "Communication Skills"]
    }
]

def recommend_jobs(user_text, user_skills):
    """
    Recommend job roles matching user skills & text using TF-IDF and Cosine Similarity.
    """
    # Create text representing user: combination of raw resume text and comma-separated skills
    user_profile = user_text.lower() + " " + " ".join([s.lower() for s in user_skills])
    
    # Extract document keywords from JOB_DATABASE
    job_texts = [job["keywords"] + " " + job["title"].lower() for job in JOB_DATABASE]
    
    # Fit TF-IDF Vectorizer
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(job_texts + [user_profile])
    
    # Calculate Cosine Similarity of User Profile (last row) with Job Profiles (rows 0 to len-1)
    user_vector = tfidf_matrix[-1]
    job_vectors = tfidf_matrix[:-1]
    
    similarities = cosine_similarity(user_vector, job_vectors).flatten()
    
    # Prepare recommendations
    recommendations_list = []
    for idx, sim in enumerate(similarities):
        # Convert similarity to score out of 100 with dynamic scaling to look realistic
        score = int(np.round(sim * 100))
        
        # Ensure a minimal match score based on common overlap to keep details engaging
        job = JOB_DATABASE[idx]
        common_skills = [skill for skill in job["skills_required"] if skill in user_skills]
        
        # Scale score dynamically based on direct skill match
        if len(job["skills_required"]) > 0:
            direct_ratio = len(common_skills) / len(job["skills_required"])
            # Adjust score: average of TF-IDF similarity and direct skill overlap ratio
            score = int((score * 0.6) + (direct_ratio * 40))
            
        # Bound score between 15 and 98 to keep metrics clean and look realistic
        score = max(min(score, 98), 10)
        
        recommendations_list.append({
            "title": job["title"],
            "score": score,
            "description": job["description"],
            "required_skills": job["skills_required"],
            "matched_skills": common_skills,
            "missing_skills": [sk for sk in job["skills_required"] if sk not in common_skills]
        })
        
    # Sort recommendations by score descending
    recommendations_list = sorted(recommendations_list, key=lambda x: x["score"], reverse=True)
    
    # Return top 3 recommendations
    return recommendations_list[:3]
