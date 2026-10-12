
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

    if (!form) return;

    const stepInfo = {
        1: ['اطلاعات پایه', 'لطفاً اطلاعات اولیه خود را وارد کنید.'],
        2: ['هدف اصلی', 'هدف تمرینی و ورزشی خود را انتخاب کن.'],
        3: ['سطح فعلی', 'سطح فعلی تمرینی خودت رو مشخص کن.'],
        4: ['سابقه تمرینی', 'سابقه و تعداد جلسات هفتگی رو بگو.'],
        5: ['شرایط تمرین', 'محل، تجهیزات و زمان تمرینت رو مشخص کن.'],
        6: ['محدودیت‌ها', 'اگه آسیب‌دیدگی یا محدودیتی داری بگو.'],
        7: ['سبک زندگی', 'فعالیت روزانه، خواب و استرس رو بگو.'],
        8: ['نتیجه ارزیابی', 'ارزیابیت آماده‌ست.']
    };

    function toPersianDigits(num) {
        const map = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];

        return String(num).replace(/[0-9]/g, function (digit) {
            return map[digit];
        });
    }

    // نمایش مرحله و به‌روزرسانی نوار پیشرفت
    function renderStep(shouldScroll = false) {

        steps.forEach(function (step) {
            step.style.display =
                Number(step.dataset.step) === currentStep ? 'block' : 'none';
        });

        dots.forEach(function (dot) {
            const number = Number(dot.dataset.step);

            dot.classList.toggle('current', number === currentStep);
            dot.classList.toggle('done', number < currentStep);
        });

        lines.forEach(function (line, index) {
            line.classList.toggle('done', index + 1 < currentStep);
        });

        const percent = (currentStep / TOTAL_STEPS) * 100;

        if (ring) {
            ring.style.setProperty('--percent', percent);
        }

        if (ringLabel) {
            ringLabel.innerHTML =
                currentStep + '<small>/' + TOTAL_STEPS + '</small>';
        }

        if (stepBadge) {
            stepBadge.textContent =
                'مرحله ' +
                toPersianDigits(currentStep) +
                ' از ' +
                toPersianDigits(TOTAL_STEPS);
        }

        const info = stepInfo[currentStep];

        if (info) {
            if (stepTitle) stepTitle.textContent = info[0];
            if (stepDesc) stepDesc.textContent = info[1];
        }

        if (prevBtn) {
            prevBtn.disabled = currentStep === 1;
        }

        if (nextBtn) {
            nextBtn.innerHTML = currentStep === TOTAL_STEPS
                ? 'ثبت ارزیابی <i class="fa-solid fa-check"></i>'
                : 'مرحله بعد <i class="fa-solid fa-arrow-left"></i>';
        }

        // با تغییر مرحله، ابتدای فرم نمایش داده شود.
        if (shouldScroll) {
            requestAnimationFrame(function () {
                const card = document.querySelector('.assess-card');

                if (!card) return;

                const header = document.querySelector(
                    'header, .navbar, .site-header, .main-header'
                );

                const headerHeight = header
                    ? Math.min(header.getBoundingClientRect().height, 140)
                    : 0;

                const top =
                    card.getBoundingClientRect().top +
                    window.scrollY -
                    headerHeight -
                    16;

                window.scrollTo({
                    top: Math.max(0, top),
                    behavior: 'smooth'
                });
            });
        }
    }

    // اعتبارسنجی فیلدهای مرحله فعلی
    function validateCurrentStep() {

        const activeStep = document.querySelector(
            '.assess-step[data-step="' + currentStep + '"]'
        );

        if (!activeStep) return true;

        const requiredInputs = activeStep.querySelectorAll(
            'input:not([type="hidden"]), select, textarea'
        );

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

    // دکمه مرحله قبل
    if (prevBtn) {
        prevBtn.addEventListener('click', function () {

            if (currentStep > 1) {
                currentStep--;
                renderStep(true);
            }

        });
    }

    // دکمه مرحله بعد
    if (nextBtn) {
        nextBtn.addEventListener('click', function () {

            if (!validateCurrentStep()) return;

            if (currentStep < TOTAL_STEPS) {
                currentStep++;
                renderStep(true);
                return;
            }

            const level = form.querySelector('[name="level"]');

            if (level && !level.value) {
                currentStep = 3;
                renderStep(true);
                return;
            }

            form.submit();
        });
    }

    // دکمه‌های انتخابی مانند جنسیت و محل تمرین
    document.querySelectorAll('.assess-toggle').forEach(function (toggle) {

        const name = toggle.dataset.name;

        const hiddenInput = form.querySelector(
            'input[name="' + name + '"]'
        );

        toggle.querySelectorAll('.assess-toggle-btn').forEach(function (btn) {

            btn.addEventListener('click', function () {

                toggle.querySelectorAll('.assess-toggle-btn').forEach(
                    function (item) {
                        item.classList.remove('active');
                    }
                );

                btn.classList.add('active');

                if (hiddenInput) {
                    hiddenInput.value = btn.dataset.value;
                }

            });

        });

    });

    // کارت‌های انتخابی مانند هدف، سطح و تحرک روزانه
    document.querySelectorAll('.assess-goal-grid').forEach(function (grid) {

        const name = grid.dataset.name;

        const hiddenInput = form.querySelector(
            'input[name="' + name + '"]'
        );

        grid.querySelectorAll('.assess-goal-card').forEach(function (card) {

            card.addEventListener('click', function () {

                grid.querySelectorAll('.assess-goal-card').forEach(
                    function (item) {

                        item.classList.remove('selected');

                        const dot = item.querySelector('.assess-radio-dot');

                        if (dot) {
                            dot.classList.remove('checked');
                        }

                        const badge = item.querySelector(
                            '.assess-check-badge'
                        );

                        if (badge) {
                            badge.remove();
                        }

                    }
                );

                card.classList.add('selected');

                const dot = card.querySelector('.assess-radio-dot');

                if (dot) {
                    dot.classList.add('checked');
                }

                if (hiddenInput) {
                    hiddenInput.value = card.dataset.value;
                }

            });

        });

    });

    // بازگردانی وضعیت انتخاب‌ها
    document.querySelectorAll(
        '.assess-toggle, .assess-goal-grid'
    ).forEach(function (group) {

        const name = group.dataset.name;

        const hiddenInput = form.querySelector(
            '[name="' + name + '"]'
        );

        if (!hiddenInput) return;

        const selectedValue = hiddenInput.value.toLowerCase();

        group.querySelectorAll('[data-value]').forEach(function (item) {

            const selected = item.dataset.value === selectedValue;

            item.classList.toggle('active', selected);
            item.classList.toggle('selected', selected);

        });

    });

    // همگام‌سازی تجهیزات سفارشی با نوع تجهیزات
    form.querySelectorAll('[name="equipment"]').forEach(function (input) {

        input.addEventListener('change', function () {

            const selectedEquipment = form.querySelector(
                '[name="equipment"]:checked'
            );

            const equipmentType = form.querySelector(
                '[name="available_equipment"]'
            );

            if (equipmentType) {
                equipmentType.value = selectedEquipment ? 'custom' : 'none';
            }

        });

    });

    // نمایش مرحله دارای خطا پس از بازگشت از بک‌اند
    const invalid = form.querySelector('.errorlist');

    if (invalid) {

        const step = invalid.closest('.assess-step');

        if (step) {
            currentStep = Number(step.dataset.step);
        }

    }

    renderStep();

});


