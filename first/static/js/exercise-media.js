document.querySelectorAll('.exercise-tutorial').forEach(tutorial => {
    const image = tutorial.querySelector('[data-gif]');
    const button = tutorial.querySelector('.exercise-animation-toggle');
    if (!image || !button) return;
    let playing = false;
    const setPlaying = value => {
        playing = value;
        image.src = playing ? image.dataset.gif : image.dataset.poster;
        button.textContent = playing ? 'توقف گیف' : 'پخش گیف';
        button.setAttribute('aria-pressed', String(playing));
    };
    tutorial.addEventListener('toggle', () => {
        setPlaying(tutorial.open && !window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    });
    button.addEventListener('click', () => setPlaying(!playing));
});
