// --- Global State ---
let currentToken = localStorage.getItem('authToken');
let currentView = 'weather';
let authMode = 'login';
let selectedArticle = null;
let currentQuestion = null;

// --- API Functions (Relative paths for Render) ---
const API = {
    async post(url, body, isUrlEncoded = false) {
        const headers = { 'Content-Type': isUrlEncoded ? 'application/x-www-form-urlencoded' : 'application/json' };
        if (currentToken) headers['Authorization'] = `Bearer ${currentToken}`;
        
        const response = await fetch(url, {
            method: 'POST',
            headers,
            body: isUrlEncoded ? new URLSearchParams(body) : JSON.stringify(body)
        });
        
        const contentType = response.headers.get("content-type");
        if (!response.ok) {
            if (contentType && contentType.indexOf("application/json") !== -1) {
                const err = await response.json();
                throw new Error(err.detail || 'Request failed');
            } else {
                const text = await response.text();
                throw new Error(`Server Error (500): ${text.slice(0, 50)}... Check Render logs.`);
            }
        }
        return response.json();
    },

    async get(url) {
        const headers = {};
        if (currentToken) headers['Authorization'] = `Bearer ${currentToken}`;
        
        const response = await fetch(url, { headers });
        const contentType = response.headers.get("content-type");
        if (!response.ok) {
            if (contentType && contentType.indexOf("application/json") !== -1) {
                const err = await response.json();
                throw new Error(err.detail || 'Request failed');
            } else {
                const text = await response.text();
                throw new Error(`Server Error (500): ${text.slice(0, 50)}...`);
            }
        }
        return response.json();
    },

    async download(url) {
        const headers = { 'Authorization': `Bearer ${currentToken}` };
        const response = await fetch(url, { headers });
        if (!response.ok) throw new Error('Download failed');
        return response.blob();
    }
};

// --- Authentication ---
async function handleAuth() {
    const email = document.getElementById('auth-email').value;
    const password = document.getElementById('auth-password').value;
    const errorEl = document.getElementById('auth-error');
    errorEl.innerText = '';

    try {
        if (authMode === 'login') {
            const data = await API.post('/auth/token', { username: email, password: password }, true);
            currentToken = data.access_token;
            localStorage.setItem('authToken', currentToken);
            initializeApp();
        } else {
            await API.post('/auth/users/', { email, password });
            alert('Registration successful! Please log in.');
            setAuthMode('login');
        }
    } catch (err) {
        errorEl.innerText = err.message;
        if (authMode === 'login') {
            currentToken = null;
            localStorage.removeItem('authToken');
        }
    }
}

function handleLogout() {
    currentToken = null;
    localStorage.removeItem('authToken');
    initializeApp();
}

function setAuthMode(mode) {
    authMode = mode;
    document.getElementById('auth-title').innerText = mode === 'login' ? 'Login' : 'Register';
    document.getElementById('auth-submit-btn').innerText = mode === 'login' ? 'Login' : 'Register';
    document.getElementById('btn-login-mode').className = mode === 'login' ? 'active' : '';
    document.getElementById('btn-register-mode').className = mode === 'register' ? 'active' : '';
    document.getElementById('auth-error').innerText = '';
}

// --- View Management ---
function setCurrentView(view) {
    currentView = view;
    document.querySelectorAll('.view-content').forEach(el => el.style.display = 'none');
    document.getElementById(`view-${view}`).style.display = 'block';
    
    document.querySelectorAll('.app-nav button').forEach(btn => btn.disabled = false);
    document.getElementById(`nav-${view}`).disabled = true;

    if (view === 'weather') loadWeather();
    if (view === 'news') loadNews();
    if (view === 'quiz') loadNextQuestion();
    if (view === 'vocabulary') document.getElementById('vocab-message').innerText = '';
}

// --- Weather ---
async function loadWeather() {
    const city = document.getElementById('weather-city').value;
    const resultsEl = document.getElementById('weather-results');
    resultsEl.innerHTML = 'Loading...';

    try {
        const data = await API.get(`/weather/learning_content/?city=${encodeURIComponent(city)}`);
        resultsEl.innerHTML = '<ul>' + data.map(item => `
            <li><strong>${item.word}</strong>: ${item.description}<br><em>"${item.example_expression || ''}"</em></li>
        `).join('') + '</ul>';
    } catch (err) {
        resultsEl.innerHTML = `<p class="error-message">${err.message}</p>`;
    }
}

