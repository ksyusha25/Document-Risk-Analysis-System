/**
 * api.js — глобальный API helper. Подключать первым на каждой странице.
 * Доступен как window.API.
 */
(function (window) {
    var API_BASE_URL = '/api/v1';
    var TOKEN_KEY   = 'auth_token';
    var LOGIN_KEY   = 'user_login';
    var ROLE_KEY    = 'user_role';

    // -----------------------------------------------------------------------
    // Токен и данные пользователя
    // -----------------------------------------------------------------------

    function getToken()            { return sessionStorage.getItem(TOKEN_KEY); }
    function setToken(token)       { sessionStorage.setItem(TOKEN_KEY, token); }
    function getUserLogin()        { return sessionStorage.getItem(LOGIN_KEY) || ''; }
    function setUserLogin(login)   { sessionStorage.setItem(LOGIN_KEY, login); }
    function getUserRole()         { return sessionStorage.getItem(ROLE_KEY) || ''; }
    function setUserRole(role)     { sessionStorage.setItem(ROLE_KEY, role); }

    function clearToken() {
        sessionStorage.removeItem(TOKEN_KEY);
        sessionStorage.removeItem(LOGIN_KEY);
        sessionStorage.removeItem(ROLE_KEY);
    }

    function authHeaders() {
        var token = getToken();
        return token ? { 'Authorization': 'Bearer ' + token } : {};
    }

    // Декодирует payload JWT без верификации (для чтения role/sub на клиенте)
    function decodeTokenPayload(token) {
        try {
            var parts = token.split('.');
            if (parts.length !== 3) return null;
            var b64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
            return JSON.parse(atob(b64));
        } catch (e) {
            return null;
        }
    }

    // -----------------------------------------------------------------------
    // Навигация
    // -----------------------------------------------------------------------

    function redirectToLogin() {
        if (!window.location.pathname.endsWith('auth.html')) {
            window.location.replace('auth.html');
        }
    }

    /** Если токена нет — редиректит на auth.html и возвращает false. */
    function requireAuth() {
        if (!getToken()) {
            redirectToLogin();
            return false;
        }
        return true;
    }

    function logout() {
        clearToken();
        window.location.replace('auth.html');
    }

    // -----------------------------------------------------------------------
    // HTTP
    // -----------------------------------------------------------------------

    /**
     * Выполняет запрос к Backend API.
     * Автоматически добавляет Authorization header и обрабатывает 401/403.
     *
     * @param {string} path     — путь относительно API_BASE_URL, например '/auth/login'
     * @param {object} [opts]   — стандартные fetch-опции
     * @returns {Promise<any>}  — распарсенный JSON или null для 204
     */
    async function apiFetch(path, opts) {
        opts = opts || {};

        var headers = Object.assign({}, authHeaders(), opts.headers || {});

        // Content-Type не ставим для FormData — браузер проставит boundary сам
        if (!(opts.body instanceof FormData) && !headers['Content-Type']) {
            headers['Content-Type'] = 'application/json';
        }

        var response = await fetch(API_BASE_URL + path, Object.assign({}, opts, { headers: headers }));

        if (response.status === 401 || response.status === 403) {
            clearToken();
            redirectToLogin();
            var authErr = new Error('Не авторизован');
            authErr.status = response.status;
            throw authErr;
        }

        if (!response.ok) {
            var detail = 'HTTP ' + response.status;
            try {
                var body = await response.json();
                detail = body.detail || JSON.stringify(body);
            } catch (e) { /* тело не JSON */ }
            var apiErr = new Error(detail);
            apiErr.status = response.status;
            throw apiErr;
        }

        if (response.status === 204) return null;
        return response.json();
    }

    // -----------------------------------------------------------------------
    // Публичный интерфейс
    // -----------------------------------------------------------------------

    window.API = {
        getToken:            getToken,
        setToken:            setToken,
        clearToken:          clearToken,
        getUserLogin:        getUserLogin,
        setUserLogin:        setUserLogin,
        getUserRole:         getUserRole,
        setUserRole:         setUserRole,
        authHeaders:         authHeaders,
        decodeTokenPayload:  decodeTokenPayload,
        apiFetch:            apiFetch,
        requireAuth:         requireAuth,
        logout:              logout,
        redirectToLogin:     redirectToLogin,
    };

}(window));
