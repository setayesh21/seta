document.addEventListener("DOMContentLoaded", () => {

    /* =========================================
       MYFIT — Assessment Result
       ========================================= */

    /* ---------- Recovery Progress ---------- */

    const recoveryProgress = document.querySelector(".recovery-progress");

    if (recoveryProgress) {
        let score = parseFloat(
            recoveryProgress.dataset.score || "0"
        );

        if (isNaN(score)) {
            score = 0;
        }

        score = Math.max(0, Math.min(100, score));

        requestAnimationFrame(() => {
            setTimeout(() => {
                recoveryProgress.style.width = `${score}%`;
            }, 250);
        });
    }


    /* ---------- Reveal Animation ---------- */

    const animatedItems = document.querySelectorAll(".result-animate");

    if (animatedItems.length) {
        const observer = new IntersectionObserver(
            (entries, obs) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        obs.unobserve(entry.target);
                    }
                });
            },
            {
                threshold: 0.12
            }
        );

        animatedItems.forEach(item => {
            observer.observe(item);
        });
    }


    /* ---------- Score Color ---------- */

    if (recoveryProgress) {
        const score = parseFloat(
            recoveryProgress.dataset.score || "0"
        );

        const recoveryCard =
            document.querySelector(".recovery-score-wrap");

        if (recoveryCard) {
            if (score < 40) {
                recoveryCard.classList.add("recovery-low");
            } else if (score < 70) {
                recoveryCard.classList.add("recovery-medium");
            } else {
                recoveryCard.classList.add("recovery-high");
            }
        }
    }


    /* ---------- Smooth Anchor Scroll ---------- */

    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", event => {

            const targetId = link.getAttribute("href");

            if (!targetId || targetId === "#") {
                return;
            }

            const target = document.querySelector(targetId);

            if (!target) {
                return;
            }

            event.preventDefault();

            target.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        });
    });

});