/* =========================================================
   MYFIT — Assessment Result
   File: static/js/assessment-result.js
   Compatible with assessment_result.html
   ========================================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {
    initRecoveryProgress();
    initWorkoutNavigation();
    initWorkoutCardAnimations();
    initExerciseImages();
    initExerciseTutorials();
    initPrintProgram();
    initAccessibleInteractions();
});

/* ---------------------------------------------------------
   1. Recovery progress bar
   مقدار امتیاز را از data-score در HTML می‌خواند.
   --------------------------------------------------------- */

function initRecoveryProgress() {
    const progressBars = document.querySelectorAll(".recovery-progress");

    progressBars.forEach((bar) => {
        const rawScore = Number.parseFloat(bar.dataset.score);
        const score = Number.isFinite(rawScore)
            ? Math.min(100, Math.max(0, rawScore))
            : 0;

        bar.style.width = "0%";
        bar.setAttribute("role", "progressbar");
        bar.setAttribute("aria-label", "امتیاز ریکاوری");
        bar.setAttribute("aria-valuemin", "0");
        bar.setAttribute("aria-valuemax", "100");
        bar.setAttribute("aria-valuenow", String(score));

        requestAnimationFrame(() => {
            bar.style.width = `${score}%`;
        });
    });
}

/* ---------------------------------------------------------
   2. Workout day navigation
   کلیک روی خلاصه‌ی روزها، کاربر را به جلسه مربوطه می‌برد.
   --------------------------------------------------------- */

function initWorkoutNavigation() {
    const dayLinks = document.querySelectorAll(
        '.week-summary a[href^="#workout-"]'
    );

    dayLinks.forEach((link) => {
        link.addEventListener("click", (event) => {
            const targetId = link.getAttribute("href");

            if (!targetId) return;

            const target = document.getElementById(
                targetId.slice(1)
            );

            if (!target) return;

            event.preventDefault();

            target.scrollIntoView({
                behavior: prefersReducedMotion() ? "auto" : "smooth",
                block: "start"
            });

            // فوکوس دسترس‌پذیر، بدون تغییر ساختار HTML
            if (!target.hasAttribute("tabindex")) {
                target.setAttribute("tabindex", "-1");
            }

            window.setTimeout(() => {
                target.focus({ preventScroll: true });
            }, prefersReducedMotion() ? 0 : 350);

            // مشخص کردن روز انتخاب‌شده
            dayLinks.forEach((item) => {
                item.removeAttribute("aria-current");
            });

            link.setAttribute("aria-current", "location");
        });
    });

    // هنگام ورود مستقیم با آدرس دارای #workout-ID
    if (window.location.hash.startsWith("#workout-")) {
        const target = document.querySelector(
            window.location.hash
        );

        if (target) {
            window.setTimeout(() => {
                target.scrollIntoView({
                    behavior: "auto",
                    block: "start"
                });
            }, 100);
        }
    }
}

/* ---------------------------------------------------------
   3. Workout card entrance animation
   فقط از کلاس‌های موجود استفاده می‌کند.
   --------------------------------------------------------- */

function initWorkoutCardAnimations() {
    const cards = document.querySelectorAll(
        ".workout-card, .profile-card, .analysis-card, .recovery-card"
    );

    if (!cards.length) return;

    if (
        prefersReducedMotion() ||
        !("IntersectionObserver" in window)
    ) {
        cards.forEach((card) => {
            card.classList.add("is-visible");
        });
        return;
    }

    const observer = new IntersectionObserver(
        (entries, currentObserver) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;

                entry.target.classList.add("is-visible");
                currentObserver.unobserve(entry.target);
            });
        },
        {
            threshold: 0.08,
            rootMargin: "0px 0px -25px 0px"
        }
    );

    cards.forEach((card) => {
        observer.observe(card);
    });
}

/* ---------------------------------------------------------
   4. Exercise images
   تصاویر حرکات را بررسی می‌کند تا در صورت خطا، جای خالی
   نامناسبی در صفحه ایجاد نشود.
   --------------------------------------------------------- */

function initExerciseImages() {
    const images = document.querySelectorAll(
        ".program-exercise-photo, .exercise-media img"
    );

    images.forEach((img) => {
        img.addEventListener("error", () => {
            img.classList.add("image-load-error");
            img.setAttribute("aria-hidden", "true");
            img.hidden = true;
        });

        img.addEventListener("load", () => {
            img.classList.remove("image-load-error");
            img.hidden = false;
        });

        // برای تصاویر از قبل بارگذاری‌شده
        if (img.complete && img.naturalWidth === 0 && img.src) {
            img.classList.add("image-load-error");
            img.hidden = true;
        }
    });
}

/* ---------------------------------------------------------
   5. Exercise tutorial details
   بخش «این برنامه چطور شخصی‌سازی شد؟» را مدیریت می‌کند.
   --------------------------------------------------------- */

function initExerciseTutorials() {
    const tutorials = document.querySelectorAll(
        "details.exercise-tutorial"
    );

    tutorials.forEach((details) => {
        const summary = details.querySelector("summary");

        if (!summary) return;

        summary.setAttribute("aria-expanded", String(details.open));

        details.addEventListener("toggle", () => {
            summary.setAttribute(
                "aria-expanded",
                String(details.open)
            );
        });
    });
}

/* ---------------------------------------------------------
   6. Print program
   اگر دکمه‌ای با data-print-program به HTML اضافه شود،
   با کلیک روی آن پنجره چاپ باز می‌شود.
   --------------------------------------------------------- */

function initPrintProgram() {
    const printButtons = document.querySelectorAll(
        "[data-print-program]"
    );

    printButtons.forEach((button) => {
        button.addEventListener("click", () => {
            window.print();
        });
    });
}

/* ---------------------------------------------------------
   7. Accessibility
   پشتیبانی از لینک‌ها و کنترل‌های صفحه با صفحه‌کلید.
   --------------------------------------------------------- */

function initAccessibleInteractions() {
    const result = document.querySelector(".smart-result");

    if (!result) return;

    // جلوگیری از باز شدن لینک‌های نامعتبر خلاصه‌ی جلسات
    const dayLinks = result.querySelectorAll(".week-summary a");

    dayLinks.forEach((link) => {
        const href = link.getAttribute("href");

        if (!href || !href.startsWith("#")) {
            return;
        }

        const target = document.getElementById(href.slice(1));

        if (!target) {
            link.setAttribute("aria-disabled", "true");
            link.addEventListener("click", (event) => {
                event.preventDefault();
            });
        }
    });
}

/* ---------------------------------------------------------
   8. Reduced motion preference
   رعایت تنظیمات کاهش انیمیشن سیستم‌عامل کاربر.
   --------------------------------------------------------- */

function prefersReducedMotion() {
    return (
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
    );
}
