document.addEventListener('DOMContentLoaded', function () {
    var root = document.documentElement;
    var toggleBtn = document.getElementById('theme-toggle');
    var storageKey = 'myfit-theme';

    function getPreferredTheme() {
        var saved = localStorage.getItem(storageKey);

        if (saved === 'light' || saved === 'dark') {
            return saved;
        }

        var prefersDark = window.matchMedia(
            '(prefers-color-scheme: dark)'
        ).matches;

        return prefersDark ? 'dark' : 'light';
    }

    function updateIcon(theme) {
        if (!toggleBtn) return;

        var icon = toggleBtn.querySelector('i');

        if (!icon) return;

        icon.classList.remove('fa-moon', 'fa-sun');

        icon.classList.add(
            theme === 'dark' ? 'fa-sun' : 'fa-moon'
        );

        toggleBtn.setAttribute(
            'aria-label',
            theme === 'dark'
                ? 'فعال کردن حالت روز'
                : 'فعال کردن حالت شب'
        );
    }

    function applyTheme(theme) {
        var nextTheme = theme === 'dark' ? 'dark' : 'light';

        root.setAttribute('data-theme', nextTheme);

        localStorage.setItem(
            storageKey,
            nextTheme
        );

        root.style.colorScheme = nextTheme;

        updateIcon(nextTheme);
    }

    // Apply saved theme or system preference.
    applyTheme(getPreferredTheme());

    // Toggle between light and dark mode.
    if (toggleBtn) {
        toggleBtn.addEventListener('click', function () {
            var current =
                root.getAttribute('data-theme') === 'dark'
                    ? 'dark'
                    : 'light';

            applyTheme(
                current === 'dark'
                    ? 'light'
                    : 'dark'
            );
        });
    }
});