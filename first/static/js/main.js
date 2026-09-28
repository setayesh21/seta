document.addEventListener('DOMContentLoaded', function () {
    var backToTopBtn = document.getElementById('back-to-top');
    if (!backToTopBtn) return;

    window.addEventListener('scroll', function () {
        if (window.scrollY > 400) {
            backToTopBtn.classList.add('show');
        } else {
            backToTopBtn.classList.remove('show');
        }
    });

    backToTopBtn.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
});

document.addEventListener('DOMContentLoaded', function () {
    const hamburgerBtn = document.getElementById('hamburger-btn');
    const mainNav = document.getElementById('mainNav');

    if (hamburgerBtn && mainNav) {
        // باز و بسته کردن منو در موبایل
        hamburgerBtn.addEventListener('click', function () {
            hamburgerBtn.classList.toggle('active');
            mainNav.classList.toggle('active');
        });

        // بستن منو با کلیک روی هر لینک
        const navLinks = mainNav.querySelectorAll('a');
        navLinks.forEach(function (link) {
            link.addEventListener('click', function () {
                hamburgerBtn.classList.remove('active');
                mainNav.classList.remove('active');
            });
        });
    }
});