// Interview Workspace Session Logic (AJAX, Timer, Speech)

document.addEventListener('DOMContentLoaded', () => {
    const responseForm = document.getElementById('interview-form');
    if (!responseForm) return; // Not on interview session page

    const answerInput = document.getElementById('answer-input');
    const submitBtn = document.getElementById('submit-btn');
    const qText = document.getElementById('question-text');
    const qNum = document.getElementById('question-number');
    const voiceBtn = document.getElementById('voice-input-btn');
    const timerProgress = document.getElementById('timer-progress');
    const timerText = document.getElementById('timer-text');
    const loadingOverlay = document.getElementById('loading-overlay');

    // 1. Session Timer Configurations
    let timeLeft = 90; // 90 seconds per question
    const timeTotal = 90;
    let timerInterval = null;

    function startTimer() {
        clearInterval(timerInterval);
        timeLeft = timeTotal;
        updateTimerUI();
        
        timerInterval = setInterval(() => {
            timeLeft--;
            updateTimerUI();
            
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                submitAnswer(true); // Auto-submit when time runs out
            }
        }, 1000);
    }

    function updateTimerUI() {
        const percentage = (timeLeft / timeTotal) * 100;
        if (timerProgress) {
            timerProgress.style.width = `${percentage}%`;
            // Change color as it gets lower
            if (timeLeft < 20) {
                timerProgress.style.background = 'var(--accent-red)';
            } else if (timeLeft < 45) {
                timerProgress.style.background = '#f59e0b';
            } else {
                timerProgress.style.background = 'var(--secondary-gradient)';
            }
        }
        if (timerText) {
            const mins = Math.floor(timeLeft / 60);
            const secs = timeLeft % 60;
            timerText.textContent = `${mins}:${secs < 10 ? '0' : ''}${secs}`;
        }
    }

    // 2. Web Speech API (Speech to Text) Implementation
    let recognition = null;
    let isRecording = false;

    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecObj = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecObj();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onstart = () => {
            isRecording = true;
            if (voiceBtn) {
                voiceBtn.classList.add('recording');
                voiceBtn.title = "Stop Listening";
            }
        };

        recognition.onend = () => {
            isRecording = false;
            if (voiceBtn) {
                voiceBtn.classList.remove('recording');
                voiceBtn.title = "Start Dictating (Voice)";
            }
        };

        recognition.onresult = (event) => {
            let interimTranscript = '';
            let finalTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript + ' ';
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }

            if (finalTranscript && answerInput) {
                // Prepend or append to textarea content
                answerInput.value += finalTranscript;
            }
        };

        recognition.onerror = (err) => {
            console.error("Speech Recognition Error: ", err);
            stopRecording();
        };
    } else {
        if (voiceBtn) {
            voiceBtn.style.display = 'none'; // hide microphone if browser doesn't support Web Speech
        }
        console.warn("Speech recognition is not supported in this browser.");
    }

    function toggleRecording() {
        if (!recognition) return;
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    }

    function startRecording() {
        if (recognition) {
            recognition.start();
        }
    }

    function stopRecording() {
        if (recognition) {
            recognition.stop();
        }
    }

    if (voiceBtn) {
        voiceBtn.addEventListener('click', (e) => {
            e.preventDefault();
            toggleRecording();
        });
    }

    // 3. AJAX Submission handling
    function submitAnswer(isTimeout = false) {
        stopRecording();
        clearInterval(timerInterval);

        const ansVal = answerInput.value.trim();
        if (!isTimeout && ansVal.length === 0) {
            alert("Please type or record an answer before submitting.");
            startTimer(); // restart timer
            return;
        }

        // Show spinner overlay
        if (loadingOverlay) {
            loadingOverlay.style.display = 'flex';
        }

        const formData = new FormData();
        formData.append('answer', isTimeout ? (ansVal || "[No response provided - time out]") : ansVal);

        fetch('/interview/submit-answer', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            // Hide spinner overlay
            if (loadingOverlay) {
                loadingOverlay.style.display = 'none';
            }

            if (data.complete) {
                // Redirect to results
                window.location.href = data.redirect_url;
            } else {
                // Update terminal workspace for next question
                if (qText) qText.textContent = data.next_question;
                if (qNum) qNum.textContent = data.next_num;
                if (answerInput) answerInput.value = '';
                // restart timer
                startTimer();
            }
        })
        .catch(err => {
            if (loadingOverlay) {
                loadingOverlay.style.display = 'none';
            }
            console.error("Error submitting answer: ", err);
            alert("An error occurred. Check internet connection.");
            startTimer(); // restart timer
        });
    }

    responseForm.addEventListener('submit', (e) => {
        e.preventDefault();
        submitAnswer(false);
    });

    // Auto boot timer on load
    startTimer();
});