function getWeatherContent() { loadWeather(); }

// --- News ---
async function loadNews() {
    const difficulty = document.getElementById('news-difficulty-select').value;
    const container = document.getElementById('news-articles-container');
    document.getElementById('news-list-view').style.display = 'block';
    document.getElementById('news-detail-view').style.display = 'none';
    container.innerHTML = 'Loading articles...';

    try {
        let url = '/news/economy_news/';
        if (difficulty !== 'All') url = `/news/economy_news_by_difficulty/?difficulty=${difficulty}`;
        const articles = await API.get(url);
        
        container.innerHTML = articles.map(article => `
            <div class="article-summary" onclick='viewArticle(${JSON.stringify(article).replace(/'/g, "&apos;")})'>
                <h3>${article.title}</h3>
                <p>${article.description || 'No description'}</p>
                <span>Difficulty: ${article.difficulty_level}</span>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = `<p class="error-message">${err.message}</p>`;
    }
}

async function handleTriggerNewsFetch() {
    try {
        await API.post('/news/fetch_economy_news/', {});
        alert('Fetched new articles!');
        loadNews();
    } catch (err) { alert(err.message); }
}

function viewArticle(article) {
    document.getElementById('news-list-view').style.display = 'none';
    document.getElementById('news-detail-view').style.display = 'block';
    document.getElementById('detail-title').innerText = article.title;
    document.getElementById('detail-difficulty').innerText = article.difficulty_level;
    document.getElementById('detail-date').innerText = new Date(article.published_at).toLocaleDateString();
    document.getElementById('detail-content').innerText = article.content;
    document.getElementById('detail-url').href = article.url;
}

function closeArticle() {
    document.getElementById('news-list-view').style.display = 'block';
    document.getElementById('news-detail-view').style.display = 'none';
}

// --- Quiz ---
async function loadNextQuestion() {
    const area = document.getElementById('quiz-question-area');
    const empty = document.getElementById('quiz-empty-message');
    const resultArea = document.getElementById('quiz-result-area');
    const formArea = document.getElementById('quiz-form-area');
    
    area.style.display = 'block';
    empty.style.display = 'none';
    resultArea.style.display = 'none';
    formArea.style.display = 'block';
    document.getElementById('quiz-answer-input').value = '';
    document.getElementById('quiz-question-text').innerText = 'Loading...';

    try {
        currentQuestion = await API.get('/users/me/quiz/next_question/');
        document.getElementById('quiz-question-text').innerText = currentQuestion.question_text;
    } catch (err) {
        area.style.display = 'none';
        empty.style.display = 'block';
    }
}

async function handleQuizSubmit() {
    const answer = document.getElementById('quiz-answer-input').value;
    if (!answer) return;

    try {
        const res = await API.post('/users/me/quiz/answer/', {
            quiz_question_id: currentQuestion.id,
            user_word_id: currentQuestion.user_word_id,
            submitted_answer: answer
        });
        
        document.getElementById('quiz-form-area').style.display = 'none';
        document.getElementById('quiz-result-area').style.display = 'block';
        document.getElementById('quiz-result-title').innerText = res.is_correct ? 'Correct! ✅' : 'Incorrect! ❌';
    } catch (err) { alert(err.message); }
}

// --- Vocabulary ---
async function handleDownloadVocab() {
    try {
        const blob = await API.download('/users/me/vocabulary_list/download');
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'my_vocabulary_list.txt';
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        document.getElementById('vocab-message').innerText = 'Downloaded successfully!';
    } catch (err) { alert(err.message); }
}

// --- App Initialization ---
async function initializeApp() {
    const authBox = document.getElementById('auth-container');
    const dashBox = document.getElementById('dashboard');

    if (currentToken) {
        authBox.style.display = 'none';
        dashBox.style.display = 'block';
        try {
            const user = await API.get('/auth/users/me/');
            document.getElementById('user-display-email').innerText = user.email;
            setCurrentView('weather');
        } catch (err) {
            handleLogout();
        }
    } else {
        authBox.style.display = 'block';
        dashBox.style.display = 'none';
    }
}

window.onload = initializeApp;