document.addEventListener("DOMContentLoaded", function () {

    /* ================= FILTERS ================= */

    const filterButtons = document.querySelectorAll(".filter-btn");
    const programCards = document.querySelectorAll(
        ".programs-grid .program-card"
    );

    filterButtons.forEach(button => {

        button.addEventListener("click", function () {

            const filter = this.dataset.filter;

            /* فعال کردن دکمه */
            filterButtons.forEach(btn => {
                btn.classList.remove("active");
            });

            this.classList.add("active");

            /* فیلتر کارت‌ها */
            programCards.forEach(card => {

                const category = card.dataset.category;

                if (filter === "all" || category === filter) {

                    card.style.display = "";

                    /* اجرای انیمیشن */
                    card.classList.remove("filter-show");

                    requestAnimationFrame(() => {
                        card.classList.add("filter-show");
                    });

                } else {

                    card.classList.remove("filter-show");
                    card.style.display = "none";

                }

            });

        });

    });


    /* ================= FAVORITES ================= */

    const favoriteButtons = document.querySelectorAll(".favorite-btn");

    favoriteButtons.forEach(button => {

        button.addEventListener("click", function (event) {

            event.preventDefault();
            event.stopPropagation();

            const icon = this.querySelector("i");

            if (!icon) return;

            icon.classList.toggle("fa-regular");
            icon.classList.toggle("fa-solid");

        });

    });

});