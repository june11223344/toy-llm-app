let currentLessonId = null;

// --- Authentication ---

function getToken() {
    return localStorage.getItem('access_token');
}

function setToken(token) {
    localStorage.setItem('access_token', token);
}

function clearToken() {
    localStorage.removeItem('access_token');
}

function login() {
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    const authError = document.getElementById('auth-error');

    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    fetch('/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
    })
    .then(res => {
        if (!res.ok) {
            throw new Error('Login failed. Check your email and password.');
        }
        return res.json();
    })
    .then(data => {
        setToken(data.access_token);
        initializeApp();
    })
    .catch(error => {
        authError.innerText = error.message;
    });
}

function register() {
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const authError = document.getElementById('auth-error');

    fetch('/auth/users/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, role: 'user' }), // Default role
    })
    .then(res => {
        if (!res.ok) {
            throw new Error('Registration failed. Email might already be in use.');
        }
        return res.json();
    })
    .then(() => {
        alert('Registration successful! Please log in.');
        document.getElementById('login-email').value = email;
        document.getElementById('login-password').value = ''; // Clear password field
        authError.innerText = '';
    })
    .catch(error => {
        authError.innerText = error.message;
    });
}

function logout() {
    clearToken();
    initializeApp();
}

// --- API Calls with Auth ---

function getAuthHeaders() {
    const token = getToken();
    return token ? { 'Authorization': `Bearer ${token}` } : {};
}

function fetchWithAuth(url, options = {}) {
    const headers = { ...options.headers, ...getAuthHeaders() };
    return fetch(url, { ...options, headers }).then(res => {
        if (res.status === 401) { // Unauthorized
            logout();
            throw new Error('Session expired. Please log in again.');
        }
        return res;
    });
}

// --- Application Logic ---

function loadLessons() {
    fetchWithAuth("/lessons")
        .then(res => res.json())
        .then(lessons => {
            const lessonListDiv = document.getElementById("lesson-list");
            lessonListDiv.innerHTML = ''; // Clear old lessons
            lessons.forEach(lesson => {
                const button = document.createElement("button");
                button.innerText = lesson.title;
                button.onclick = () => selectLesson(lesson.id, lesson.title);
                lessonListDiv.appendChild(button);
            });
        });
}

function selectLesson(lessonId, lessonTitle) {
    currentLessonId = lessonId;

    fetchWithAuth(`/lesson/${lessonId}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById("lesson-title").innerText = lessonTitle;
            document.getElementById("lesson-content").innerText = data.content;
            document.getElementById("quiz-question").innerText = data.quiz_question;
            document.getElementById("answer").value = "";
            document.getElementById("result").innerText = "";
            document.getElementById("lesson-container").style.display = "block";
        });
}

function submitAnswer() {
    if (currentLessonId === null) return;
    const answer = document.getElementById("answer").value;

    fetchWithAuth(`/lesson/${currentLessonId}/quiz`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer })
    })
    .then(res => {
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        return res.json();
    })
    .then(d => {
        document.getElementById("result").innerText =
            d.correct ? "Correct ✅" : "Wrong ❌\n\n" + d.explanation;
    })
    .catch(error => {
        console.error("Error:", error);
        document.getElementById("result").innerText = "Error: " + error.message;
    });
}

function initializeApp() {
    const token = getToken();
    const authContainer = document.getElementById('auth-container');
    const mainContainer = document.getElementById('main-container');

    if (token) {
        authContainer.style.display = 'none';
        mainContainer.style.display = 'block';

        // Fetch user info to display email
        fetchWithAuth('/auth/users/me/')
            .then(res => res.json())
            .then(user => {
                document.getElementById('user-email').innerText = user.email;
            });
        
        loadLessons();
    } else {
        authContainer.style.display = 'block';
        mainContainer.style.display = 'none';
        document.getElementById('lesson-list').innerHTML = '';
        document.getElementById('lesson-container').style.display = 'none';
    }
}

// Initial load
window.onload = initializeApp;