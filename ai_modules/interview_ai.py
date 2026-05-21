import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Structured question bank
QUESTION_BANK = {
    "Technical": [
        {
            "id": 1,
            "question": "Explain the difference between SQL and NoSQL databases. When would you use which?",
            "expected_keywords": "sql relational tables schema structured nosql non-relational document key-value scale dynamic queries consistency scaling mongodb mysql postgresql join flexibility",
            "model_answer": "SQL databases are relational, table-based, with strict schemas, ideal for structured transactions. NoSQL databases are non-relational (document, key-value), schema-less, and scale horizontally, ideal for unstructured, high-volume data."
        },
        {
            "id": 2,
            "question": "What is the difference between synchronous and asynchronous programming? Mention a real-world use-case.",
            "expected_keywords": "synchronous blocking line execution thread asynchronous non-blocking callbacks promises async await parallel event loop api call fetching loading concurrency",
            "model_answer": "Synchronous programming executes line by line, blocking subsequent execution until the current task finishes. Asynchronous execution is non-blocking, letting other operations run while waiting, e.g., fetching web API data."
        },
        {
            "id": 3,
            "question": "What is REST API? What are the standard HTTP methods and their typical purposes?",
            "expected_keywords": "rest api representational state transfer stateless http client server methods get post put delete request response payload status code routing headers",
            "model_answer": "REST is an architectural style for network interfaces, using standard HTTP verbs: GET (fetch data), POST (create resource), PUT (update resource), and DELETE (remove resource) over standard paths."
        },
        {
            "id": 4,
            "question": "Explain what git is, and how 'git merge' differs from 'git rebase'.",
            "expected_keywords": "git version control repository branching merge history rebase commit graph linear conflicts master main feature branch squash head",
            "model_answer": "Git is a distributed version control system. Merge combines branches creating a merge commit, preserving historical timeline. Rebase rewrites history by moving commits onto another base, making a clean linear log."
        },
        {
            "id": 5,
            "question": "How do index structures improve database query performance? Are there any downsides to indexing?",
            "expected_keywords": "database query indexing lookup faster b-tree pointer search execution scans writes insert update storage overhead performance tables memory",
            "model_answer": "Indexes speed up data retrieval by avoiding full table scans. Downsides include slower write operations (INSERT/UPDATE/DELETE) because indexes must update, and increased storage space requirements."
        }
    ],
    "HR": [
        {
            "id": 6,
            "question": "Tell me about a challenging technical project you worked on and how you resolved the obstacles.",
            "expected_keywords": "challenge obstacle plan resolved debugging learning teamwork architecture planning testing debug analysis solution deadline logic design refactored",
            "model_answer": "Focus on the STAR method: explain the Situation, the Task, the Action taken (debugging, researching, refactoring), and the Result (successful delivery, performance gain, key lessons learned)."
        },
        {
            "id": 7,
            "question": "Why do you want to join our company, and what unique value do you bring to the team?",
            "expected_keywords": "growth learning goals mission culture value skills passion team player motivated coding projects contribution collaboration fast adaptability innovation",
            "model_answer": "Express alignment with the company's mission/projects, explain how your technical skill set matches their stack, and emphasize your adaptability, soft skills, and passion to solve problems."
        },
        {
            "id": 8,
            "question": "Describe a situation where you had a disagreement with a team member. How did you manage it?",
            "expected_keywords": "disagreement conflict resolution listening compromise empathy constructive professional logic feedback communication discussion collaborative goals team",
            "model_answer": "Emphasize active listening, objective discussion, evaluating pros and cons of both opinions, finding a constructive compromise, and prioritizing project success over personal ego."
        },
        {
            "id": 9,
            "question": "Where do you see yourself in five years? What are your professional growth plans?",
            "expected_keywords": "future career growth leadership learning expertise skills technical lead mentor architect projects contributions specializing milestones",
            "model_answer": "Describe a trajectory of deepening your technical expertise (e.g. senior engineer or architect), taking on leadership/mentorship roles, and contributing to high-impact products."
        }
    ],
    "General": [
        {
            "id": 10,
            "question": "What is the software development life cycle (SDLC)? Mention the primary phases.",
            "expected_keywords": "sdlc planning analysis design implementation coding testing deployment maintenance waterfall agile phases life cycle requirements development",
            "model_answer": "SDLC represents the stages involved in software development: Requirements gathering, Design, Coding (Implementation), Testing, Deployment, and post-launch Maintenance."
        },
        {
            "id": 11,
            "question": "Explain what CI/CD is and why it is critical for modern software deployment.",
            "expected_keywords": "ci cd continuous integration delivery deployment automation pipeline tests builds deployment quality speed git merge staging docker push release rollback",
            "model_answer": "CI/CD automates integrating code modifications, executing tests, compiling builds, and deploying code to production servers. This minimizes manual errors, boosts release velocity, and ensures stable updates."
        }
    ]
}