// =========================================================
// MYFIT INTERACTIVE PARTICLES
// =========================================================

document.addEventListener('DOMContentLoaded', function () {

    const canvas = document.getElementById('assessmentParticles');

    if (!canvas) return;

    const ctx = canvas.getContext('2d');

    let width = 0;
    let height = 0;
    let particles = [];

    const pointer = {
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
            radius = maxRadius * (0.72 + Math.random() * 0.28);
        } else if (type < 0.88) {
            radius = maxRadius * (0.38 + Math.random() * 0.32);
        } else {
            radius = Math.random() * maxRadius * 0.25;
        }

        const organic =
            1 +
            Math.sin(angle * 3) * 0.07 +
            Math.cos(angle * 5) * 0.05;

        const xRadius = radius * organic;
        const yRadius = radius * 0.78 * organic;

        const x = centerX + Math.cos(angle) * xRadius;
        const y = centerY + Math.sin(angle) * yRadius;

        return {
            x: x,
            y: y,
            homeX: x,
            homeY: y,
            vx: 0,
            vy: 0,
            size: Math.random() < 0.82
                ? Math.random() * 1.7 + 0.5
                : Math.random() * 2.8 + 1.2,
            alpha: Math.random() * 0.48 + 0.30,
            phase: Math.random() * Math.PI * 2,
            speed: Math.random() * 0.012 + 0.004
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

    canvas.addEventListener('pointermove', updatePointer);

    canvas.addEventListener('pointerenter', function () {
        pointer.visible = true;
    });

    canvas.addEventListener('pointerleave', function () {
        pointer.visible = false;
        pointer.active = false;
    });

    canvas.addEventListener('pointerdown', function (event) {
        updatePointer(event);
        pointer.active = true;
        canvas.setPointerCapture(event.pointerId);
    });

    canvas.addEventListener('pointerup', function () {
        pointer.active = false;
    });

    function updateParticles(time) {

        const centerX = width * 0.48;
        const centerY = height * 0.53;

        particles.forEach(function (particle) {

            particle.phase += particle.speed;

            const floatX = Math.cos(particle.phase) * 0.35;
            const floatY = Math.sin(particle.phase * 1.3) * 0.35;

            const homeForce = pointer.active ? 0.008 : 0.018;

            particle.vx +=
                (particle.homeX + floatX - particle.x) * homeForce;

            particle.vy +=
                (particle.homeY + floatY - particle.y) * homeForce;

            if (pointer.visible) {

                const dx = particle.x - pointer.x;
                const dy = particle.y - pointer.y;

                const distance = Math.sqrt(dx * dx + dy * dy);

                const interactionRadius = pointer.active ? 150 : 95;

                if (distance < interactionRadius && distance > 0) {

                    const force = 1 - distance / interactionRadius;
                    const push = pointer.active
                        ? force * 0.65
                        : force * 0.18;

                    particle.vx += (dx / distance) * push;
                    particle.vy += (dy / distance) * push;

                    particle.size += force * 0.35;
                }

            }

            const breathing = Math.sin(time * 0.0015) * 0.0008;

            particle.vx += (centerX - particle.x) * breathing;
            particle.vy += (centerY - particle.y) * breathing;

            particle.vx *= 0.94;
            particle.vy *= 0.94;

            particle.x += particle.vx;
            particle.y += particle.vy;

            if (particle.size > 2) {
                particle.size *= 0.985;
            }

        });

    }

    function drawParticles(time) {

        ctx.clearRect(0, 0, width, height);

        const dark =
            document.documentElement.getAttribute('data-theme') !== 'light';

        particles.forEach(function (particle) {

            const pulse = Math.sin(
                time * 0.0015 + particle.phase
            ) * 0.25;

            const alpha = Math.max(
                0.05,
                particle.alpha + pulse
            );

            if (dark) {
                ctx.fillStyle =
                    `rgba(155, 203, 85, ${alpha})`;
            } else {
                ctx.fillStyle =
                    `rgba(63, 102, 34, ${Math.min(alpha * 1.45, 0.82)})`;
            }

            ctx.beginPath();

            ctx.arc(
                particle.x,
                particle.y,
                particle.size,
                0,
                Math.PI * 2
            );

            ctx.fill();

        });

        const centerX = width * 0.48;
        const centerY = height * 0.53;

        const gradient = ctx.createRadialGradient(
            centerX,
            centerY,
            0,
            centerX,
            centerY,
            170
        );

        if (dark) {
            gradient.addColorStop(0, 'rgba(155,203,85,.07)');
            gradient.addColorStop(1, 'rgba(155,203,85,0)');
        } else {
            gradient.addColorStop(0, 'rgba(123,174,63,.055)');
            gradient.addColorStop(1, 'rgba(123,174,63,0)');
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

    window.addEventListener('resize', function () {
        resizeCanvas();
        initParticles();
    });

});

/* =========================================================
   MYFIT: STEP 5 EQUIPMENT + STEP 6 INJURY RESTRICTIONS
   A single initializer. Keeps original Django input names/values.
   ========================================================= */

document.addEventListener('DOMContentLoaded', function () {

    const form = document.getElementById('assessForm');
    if (!form) return;

    const step5 = form.querySelector('.assess-step[data-step="5"]');
    const step6 = form.querySelector('.assess-step[data-step="6"]');

    const getField = name => form.querySelector(`[name="${name}"]`);

    // ساخت منوی کشویی چندانتخابی برای چک‌باکس‌های Django
    function makeMultiSelect(fieldset, labelText, placeholder) {

        if (!fieldset || fieldset.dataset.dropdownEnhanced === 'true') {
            return fieldset ? fieldset._myfitDropdown || null : null;
        }

        const checkboxes = Array.from(
            fieldset.querySelectorAll('input[type="checkbox"]')
        );

        if (!checkboxes.length) {
            console.error(
                'MyFit: No checkboxes found in fieldset:',
                fieldset
            );
            return null;
        }

        fieldset.dataset.dropdownEnhanced = 'true';
        fieldset.classList.add('assess-multiselect-fieldset');

        const legend = fieldset.querySelector('legend');
        if (legend && labelText) {
            legend.textContent = labelText;
        }

        const trigger = document.createElement('button');
        trigger.type = 'button';
        trigger.className = 'assess-multiselect-trigger';
        trigger.setAttribute('aria-expanded', 'false');

        const value = document.createElement('span');
        value.className = 'assess-multiselect-value';
        value.textContent = placeholder;

        const arrow = document.createElement('span');
        arrow.className = 'assess-multiselect-arrow';
        arrow.setAttribute('aria-hidden', 'true');
        arrow.textContent = '⌄';

        trigger.append(value, arrow);

        const menu = document.createElement('div');
        menu.className = 'assess-multiselect-menu';
        menu.hidden = true;

        const wrapper = document.createElement('div');
        wrapper.className = 'assess-multiselect';
        wrapper.append(trigger, menu);

        // انتقال تمام گزینه‌های چک‌باکسی، بدون مخفی‌کردن کل fieldset
        const roots = new Set();

        checkboxes.forEach(input => {

            let root = input;

            while (
                root.parentElement &&
                root.parentElement !== fieldset
            ) {
                root = root.parentElement;
            }

            if (root.parentElement === fieldset) {
                roots.add(root);
            }

        });

        if (legend) {
            legend.insertAdjacentElement('afterend', wrapper);
        } else {
            fieldset.prepend(wrapper);
        }

        roots.forEach(root => {
            menu.appendChild(root);
        });

        function refresh() {

            const checked = Array.from(
                menu.querySelectorAll(
                    'input[type="checkbox"]:checked'
                )
            );

            const labels = checked.map(input => {

                let label = input.closest('label');

                if (!label && input.id) {
                    try {
                        label = menu.querySelector(
                            `label[for="${CSS.escape(input.id)}"]`
                        );
                    } catch (error) {
                        label = null;
                    }
                }

                return (
                    label
                        ? label.textContent
                        : input.value
                ).trim();

            }).filter(Boolean);

            value.textContent = labels.length
                ? labels.join('، ')
                : placeholder;

            trigger.classList.toggle(
                'has-selection',
                labels.length > 0
            );

            return checked.length;
        }

        function close() {
            menu.hidden = true;

            trigger.setAttribute('aria-expanded', 'false');
            wrapper.classList.remove('is-open');
        }

        trigger.addEventListener('click', function () {

            const opening = menu.hidden;

            menu.hidden = !opening;

            trigger.setAttribute(
                'aria-expanded',
                String(opening)
            );

            wrapper.classList.toggle('is-open', opening);

        });

        menu.addEventListener('change', function () {

            const count = refresh();

            if (typeof dropdown.onChange === 'function') {
                dropdown.onChange(count);
            }

        });

        document.addEventListener('click', function (event) {
            if (!wrapper.contains(event.target)) {
                close();
            }
        });

        trigger.addEventListener('keydown', function (event) {

            if (event.key === 'Escape') {
                close();
                trigger.focus();
            }

        });

        const dropdown = {
            fieldset,
            wrapper,
            menu,
            refresh,
            close,
            onChange: null,

            clear: function () {

                menu.querySelectorAll(
                    'input[type="checkbox"]'
                ).forEach(input => {
                    input.checked = false;
                });

                refresh();
                close();
            }
        };

        fieldset._myfitDropdown = dropdown;
        refresh();

        return dropdown;
    }

    /* =====================================================
       STEP 5 — تجهیزات فقط زمانی که محل تمرین خانه است
       ===================================================== */

    if (step5) {

        const locationInput = getField('training_location');
        const equipmentType = getField('available_equipment');

        const equipmentFieldset = step5.querySelector(
            'fieldset.assess-choices'
        );

        const oldEquipmentGrid = step5.querySelector(
            '.assess-goal-grid[data-name="available_equipment"]'
        );

        const oldEquipmentLabel = oldEquipmentGrid &&
            oldEquipmentGrid.previousElementSibling &&
            oldEquipmentGrid.previousElementSibling.matches('label')
            ? oldEquipmentGrid.previousElementSibling
            : null;

        // کارت‌های قدیمی تجهیزات حذف بصری می‌شوند.
        if (oldEquipmentGrid) {
            oldEquipmentGrid.hidden = true;
        }

        if (oldEquipmentLabel) {
            oldEquipmentLabel.hidden = true;
        }

        const equipmentDropdown = makeMultiSelect(
            equipmentFieldset,
            'وسایل دقیق در دسترس (همه موارد لازم)',
            'وسایل موردنیاز خانه را انتخاب کن...'
        );

        function syncEquipment() {

            const location = String(
                locationInput ? locationInput.value : 'gym'
            ).trim().toLowerCase();

            const isHome = location === 'home';

            // نمایش منوی تجهیزات فقط در حالت خانه
            if (equipmentFieldset) {
                equipmentFieldset.hidden = !isHome;
            }

            if (oldEquipmentGrid) {
                oldEquipmentGrid.hidden = true;
            }

            if (oldEquipmentLabel) {
                oldEquipmentLabel.hidden = true;
            }

            if (!isHome) {

                if (equipmentDropdown) {
                    equipmentDropdown.clear();
                }

                if (equipmentType) {
                    equipmentType.value = 'full_gym';
                }

            } else if (equipmentType) {

                equipmentType.value =
                    equipmentDropdown &&
                    equipmentDropdown.refresh() > 0
                        ? 'custom'
                        : 'none';

            }
        }

        if (equipmentDropdown) {
            equipmentDropdown.onChange = function (count) {

                if (equipmentType) {
                    equipmentType.value = count > 0
                        ? 'custom'
                        : 'none';
                }

            };
        }

        const locationToggle = step5.querySelector(
            '.assess-toggle[data-name="training_location"]'
        );

        if (locationToggle) {

            locationToggle.addEventListener('click', function (event) {

                if (event.target.closest('.assess-toggle-btn')) {
                    // ابتدا handler اصلی مقدار فیلد را به‌روز می‌کند.
                    window.setTimeout(syncEquipment, 0);
                }

            });

        }

        syncEquipment();
    }

    /* =====================================================
       STEP 6 — توضیحات و محدودیت‌ها فقط در حالت «دارم»
       ===================================================== */

    if (step6) {

        const injuryInput = getField('has_injury');

        const restrictionsFieldset = step6.querySelector(
            'fieldset.assess-choices'
        );

        const detailsCard = restrictionsFieldset
            ? restrictionsFieldset.closest('.assess-input-card')
            : null;

        const restrictionsDropdown = makeMultiSelect(
            restrictionsFieldset,
            'محدودیت‌ها',
            'محدودیت‌های جسمی را انتخاب کن...'
        );

        function syncInjury() {

            const answer = String(
                injuryInput ? injuryInput.value : 'false'
            ).trim().toLowerCase();

            const hasInjury = [
                'true',
                '1',
                'yes'
            ].includes(answer);

            if (detailsCard) {
                detailsCard.hidden = !hasInjury;
            }

            if (!hasInjury && detailsCard) {

                const description = detailsCard.querySelector(
                    '[name="injury_description"]'
                );

                if (description) {
                    description.value = '';
                }

                if (restrictionsDropdown) {
                    restrictionsDropdown.clear();
                }
            }
        }

        const injuryToggle = step6.querySelector(
            '.assess-toggle[data-name="has_injury"]'
        );

        if (injuryToggle) {

            injuryToggle.addEventListener('click', function (event) {

                if (event.target.closest('.assess-toggle-btn')) {
                    window.setTimeout(syncInjury, 0);
                }

            });

        }

        syncInjury();
    }

});
