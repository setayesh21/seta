document.addEventListener('DOMContentLoaded', function () {

    const sliderWraps = document.querySelectorAll('.ep-all-slider-wrap');

    sliderWraps.forEach(function (wrap) {

        const track = wrap.querySelector('.ep-all-slider');
        const prevBtn = wrap.querySelector('.ep-slider-prev');
        const nextBtn = wrap.querySelector('.ep-slider-next');

        if (!track || !prevBtn || !nextBtn) return;

        function getScrollStep() {
            const firstCard = track.querySelector('.ep-simple-card');
            if (!firstCard) return track.clientWidth;

            const cardStyle = window.getComputedStyle(firstCard);
            const gap = parseInt(window.getComputedStyle(track).columnGap || window.getComputedStyle(track).gap || '14', 10);

            return firstCard.getBoundingClientRect().width + gap;
        }

        prevBtn.addEventListener('click', function () {
            // چون صفحه RTL است، "قبلی" یعنی اسکرول به سمت راست (مقدار مثبت)
            track.scrollBy({ left: getScrollStep(), behavior: 'smooth' });
        });

        nextBtn.addEventListener('click', function () {
            // "بعدی" یعنی اسکرول به سمت چپ (مقدار منفی)
            track.scrollBy({ left: -getScrollStep(), behavior: 'smooth' });
        });

    });

});