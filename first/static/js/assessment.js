document.addEventListener('DOMContentLoaded', function () {

    const TOTAL_STEPS = 8;
    let currentStep = 1;

    const steps = document.querySelectorAll('.assess-step');
    const dots = document.querySelectorAll('.assess-step-dot');
    const lines = document.querySelectorAll('.assess-step-line');
    const ring = document.getElementById('assessRing');
    const ringLabel = document.getElementById('assessRingLabel');
    const stepBadge = document.getElementById('assessStepBadge');
    const stepTitle = document.getElementById('assessStepTitle');
    const stepDesc = document.getElementById('assessStepDesc');
    const prevBtn = document.getElementById('assessPrev');
    const nextBtn = document.getElementById('assessNext');
    const form = document.getElementById('assessForm');

    const stepInfo = {
        1: ['اطلاعات پایه', 'لطفاً اطلاعات اولیه خود را وارد کنید.'],
        2: ['هدف اصلی', 'هدف تمرینی و ورزشی خود را انتخاب کن.'],
        3: ['سطح فعلی', 'سطح فعلی تمرینی خودت رو مشخص کن.'],
        4: ['سابقه تمرینی', 'سابقه و تعداد جلسات هفتگی رو بگو.'],
        5: ['شرایط تمرین', 'محل، تجهیزات و زمان تمرینت رو مشخص کن.'],
        6: ['محدودیت‌ها', 'اگه آسیب‌دیدگی یا محدودیتی داری بگو.'],
        7: ['سبک زندگی', 'فعالیت روزانه، خواب و استرس رو بگو.'],
        8: ['نتیجه ارزیابی', 'ارزیابیت آماده‌ست.'],
    };

    function renderStep() {
        steps.forEach(function (step) {
            step.style.display = (parseInt(step.dataset.step, 10) === currentStep) ? 'block' : 'none';
        });

        dots.forEach(function (dot) {
            const n = parseInt(dot.dataset.step, 10);
            dot.classList.toggle('current', n === currentStep);
            dot.classList.toggle('done', n < currentStep);
        });

        lines.forEach(function (line, index) {
            line.classList.toggle('done', (index + 1) < currentStep);
        });

        const percent = (currentStep / TOTAL_STEPS) * 100;
        if (ring) ring.style.setProperty('--percent', percent);
        if (ringLabel) ringLabel.innerHTML = currentStep + '<small>/' + TOTAL_STEPS + '</small>';
        if (stepBadge) stepBadge.textContent = 'مرحله ' + toPersianDigits(currentStep) + ' از ' + toPersianDigits(TOTAL_STEPS);

        const info = stepInfo[currentStep];
        if (stepTitle) stepTitle.textContent = info[0];
        if (stepDesc) stepDesc.textContent = info[1];

        if (prevBtn) prevBtn.disabled = (currentStep === 1);
        if (nextBtn) {
            nextBtn.innerHTML = (currentStep === TOTAL_STEPS)
                ? 'ثبت ارزیابی <i class="fa-solid fa-check"></i>'
                : 'مرحله بعد <i class="fa-solid fa-arrow-left"></i>';
        }
    }

    function toPersianDigits(num) {
        const map = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];
        return String(num).replace(/[0-9]/g, function (d) { return map[d]; });
    }

    function validateCurrentStep() {
        const activeStep = document.querySelector('.assess-step[data-step="' + currentStep + '"]');
        if (!activeStep) return true;
        
        const requiredInputs = activeStep.querySelectorAll('input:not([type=hidden]), select, textarea');

        for (const input of requiredInputs) {
            if (!input.checkValidity()) {
                input.style.borderColor = '#E24B4A';
                input.focus();
                input.reportValidity();
                return false;
            }
            input.style.borderColor = '';
        }

        return true;
    }

    if (prevBtn) {
        prevBtn.addEventListener('click', function () {
            if (currentStep > 1) {
                currentStep -= 1;
                renderStep();
            }
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener('click', function () {
            if (!validateCurrentStep()) return;

            if (currentStep < TOTAL_STEPS) {
                currentStep += 1;
                renderStep();
            } else if (form) {
                const level = form.querySelector('[name=level]');
                if (!level.value) { currentStep = 3; renderStep(); return; }
                form.submit();
            }
        });
    }

    // Toggle Buttons (تک‌انتخابی مانند جنسیت / محل تمرین)
    document.querySelectorAll('.assess-toggle').forEach(function (toggle) {
        const hiddenInputName = toggle.dataset.name;
        const hiddenInput = document.querySelector('input[name="' + hiddenInputName + '"]');

        toggle.querySelectorAll('.assess-toggle-btn').forEach(function (btn) {
            btn.addEventListener('click', function () {
                toggle.querySelectorAll('.assess-toggle-btn').forEach(function (b) {
                    b.classList.remove('active');
                });
                btn.classList.add('active');
                if (hiddenInput) hiddenInput.value = btn.dataset.value;
            });
        });
    });

    // Selection Cards (کارت‌های انتخابی مانند هدف، سطح و تحرک روزانه)
    document.querySelectorAll('.assess-goal-grid').forEach(function (grid) {
        const hiddenInputName = grid.dataset.name;
        const hiddenInput = document.querySelector('input[name="' + hiddenInputName + '"]');

        grid.querySelectorAll('.assess-goal-card').forEach(function (card) {
            card.addEventListener('click', function () {
                grid.querySelectorAll('.assess-goal-card').forEach(function (c) {
                    c.classList.remove('selected');
                    const dot = c.querySelector('.assess-radio-dot');
                    if (dot) dot.classList.remove('checked');
                    const badge = c.querySelector('.assess-check-badge');
                    if (badge) badge.remove();
                });

                card.classList.add('selected');
                const dot = card.querySelector('.assess-radio-dot');
                if (dot) dot.classList.add('checked');

                if (hiddenInput) hiddenInput.value = card.dataset.value;
            });
        });
    });

    document.querySelectorAll('.assess-toggle, .assess-goal-grid').forEach(function (group) {
        const hidden = form.querySelector('[name="' + group.dataset.name + '"]');
        if (!hidden) return;
        const value = hidden.value.toLowerCase();
        group.querySelectorAll('[data-value]').forEach(function (item) {
            const selected = item.dataset.value === value;
            item.classList.toggle('active', selected);
            item.classList.toggle('selected', selected);
        });
    });
    form.querySelectorAll('[name=equipment]').forEach(function (input) {
        input.addEventListener('change', function () {
            if (form.querySelector('[name=equipment]:checked')) {
                form.querySelector('[name=available_equipment]').value = 'custom';
            } else {
                form.querySelector('[name=available_equipment]').value = 'none';
            }
        });
    });
    const invalid = form.querySelector('.errorlist');
    if (invalid) {
        const step = invalid.closest('.assess-step');
        if (step) currentStep = Number(step.dataset.step);
    }
    renderStep();
});

/* =========================================================
   MYFIT INTERACTIVE PARTICLES
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const canvas = document.getElementById("assessmentParticles");
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    let width = 0;
    let height = 0;
    let particles = [];

    let pointer = {
        x: 0,
        y: 0,
        active: false,
        visible: false
    };

    const isMobile = window.innerWidth <= 700;
    const PARTICLE_COUNT = isMobile ? 120 : 280;

    function resizeCanvas() {
        const rect = canvas.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        width = rect.width;
        height = rect.height;

        canvas.width = width * dpr;
        canvas.height = height * dpr;

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function createParticle() {
        const centerX = width * 0.43;
        const centerY = height * 0.52;
        const angle = Math.random() * Math.PI * 2;
        const maxRadius = Math.min(width, height) * 0.32;

        let radius;
        const type = Math.random();

        if (type < 0.62) {
            radius = maxRadius * (.72 + Math.random() * .28);
        } else if (type < 0.88) {
            radius = maxRadius * (.38 + Math.random() * .32);
        } else {
            radius = Math.random() * maxRadius * .25;
        }

        const organic = 1 + Math.sin(angle * 3) * .07 + Math.cos(angle * 5) * .05;
        const xRadius = radius * organic;
        const yRadius = radius * .78 * organic;

        return {
            x: centerX + Math.cos(angle) * xRadius,
            y: centerY + Math.sin(angle) * yRadius,
            homeX: centerX + Math.cos(angle) * xRadius,
            homeY: centerY + Math.sin(angle) * yRadius,
            vx: 0,
            vy: 0,
            size: Math.random() < .82 ? Math.random() * 1.7 + .5 : Math.random() * 2.8 + 1.2,
            alpha: Math.random() * .48 + .30,
            phase: Math.random() * Math.PI * 2,
            speed: Math.random() * .012 + .004
        };
    }

    function initParticles() {
        particles = [];
        for (let i = 0; i < PARTICLE_COUNT; i++) {
            particles.push(createParticle());
        }
    }

    function updatePointer(event) {
        const rect = canvas.getBoundingClientRect();
        pointer.x = event.clientX - rect.left;
        pointer.y = event.clientY - rect.top;
        pointer.visible = true;
    }

    canvas.addEventListener("pointermove", updatePointer);
    canvas.addEventListener("pointerenter", function () { pointer.visible = true; });
    canvas.addEventListener("pointerleave", function () {
        pointer.visible = false;
        pointer.active = false;
    });
    canvas.addEventListener("pointerdown", function (event) {
        updatePointer(event);
        pointer.active = true;
        canvas.setPointerCapture(event.pointerId);
    });
    canvas.addEventListener("pointerup", function () { pointer.active = false; });

    function updateParticles(time) {
        const centerX = width * .48;
        const centerY = height * .53;

        particles.forEach(function (p) {
            p.phase += p.speed;
            const floatX = Math.cos(p.phase) * .35;
            const floatY = Math.sin(p.phase * 1.3) * .35;

            const homeForce = pointer.active ? .008 : .018;

            p.vx += (p.homeX + floatX - p.x) * homeForce;
            p.vy += (p.homeY + floatY - p.y) * homeForce;

            if (pointer.visible) {
                const dx = p.x - pointer.x;
                const dy = p.y - pointer.y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                const interactionRadius = pointer.active ? 150 : 95;

                if (distance < interactionRadius && distance > 0) {
                    const force = (1 - distance / interactionRadius);
                    const push = pointer.active ? force * .65 : force * .18;

                    p.vx += (dx / distance) * push;
                    p.vy += (dy / distance) * push;
                    p.size += force * .35;
                }
            }

            const breathing = Math.sin(time * .0015) * .0008;
            p.vx += (centerX - p.x) * breathing;
            p.vy += (centerY - p.y) * breathing;

            p.vx *= .94;
            p.vy *= .94;

            p.x += p.vx;
            p.y += p.vy;

            if (p.size > 2) {
                p.size *= .985;
            }
        });
    }

    function drawParticles(time) {
        ctx.clearRect(0, 0, width, height);

        const dark = document.documentElement.getAttribute("data-theme") !== "light";

        particles.forEach(function (p) {
            const pulse = Math.sin(time * .0015 + p.phase) * .25;
            let alpha = Math.max(.05, p.alpha + pulse);

            if (dark) {
                ctx.fillStyle = `rgba(155, 203, 85, ${alpha})`;
            } else {
                ctx.fillStyle = `rgba(63, 102, 34, ${Math.min(alpha * 1.45, .82)})`;
            }

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fill();
        });

        const centerX = width * .48;
        const centerY = height * .53;

        const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, 170);

        if (dark) {
            gradient.addColorStop(0, "rgba(155,203,85,.07)");
            gradient.addColorStop(1, "rgba(155,203,85,0)");
        } else {
            gradient.addColorStop(0, "rgba(123,174,63,.055)");
            gradient.addColorStop(1, "rgba(123,174,63,0)");
        }

        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(centerX, centerY, 170, 0, Math.PI * 2);
        ctx.fill();
    }

    function animate(time) {
        updateParticles(time);
        drawParticles(time);
        requestAnimationFrame(animate);
    }

    resizeCanvas();
    initParticles();
    requestAnimationFrame(animate);

    window.addEventListener("resize", function () {
        resizeCanvas();
        initParticles();
    });
});