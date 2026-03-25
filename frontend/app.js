document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const micBtn = document.getElementById('mic-btn');
    const langSelector = document.getElementById('lang-selector');

    let isRecording = false;
    let recognition;

    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRec();
        recognition.continuous = false;
        recognition.interimResults = false;

        recognition.onstart = () => {
            isRecording = true;
            micBtn.classList.add('recording');
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            userInput.value = transcript;
            handleSend();
        };

        recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            isRecording = false;
            micBtn.classList.remove('recording');
        };

        recognition.onend = () => {
            isRecording = false;
            micBtn.classList.remove('recording');
        };
    } else {
        micBtn.style.display = 'none';
    }

    micBtn.addEventListener('click', () => {
        if (isRecording) {
            recognition.stop();
        } else {
            recognition.lang = langSelector.value === 'hi' ? 'hi-IN' : 'en-US';
            try { recognition.start(); } catch (e) {}
        }
    });

    sendBtn.addEventListener('click', handleSend);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSend();
    });

    function addMessage(text, isUser, sources = []) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${isUser ? 'user-message' : 'ai-message'}`;
        
        let html = `<div class="bubble">${text.replace(/\n/g, '<br>')}</div>`;
        if (sources && sources.length > 0) {
            html += `<div class="sources">Sources: ${sources.join(', ')}</div>`;
        }
        
        msgDiv.innerHTML = html;
        chatMessages.appendChild(msgDiv);
        chatMessages.parentElement.scrollTop = chatMessages.parentElement.scrollHeight;
        
        if (!isUser) {
            speakText(text, langSelector.value);
        }
    }

    function addTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'typing-indicator';
        indicator.id = 'typing-indicator';
        indicator.innerHTML = '<span></span><span></span><span></span>';
        chatMessages.appendChild(indicator);
        chatMessages.parentElement.scrollTop = chatMessages.parentElement.scrollHeight;
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) indicator.remove();
    }

    function speakText(text, lang='en') {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
            const cleanText = text.replace(/Disclaimer:.*/gi, '');
            const utterance = new SpeechSynthesisUtterance(cleanText);
            utterance.lang = lang === 'hi' ? 'hi-IN' : 'en-US';
            window.speechSynthesis.speak(utterance);
        }
    }

    async function handleSend() {
        const text = userInput.value.trim();
        if (!text) return;

        addMessage(text, true);
        userInput.value = '';
        addTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query: text,
                    language: langSelector.value
                })
            });

            const data = await response.json();
            removeTypingIndicator();
            
            if (response.ok) {
                addMessage(data.response, false, data.sources);
            } else {
                addMessage(`Server Error: ${data.detail || 'Could not fetch response.'}`, false);
            }

        } catch (error) {
            removeTypingIndicator();
            addMessage(`Connection Error! Make sure the backend API is running.`, false);
        }
    }
});
