// Core Frontend Logic & Interactive Chatbot

document.addEventListener('DOMContentLoaded', () => {
    // 1. Auto-dismiss Toasts after 5 seconds
    const toasts = document.querySelectorAll('.toast-cyber');
    toasts.forEach(toast => {
        setTimeout(() => {
            toast.style.animation = 'fadeOut 0.5s forwards';
            setTimeout(() => toast.remove(), 500);
        }, 5000);
    });

    // 2. Responsive Sidebar Toggle for Mobile devices
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
    }

    // 3. Theme Toggle Support (Dark/Light mode switcher)
    const themeToggleBtn = document.getElementById('theme-toggle');
    if (themeToggleBtn) {
        // Check stored theme or default to dark
        const currentTheme = localStorage.getItem('theme') || 'dark';
        document.documentElement.setAttribute('data-theme', currentTheme);
        updateThemeToggleIcon(themeToggleBtn, currentTheme);

        themeToggleBtn.addEventListener('click', () => {
            const nextTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', nextTheme);
            localStorage.setItem('theme', nextTheme);
            updateThemeToggleIcon(themeToggleBtn, nextTheme);
        });
    }

    // 4. Interactive Chatbot Panel Logic
    setupChatbot();
});

function updateThemeToggleIcon(btn, theme) {
    if (theme === 'light') {
        btn.innerHTML = '🌙'; // Icon to switch back to dark
        btn.title = 'Switch to Cyber Dark Mode';
    } else {
        btn.innerHTML = '☀️'; // Icon to switch to light
        btn.title = 'Switch to Clean Light Mode';
    }
}

