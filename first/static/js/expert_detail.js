
document.addEventListener("DOMContentLoaded", () => {
    const page = document.querySelector(".expert-page");

    if (!page) return;

    // Smooth scrolling for links that point to sections on this page.
    page.querySelectorAll('a[href^="#"]').forEach((link) => {
        link.addEventListener("click", (event) => {
            const targetId = link.getAttribute("href");
            const target = targetId ? page.querySelector(targetId) : null;

            if (!target) return;

            event.preventDefault();

            target.scrollIntoView({
                behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
                    ? "auto"
                    : "smooth",
                block: "start",
            });
        });
    });

    // Avoid sending an empty video placeholder to the browser's play controls.
    page.querySelectorAll(".expert-video-card video").forEach((video) => {
        video.addEventListener("error", () => {
            video.setAttribute("aria-label", "ویدئوی معرفی در دسترس نیست");
        });
    });
});