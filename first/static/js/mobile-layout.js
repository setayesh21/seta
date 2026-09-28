document.addEventListener('DOMContentLoaded', function () {
    console.log('Mobile Layout Initialized');

    function handleResponsiveLayout() {
        const isMobile = window.innerWidth <= 768;
        const container = document.querySelector('.customizer-container');

        if (container) {
            if (isMobile) {
                container.classList.add('mobile-view');
            } else {
                container.classList.remove('mobile-view');
            }
        }
    }

    window.addEventListener('resize', handleResponsiveLayout);
    handleResponsiveLayout();
});