def get_interview_session_questions(interview_type, num_questions=3):
    """
    Get a set of questions for a mock interview based on the selected type.
    """
    questions = []
    
    if interview_type == "Technical":
        # Mix of technical questions
        pool = QUESTION_BANK["Technical"]
    elif interview_type == "HR":
        # Mix of HR questions
        pool = QUESTION_BANK["HR"]
    else:
        # Combined / General
        pool = QUESTION_BANK["Technical"] + QUESTION_BANK["HR"] + QUESTION_BANK["General"]
        
    random.shuffle(pool)
    return pool[:num_questions]

def evaluate_answer(user_answer, question_obj):
    """
    Evaluate user's answer against expected keywords and model answer.
    Returns scores and feedback details.
    """
    if not user_answer or len(user_answer.strip()) < 5:
        return {
            "score": 0,
            "communication": 0,
            "technical": 0,
            "confidence": 0,
            "feedback": "Answer was not provided or too short to analyze.",
            "model_answer": question_obj["model_answer"]
        }
        
    user_answer_clean = user_answer.lower()
    expected_kws = question_obj["expected_keywords"].split()
    
    # 1. Technical Knowledge Score (based on expected keywords matching)
    matched_kws = [kw for kw in expected_kws if kw in user_answer_clean]
    keyword_match_ratio = len(matched_kws) / len(expected_kws) if expected_kws else 0
    
    # Vectorizer comparison for semantic match
    try:
        vectorizer = TfidfVectorizer()
        tfidf = vectorizer.fit_transform([question_obj["model_answer"].lower(), user_answer_clean])
        semantic_sim = cosine_similarity(tfidf[0], tfidf[1])[0][0]
    except Exception:
        semantic_sim = 0
        
    # Combine TF-IDF similarity and keyword match ratio for Technical Score
    technical_score = int((semantic_sim * 50) + (keyword_match_ratio * 50))
    technical_score = max(min(technical_score, 100), 10)  # Bound between 10 and 100
    
    # 2. Communication Score
    # Evaluated by answer structure: word count, sentence structure
    words = user_answer_clean.split()
    word_count = len(words)
    communication_score = 0
    if 10 <= word_count < 30:
        communication_score = 65
    elif 30 <= word_count <= 80:
        communication_score = 88
    elif word_count > 80:
        communication_score = 95
    else:
        communication_score = 30
        
    # Subtract communication score slightly if too repetitive
    uniq_words_ratio = len(set(words)) / len(words) if words else 1.0
    if uniq_words_ratio < 0.5:
        communication_score = max(communication_score - 15, 20)

    # 3. Confidence Score (Heuristic Sentiment Analysis)
    # Check for hesitant terms versus action/confident terms
    hesitations = ["um", "uh", "dunno", "don't know", "i guess", "maybe", "probably", "i think", "sorry", "not sure"]
    confidence_fillers = ["experience", "designed", "resolved", "developed", "understanding", "proven", "effectively"]
    
    hesitant_count = sum(1 for h in hesitations if h in user_answer_clean)
    confident_count = sum(1 for c in confidence_fillers if c in user_answer_clean)
    
    base_confidence = 80
    base_confidence -= hesitant_count * 10
    base_confidence += confident_count * 5
    confidence_score = max(min(base_confidence, 98), 20)

    # Overall answer score
    overall_score = int((technical_score * 0.5) + (communication_score * 0.3) + (confidence_score * 0.2))
    
    # Construct actionable feedback
    feedback_points = []
    if technical_score < 50:
        feedback_points.append("Ensure you touch upon core technical terms. Mention terms like: " + ", ".join(expected_kws[:3]))
    else:
        feedback_points.append("Strong technical conceptualization demonstrated.")
        
    if hesitant_count > 1:
        feedback_points.append("Try to minimize filler phrases like 'not sure' or 'i think' to project more authority.")
        
    if word_count < 20:
        feedback_points.append("Your response is brief. Elaborate by explaining design trade-offs or giving a concrete example.")
    elif 30 <= word_count <= 80:
        feedback_points.append("Great length and structure. Very concise.")
        
    feedback = " ".join(feedback_points)

    return {
        "score": overall_score,
        "communication": communication_score,
        "technical": technical_score,
        "confidence": confidence_score,
        "feedback": feedback,
        "model_answer": question_obj["model_answer"]
    }
