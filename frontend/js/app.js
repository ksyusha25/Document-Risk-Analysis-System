(() => {
    const PRODUCT_NAME = 'Система анализа документов';

    const NAV_ITEMS = [
        { key: 'exceptions', href: 'exceptions.html', label: 'Исключения' },
        { key: 'audit-log',  href: 'audit-log.html',  label: 'Журнал проверок' },
        { key: 'admins',     href: 'admins.html',      label: 'Администрирование' },
    ];

    const isShellPage = document.body.dataset.layout === 'shell';

    // Защита shell-страниц: без токена → auth.html
    if (isShellPage && !API.requireAuth()) {
        return;
    }

    const currentUserLogin = API.getUserLogin() || '—';
    const isSuperAdmin     = API.getUserRole() === 'SUPER_ADMIN';

    // Шапка — присутствует на всех страницах
    const header = document.createElement('header');
    header.className = 'app-header';
    header.innerHTML = `
      <div class="app-header__inner">
        <p class="app-header__title">${PRODUCT_NAME}</p>
      </div>
    `;
    document.body.prepend(header);

    if (!isShellPage) {
        return;
    }

    // Переадресация с admins.html для не-SUPER_ADMIN
    const activeNavKey = document.body.dataset.nav || '';
    if (activeNavKey === 'admins' && !isSuperAdmin) {
        window.location.replace('exceptions.html');
        return;
    }

    const shell = document.getElementById('app-shell');
    if (!shell) return;

    const navItemsHtml = NAV_ITEMS
        .filter((item) => item.key !== 'admins' || isSuperAdmin)
        .map((item) => {
            const isActive   = item.key === activeNavKey;
            const activeClass = isActive ? ' sidebar-link--active' : '';
            return `<a class="sidebar-link${activeClass}" href="${item.href}">${item.label}</a>`;
        })
        .join('');

    shell.insertAdjacentHTML(
        'afterbegin',
        `
        <aside class="sidebar">
          <div class="sidebar-user">
            <p class="sidebar-user__label">Пользователь</p>
            <p class="sidebar-user__login">${currentUserLogin}</p>
            <a class="sidebar-logout" href="#">Выйти</a>
          </div>
          <nav class="sidebar-nav" aria-label="Разделы панели">
            ${navItemsHtml}
          </nav>
        </aside>
        `
    );

    const logoutLink = shell.querySelector('.sidebar-logout');
    if (logoutLink) {
        logoutLink.addEventListener('click', (e) => {
            e.preventDefault();
            API.logout();
        });
    }
})();
