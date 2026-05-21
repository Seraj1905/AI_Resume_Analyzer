# AI Resume Analyzer and Interview Preparation System

An industry-grade, production-ready web application designed to help candidates evaluate their resume ATS compliance and practice mock interviews using Natural Language Processing (NLP) models.

---

## 🌟 Key Features

1. **Secure Authentication System**
   - Hashed user password storage using `Werkzeug`'s PBKDF2 algorithm.
   - Robust session management via `Flask-Login` (secure login, logout, remember me settings).

2. **AI & NLP Resume Analyzer**
   - Text parsing from PDF and DOCX documents.
   - Domain skill extraction matching against developer profiles (Frontend, Backend, DevOps, Data Science).
   - ATS score rating based on structure, formatting check constraints, and contact elements.
   - Actionable feedback listing missing core competencies and document formatting revisions.

3. **TF-IDF Career Recommendation**
   - Projects user resumes against standard industry job profiles using Scikit-Learn TF-IDF vectorization.
   - Outputs top 3 matching roles with similarity scores.

4. **Interactive Mock Interview Emulator**
   - Simulator containing Technical, HR, and General session banks.
   - Real-time 90 seconds countdown timers per question.
   - Speech-to-text voice transcription using the browser HTML5 Web Speech API.
   - Semantic answer scoring comparing responses to model solutions, with confidence diagnostics detecting repetitive filler hesitations.
   - Compiled transcripts containing grade breakdown details.

5. **Analytical Dashboards**
   - High-fidelity glassmorphism dashboard layout.
   - Interactive line graphs plotting historical ATS progress.
   - Radar charts illustrating latest interview strengths (Technical Depth, Communication, Confidence).
   - Floating client-side Career Assistant Chatbot.

6. **Programmatic Document Exports**
   - Clean, professional PDF generation of Resume Audits and Mock transcripts using `ReportLab`.

---

## 🛠️ Technology Stack

* **Backend Framework:** Python (Flask)
* **Database Layer:** SQLAlchemy (Supports **MySQL** for production and **SQLite** for zero-dependency development)
* **Security & Auth:** Flask-Login, Werkzeug Security hashing
* **NLP & Processing:** spaCy, NLTK, Scikit-Learn TF-IDF vectorizer
* **Document Parsers:** pdfplumber, python-docx
* **Frontend Design:** Custom HTML5, Vanilla CSS3 (Glassmorphism design, keyframe animations), JavaScript ES6, Chart.js templates
* **PDF Compilation:** ReportLab

---

## 📂 Project Structure

```text
/modassir
│   app.py                  # Main app entry point
│   config.py               # Database and application config
│   requirements.txt        # Package dependencies
│   schema.sql              # Raw MySQL schema SQL script
│   db_init.py              # Script to auto-initialize DB tables
│   README.md               # User guide & developer instructions
│
├───ai_modules
│       __init__.py
│       resume_analyzer.py  # PDF/DOCX parsing, skill extraction, ATS scoring
│       job_recommender.py  # TF-IDF based skill-to-job matching
│       interview_ai.py     # Evaluates responses, suggests corrections
│
├───models
│       __init__.py
│       models.py           # Relational SQLAlchemy database models
│
├───routes
│       __init__.py
│       auth.py             # User signup, login, session handlers
│       dashboard.py        # Dashboard stats, charts API
│       resume.py           # Upload resume, view analysis, download PDF report
│       interview.py        # Question generator, answer evaluations, PDF reports
│       profile.py          # View profile, update security, delete logs
│
├───static
│   ├───css
│   │       main.css        # Core layout & Glassmorphism variables
│   │       dashboard.css   # Dashboard grid cards, timelines, badges
│   │       interview.css   # Terminal mock simulator layouts, progress indicators
│   ├───js
│   │       main.js         # Dialog toggles, notification dismissals, client chatbot
│   │       charts.js       # Chart.js initialization script
│   │       interview.js    # Countdown timers, voice mic handlers, AJAX fetch requests
│   └───images
│
└───templates
        base.html           # Core layout with sidebar navigation, header, theme toggle
        landing.html        # Interactive hero and landing page
        login.html          # Auth: Login
        register.html       # Auth: Register
        dashboard.html      # Metrics, graphs, recent activity feed
        upload.html         # Drag-and-drop upload screen with parsing scan animation
        analysis_result.html# ATS score display, skills badges, visual indicators
        interview.html      # Mock Interview selector screen
        interview_session.html # Terminal simulator workspace
        feedback.html       # Breakdown scores, confidence gauges, suggestions
        profile.html        # Settings, uploaded resumes, history list
```

---

## 🔧 Installation & Launch Guide

Follow these steps to run the application on your local machine:

### 1. Clone or Extract the Workspace
Navigate into the project directory in your terminal:
```powershell
cd d:\modassir
```

### 2. Create and Activate Virtual Environment
```powershell
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux / macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Database Setup
The system supports dual configurations:
- **SQLite (Default):** Zero setup required. Tables are auto-created inside the workspace as `ai_resume_analyzer.db`.
- **MySQL Integration:**
  If you have MySQL installed and wish to connect it, set the following environment variables:
  ```powershell
  $env:MYSQL_USER="root"
  $env:MYSQL_PASSWORD="your_mysql_password"
  $env:MYSQL_HOST="localhost"
  $env:MYSQL_DB="ai_resume_db"
  ```
  Ensure your MySQL server is running and the database `ai_resume_db` is created.
  Run the initialization utility:
  ```powershell
  python db_init.py
  ```

### 5. Start Application
```powershell
python app.py
```
Open [http://localhost:5000](http://localhost:5000) in your web browser.

---

## 📈 Database Schema Diagram (Relational MySQL)

The tables are configured with cascade deletion constraints:
* **`users`:** Stores hashed password keys and credentials.
* **`resumes`:** Holds raw text parsed from documents, ATS scores, and detailed json format check results.
* **`skills`:** Stores CSV strings of extracted skill keywords.
* **`interviews`:** Logs simulated session types, composite scores, and transcript responses.
* **`recommendations`:** Records matching target roles based on TF-IDF.

---

## 🔮 Future Enhancement Scope

1. **AI Voice Emotion Auditing:** Integrates microphone tone analysis to detect stress indicators.
2. **Video Expression Analysis:** Leverages front-facing camera feeds to gauge visual posture and engagement.
3. **LinkedIn profile Synchronization:** Autocompletes profile data by connecting with LinkedIn API endpoints.
4. **Email notification systems:** Delivers weekly progress statistics to candidate mailboxes.
