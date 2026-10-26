
(() => {
    const root = document.querySelector('.program-detail');

    if (!root) return;

    // باز و بسته کردن جلسات تمرینی
    root.querySelectorAll('.pd-day-toggle').forEach((button) => {
        button.addEventListener('click', () => {
            const day = button.closest('.pd-day');
            const isOpen = day.classList.toggle('is-open');

            button.setAttribute('aria-expanded', String(isOpen));
        });
    });

    // انتخاب عناصر مربوط به پیشرفت
    const checks = [
        ...root.querySelectorAll('.pd-exercise-check')
    ];

    const progressBar = root.querySelector('#pd-progress-bar');
    const progressText = root.querySelector('#pd-progress-text');
    const completedText = root.querySelector('#pd-completed-count');
    const totalText = root.querySelector('#pd-total-count');
    const resetButton = root.querySelector('#pd-reset-progress');

    // ذخیره جداگانه پیشرفت هر برنامه در مرورگر
    const storageKey =
        `myfit-program-progress-${window.location.pathname}`;

    // تبدیل اعداد انگلیسی به فارسی
    const toPersian = (value) =>
        String(value).replace(
            /\d/g,
            digit => '۰۱۲۳۴۵۶۷۸۹'[digit]
        );

    // به‌روزرسانی درصد پیشرفت
    function updateProgress() {
        const completed = checks.filter(
            check => check.checked
        ).length;

        const total = checks.length;

        const percent = total
            ? Math.round((completed / total) * 100)
            : 0;

        if (progressBar) {
            progressBar.style.width = `${percent}%`;
        }

        if (progressText) {
            progressText.textContent =
                `${toPersian(percent)}٪`;
        }

        if (completedText) {
            completedText.textContent =
                `${toPersian(completed)} حرکت کامل‌شده`;
        }

        if (totalText) {
            totalText.textContent =
                `${toPersian(total)} حرکت`;
        }

        // تغییر ظاهر حرکت‌های تکمیل‌شده
        checks.forEach((check) => {
            const exercise = check.closest('.pd-exercise');

            if (exercise) {
                exercise.classList.toggle(
                    'is-complete',
                    check.checked
                );
            }
        });

        // ذخیره وضعیت حرکات
        try {
            localStorage.setItem(
                storageKey,
                JSON.stringify(
                    checks.map(check => check.checked)
                )
            );
        } catch (error) {
            // در صورت غیرفعال بودن ذخیره‌سازی،
            // عملکرد صفحه همچنان ادامه پیدا می‌کند.
        }
    }

    // بازیابی پیشرفت ذخیره‌شده
    try {
        const saved = JSON.parse(
            localStorage.getItem(storageKey) || 'null'
        );

        if (Array.isArray(saved)) {
            checks.forEach((check, index) => {
                check.checked = Boolean(saved[index]);
            });
        }
    } catch (error) {
        // نادیده گرفتن اطلاعات ذخیره‌شده نامعتبر
    }

    // ثبت تغییر وضعیت هر حرکت
    checks.forEach((check) => {
        check.addEventListener(
            'change',
            updateProgress
        );
    });

    // شروع دوباره برنامه
    if (resetButton) {
        resetButton.addEventListener('click', () => {
            checks.forEach((check) => {
                check.checked = false;
            });

            updateProgress();
        });
    }

    // محاسبه اولیه پیشرفت هنگام بارگذاری صفحه
    updateProgress();

    // جست‌وجوی حرکات تمرینی
    const search = root.querySelector(
        '#pd-exercise-search'
    );

    if (search) {
        search.addEventListener('input', () => {
            const query = search.value
                .trim()
                .toLocaleLowerCase();

            root.querySelectorAll('.pd-day').forEach((day) => {
                const exercises = [
                    ...day.querySelectorAll('.pd-exercise')
                ];

                let matches = 0;

                exercises.forEach((exercise) => {
                    const text = exercise.textContent
                        .toLocaleLowerCase();

                    const isMatch =
                        !query || text.includes(query);

                    exercise.hidden = !isMatch;

                    if (isMatch) {
                        matches++;
                    }
                });

                // مخفی کردن جلساتی که نتیجه‌ای ندارند
                day.hidden = Boolean(query) && matches === 0;

                // باز کردن جلسه دارای نتیجه
                if (query && matches > 0) {
                    day.classList.add('is-open');

                    const toggle = day.querySelector(
                        '.pd-day-toggle'
                    );

                    if (toggle) {
                        toggle.setAttribute(
                            'aria-expanded',
                            'true'
                        );
                    }
                }
            });
        });
    }
})();

document.addEventListener("DOMContentLoaded", () => {
    const hero = document.querySelector(".pdx-hero");

    if (!hero) return;

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    // 1. نمایش نرم هیرو
    if (!reduceMotion) {
        hero.classList.add("pdx-js-ready");

        const elements = hero.querySelectorAll(
            ".pdx-chips, .pdx-copy h1, .pdx-desc, .pdx-cta, .pdx-facts, .pdx-card"
        );

        elements.forEach((element, index) => {
            element.style.setProperty(
                "--pdx-delay",
                `${index * 65}ms`
            );

            element.classList.add("pdx-js-reveal");
        });
    }

    // 2. انیمیشن شمارنده‌های آمار
    const counters = hero.querySelectorAll(".pdx-facts strong");

    function animateCounter(element) {
        if (element.dataset.animated === "true") return;

        const originalText = element.textContent.trim();
        const match = originalText.match(/\d+/);

        if (!match) return;

        const target = Number(match[0]);

        // فقط اعداد را متحرک کن؛ متن فارسی حفظ می‌شود.
        if (target <= 0 || target > 1000) return;

        element.dataset.animated = "true";

        if (reduceMotion) return;

        const duration = 650;
        const startTime = performance.now();

        function updateCounter(now) {
            const progress = Math.min(
                (now - startTime) / duration,
                1
            );

            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.round(target * eased);

            element.textContent = originalText.replace(
                match[0],
                current.toLocaleString("fa-IR")
            );

            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                element.textContent = originalText.replace(
                    match[0],
                    target.toLocaleString("fa-IR")
                );
            }
        }

        requestAnimationFrame(updateCounter);
    }

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    counters.forEach(animateCounter);
                    observer.disconnect();
                }
            });
        }, { threshold: 0.3 });

        observer.observe(hero);
    } else {
        counters.forEach(animateCounter);
    }

    // 3. رفتن نرم به بخش تمرین‌ها
    const startButton = hero.querySelector(
        '.pdx-cta a[href="#pd-workouts"]'
    );

    const workoutSection = document.getElementById("pd-workouts");

    if (startButton && workoutSection) {
        startButton.addEventListener("click", (event) => {
            event.preventDefault();

            workoutSection.scrollIntoView({
                behavior: reduceMotion ? "auto" : "smooth",
                block: "start"
            });
        });
    }

    // 4. افکت ملایم دکمه‌ها
    hero.querySelectorAll(".pdx-cta .pdx-btn").forEach((button) => {
        button.addEventListener("pointerdown", () => {
            button.classList.add("pdx-is-pressed");
        });

        const releaseButton = () => {
            button.classList.remove("pdx-is-pressed");
        };

        button.addEventListener("pointerup", releaseButton);
        button.addEventListener("pointercancel", releaseButton);
        button.addEventListener("pointerleave", releaseButton);
    });
});