function setupChatbot() {
    // Inject Chatbot UI programmatically if not already present
    if (document.getElementById('chatbot-widget')) return;

    const chatWidget = document.createElement('div');
    chatWidget.id = 'chatbot-widget';
    chatWidget.style.cssText = `
        position: fixed;
        bottom: 25px;
        right: 25px;
        z-index: 1000;
        font-family: 'Outfit', sans-serif;
    `;
    
    chatWidget.innerHTML = `
        <!-- Floating Button -->
        <button id="chat-trigger" style="
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, #6366f1, #a855f7);
            color: #fff;
            border: none;
            cursor: pointer;
            box-shadow: 0 5px 20px rgba(99, 102, 241, 0.4);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            outline: none;
        ">
            💬
        </button>
        
        <!-- Chat Panel -->
        <div id="chat-panel" style="
            position: absolute;
            bottom: 75px;
            right: 0;
            width: 320px;
            height: 400px;
            background: rgba(13, 18, 36, 0.95);
            border: 1px solid rgba(99, 102, 241, 0.3);
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            backdrop-filter: blur(12px);
            display: none;
            flex-direction: column;
            overflow: hidden;
            transition: all 0.3s ease;
        ">
            <!-- Header -->
            <div style="
                background: linear-gradient(135deg, #6366f1, #a855f7);
                padding: 1rem;
                color: #fff;
                display: flex;
                align-items: center;
                justify-content: space-between;
                font-weight: 600;
            ">
                <span style="display:flex;align-items:center;gap:8px;">🤖 Career Copilot</span>
                <button id="chat-close" style="background:none;border:none;color:#fff;cursor:pointer;font-size:1.1rem;">×</button>
            </div>
            
            <!-- Messages -->
            <div id="chat-messages" style="
                flex: 1;
                padding: 1rem;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 10px;
                font-size: 0.875rem;
            ">
                <div style="background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.15); padding: 8px 12px; border-radius: 12px 12px 12px 4px; align-self: flex-start; max-width: 80%; color: #e2e8f0; line-height: 1.4;">
                    Greetings! I am your interactive AI Career Guide. Type questions about <b>resumes</b>, <b>skills</b>, or <b>mock interviews</b>!
                </div>
            </div>
            
            <!-- Input Area -->
            <form id="chat-form" style="
                padding: 10px;
                border-top: 1px solid rgba(255,255,255,0.08);
                display: flex;
                gap: 8px;
            ">
                <input type="text" id="chat-input" placeholder="Type a message..." autocomplete="off" style="
                    flex: 1;
                    background: rgba(13, 18, 36, 0.5);
                    border: 1px solid rgba(99, 102, 241, 0.2);
                    padding: 8px 12px;
                    border-radius: 8px;
                    color: #fff;
                    font-size: 0.85rem;
                    outline: none;
                " />
                <button type="submit" style="
                    background: #6366f1;
                    color: #fff;
                    border: none;
                    padding: 6px 12px;
                    border-radius: 8px;
                    cursor: pointer;
                    font-size: 0.85rem;
                ">Send</button>
            </form>
        </div>
    `;

    document.body.appendChild(chatWidget);

    const trigger = document.getElementById('chat-trigger');
    const panel = document.getElementById('chat-panel');
    const closeBtn = document.getElementById('chat-close');
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');
    const messagesContainer = document.getElementById('chat-messages');

    // Toggle panel
    trigger.addEventListener('click', () => {
        const isVisible = panel.style.display === 'flex';
        panel.style.display = isVisible ? 'none' : 'flex';
        if (!isVisible) {
            input.focus();
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    });

    closeBtn.addEventListener('click', () => {
        panel.style.display = 'none';
    });

    // Form submit
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = input.value.trim();
        if (!text) return;

        // Append user message
        appendMessage(text, 'user');
        input.value = '';

        // Generate response
        setTimeout(() => {
            const reply = getAIResponse(text);
            appendMessage(reply, 'bot');
        }, 500);
    });

    function appendMessage(text, sender) {
        const msgDiv = document.createElement('div');
        if (sender === 'user') {
            msgDiv.style.cssText = `
                background: #6366f1;
                color: #fff;
                padding: 8px 12px;
                border-radius: 12px 12px 4px 12px;
                align-self: flex-end;
                max-width: 80%;
                word-wrap: break-word;
            `;
        } else {
            msgDiv.style.cssText = `
                background: rgba(99, 102, 241, 0.1);
                border: 1px solid rgba(99, 102, 241, 0.15);
                color: #e2e8f0;
                padding: 8px 12px;
                border-radius: 12px 12px 12px 4px;
                align-self: flex-start;
                max-width: 80%;
                word-wrap: break-word;
                line-height: 1.4;
            `;
        }
        msgDiv.innerHTML = text;
        messagesContainer.appendChild(msgDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    function getAIResponse(inputVal) {
        const clean = inputVal.toLowerCase();
        
        if (clean.includes('hello') || clean.includes('hi') || clean.includes('hey')) {
            return "Hello there! I am your AI career companion. How can I guide you today? Ask about <b>resumes</b>, <b>scores</b>, <b>mock interviews</b>, or <b>jobs</b>.";
        }
        if (clean.includes('resume') || clean.includes('upload') || clean.includes('ats') || clean.includes('score')) {
            return "Head over to the <b>Upload Resume</b> section in the navigation menu. Simply drop your PDF or DOCX file, and we will perform a full ATS analysis to compute your match score and detail formatting checks!";
        }
        if (clean.includes('interview') || clean.includes('mock') || clean.includes('prep') || clean.includes('question')) {
            return "Ready to practice? Click on <b>Mock Interview</b>. Select either a Technical session, an HR session, or a General mix. The system asks questions with an interactive timer and grades responses in detail!";
        }
        if (clean.includes('skills') || clean.includes('keywords') || clean.includes('extract')) {
            return "We scan your resume content for developer languages, frameworks, cloud services, and soft skills using standard NLP patterns. Missing industry keywords will be listed as recommendations to improve ATS visibility.";
        }
        if (clean.includes('job') || clean.includes('recommend') || clean.includes('role')) {
            return "Our recommender system evaluates your skills profile against pre-defined roles using TF-IDF text mapping. Go to the dashboard after parsing your resume to inspect your recommended job list!";
        }
        if (clean.includes('help') || clean.includes('guidelines') || clean.includes('clear')) {
            return "No problem! You can get started by going to <b>Upload Resume</b>. Once uploaded, the results are visualised in the <b>Dashboard</b> where you can also boot up custom mock sessions.";
        }
        
        return "I understand! I recommend uploading a clean resume to analyze your skills or starting a mock interview. Let me know if you need specific steps on how to do either!";
    }
}
