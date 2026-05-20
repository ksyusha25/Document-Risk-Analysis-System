(() => {
    // Если уже авторизован — сразу на рабочую страницу
    if (API.getToken()) {
        window.location.replace('exceptions.html');
        return;
    }

    const form          = document.getElementById('login-form');
    const loginInput    = document.getElementById('login-input');
    const passwordInput = document.getElementById('password-input');
    const errorMessage  = document.getElementById('error-message');

    if (!form) return;

    const submitBtn = form.querySelector('button[type="submit"]');

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        errorMessage.textContent = '';

        const login    = loginInput.value.trim();
        const password = passwordInput.value;

        if (!login || !password) {
            errorMessage.textContent = 'Введите логин и пароль';
            return;
        }

        submitBtn.disabled    = true;
        submitBtn.textContent = 'Вход...';

        try {
            const data = await API.apiFetch('/auth/login', {
                method: 'POST',
                body: JSON.stringify({ login, password }),
            });

            API.setToken(data.access_token);
            API.setUserLogin(login);

            const payload = API.decodeTokenPayload(data.access_token);
            if (payload && payload.role) {
                API.setUserRole(payload.role);
            }

            window.location.replace('exceptions.html');
        } catch (err) {
            if (err.status === 401) {
                errorMessage.textContent = 'Неверный логин или пароль';
            } else if (err.status === 403) {
                errorMessage.textContent = 'Доступ запрещён';
            } else {
                errorMessage.textContent = 'Ошибка сервера. Попробуйте позже.';
            }
        } finally {
            submitBtn.disabled    = false;
            submitBtn.textContent = 'Войти';
        }
    });
})();
