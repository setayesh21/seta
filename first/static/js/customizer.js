document.addEventListener("DOMContentLoaded", () => {

    const milkBtn = document.getElementById("milk-btn");

    const milkLayer = document.querySelector(".milk-layer");
    const milkPour = document.querySelector(".milk-pour");


    let milkAdded = false;


    milkBtn.addEventListener("click", () => {

        // جلوگیری از اجرای دوباره
        if (milkAdded) {
            return;
        }


        milkAdded = true;


        // شروع ریختن شیر
        milkPour.classList.add("active");


        /*
            وقتی انیمیشن تمام شد،
            لایه ثابت شیر را نمایش بده.
        */

        milkPour.addEventListener(
            "animationend",
            () => {

                milkLayer.style.opacity = "1";

                milkLayer.style.transform = "scaleY(1)";

                milkPour.classList.remove("active");

            },
            { once: true }
        );

    });

});