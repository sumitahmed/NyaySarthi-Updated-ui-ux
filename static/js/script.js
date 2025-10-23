document.addEventListener('DOMContentLoaded', () => {
    const chatBox = document.getElementById('chatBox');
    const userInput = document.getElementById('userInput');
    const sendBtn = document.getElementById('sendBtn');
    const micBtn = document.getElementById('micBtn');
    const themeToggle = document.getElementById('themeToggle');
    const emptyState = document.getElementById('emptyState');
    const languageSelect = document.getElementById('languageSelect');

    // Auto-resize textarea
    userInput.addEventListener('input', function () {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });

    // Theme toggle
    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark');
        themeToggle.querySelector('.sun-icon').classList.toggle('hidden');
        themeToggle.querySelector('.moon-icon').classList.toggle('hidden');
    });

    // Send message function
    function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        if (emptyState) emptyState.classList.add('hidden');

        appendMessage('user', message);
        userInput.value = '';
        userInput.style.height = 'auto';

        setTimeout(() => {
            sendToBot(message);
        }, 500);
    }

    // Append message
    function appendMessage(sender, text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        if (sender === 'user') {
            avatar.textContent = '👤';
        } else {
            const img = document.createElement('img');
            img.src = 'static/images/NyayaSarthi.ico';
            img.alt = 'NyayaSarthi';
            img.style.width = '100%';
            img.style.height = '100%';
            img.style.objectFit = 'contain';
            avatar.appendChild(img);
        }


        const content = document.createElement('div');
        content.className = 'message-content';
        content.textContent = text;

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        chatBox.appendChild(messageDiv);

        chatBox.parentElement.scrollTop = chatBox.parentElement.scrollHeight;
    }

    // Send to bot
    function sendToBot(message) {
        fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, language: languageSelect.value })
        })
            .then(res => res.json())
            .then(data => {
                appendMessage('bot', data.response || 'Sorry, something went wrong.');
            })
            .catch(() => {
                appendMessage('bot', 'Connection error. Please try again.');
            });
    }

    // Send button
    sendBtn.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Voice input
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;

        recognition.onresult = (event) => {
            userInput.value = event.results[0][0].transcript;
            micBtn.classList.remove('recording');
        };

        recognition.onerror = () => micBtn.classList.remove('recording');
        recognition.onend = () => micBtn.classList.remove('recording');

        micBtn.addEventListener('click', () => {
            if (micBtn.classList.contains('recording')) {
                recognition.stop();
            } else {
                recognition.start();
                micBtn.classList.add('recording');
            }
        });
    } else {
        micBtn.style.display = 'none';
    }
});
