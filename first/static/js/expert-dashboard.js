(function () {
    'use strict';
    const root = document.querySelector('.mx-dashboard');
    if (!root) return;

    const menu = document.getElementById('mobileMenu');
    const sidebar = document.getElementById('expertSidebar');
    const overlay = document.getElementById('mobileOverlay');
    const search = document.getElementById('dashboardSearch');
    const themeButton = document.querySelector('[data-theme-toggle]');

    function toggleMenu(force) {
        const open = typeof force === 'boolean' ? force : !sidebar.classList.contains('open');
        sidebar.classList.toggle('open', open);
        overlay.classList.toggle('open', open);
        document.body.style.overflow = open ? 'hidden' : '';
    }
    if (menu) menu.addEventListener('click', () => toggleMenu());
    if (overlay) overlay.addEventListener('click', () => toggleMenu(false));
    document.querySelectorAll('.mx-nav a').forEach(a => a.addEventListener('click', () => {
        if (window.innerWidth <= 780) toggleMenu(false);
    }));

    const savedTheme = localStorage.getItem('myfit-theme');
    if (savedTheme === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
    function updateThemeIcon() {
        if (!themeButton) return;
        const dark = document.documentElement.getAttribute('data-theme') === 'dark';
        themeButton.innerHTML = dark ? '<i class="fa-solid fa-sun"></i>' : '<i class="fa-solid fa-moon"></i>';
    }
    updateThemeIcon();
    if (themeButton) themeButton.addEventListener('click', function () {
        const dark = document.documentElement.getAttribute('data-theme') === 'dark';
        if (dark) document.documentElement.removeAttribute('data-theme');
        else document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('myfit-theme', dark ? 'light' : 'dark');
        updateThemeIcon();
    });

    if (search) {
        search.addEventListener('input', function () {
            const q = this.value.trim().toLowerCase();
            document.querySelectorAll('[data-search]').forEach(item => {
                const text = (item.getAttribute('data-search') || '').toLowerCase();
                item.hidden = q && !text.includes(q);
            });
        });
    }

    document.querySelectorAll('[data-program-type]').forEach(card => {
        card.addEventListener('click', function (event) {
            const target = this.getAttribute('href');
            if (!target || target === '#') return;
            const destination = document.querySelector(target);
            if (destination) destination.scrollIntoView({ behavior: 'smooth', block: 'center' });
            event.preventDefault();
        });
    });
})();
