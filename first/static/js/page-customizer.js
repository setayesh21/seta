document.addEventListener('DOMContentLoaded', function () {
    const iframe = document.getElementById('previewFrame');

    // ۱. المان‌های سایدبار
    const presetThemeSelect = document.getElementById('presetThemeSelect');
    const primaryColor = document.getElementById('primaryColor');
    const primaryColorHex = document.getElementById('primaryColorHex');
    const headerBg = document.getElementById('headerBg');
    const headerBgHex = document.getElementById('headerBgHex');
    const themeMode = document.getElementById('themeMode');
    const borderRadius = document.getElementById('borderRadius');

    // تایپوگرافی
    const fontFamily = document.getElementById('fontFamily');
    const baseFontSize = document.getElementById('baseFontSize');

    // حالت انتخاب و ویرایش المان
    const toggleInspectBtn = document.getElementById('toggleInspectBtn');
    const elementEditor = document.getElementById('elementEditor');
    const selectedTagName = document.getElementById('selectedTagName');
    const elementTextInput = document.getElementById('elementTextInput');
    const elementTextColor = document.getElementById('elementTextColor');
    const elementTextColorHex = document.getElementById('elementTextColorHex');
    const elementBgColor = document.getElementById('elementBgColor');
    const elementBgColorHex = document.getElementById('elementBgColorHex');
    const moveUpBtn = document.getElementById('moveUpBtn');
    const moveDownBtn = document.getElementById('moveDownBtn');

    // دکمه‌های ذخیره و لغو
    const saveBtn = document.getElementById('saveBtn');
    const resetBtn = document.getElementById('resetBtn');

    let isInspectMode = false;
    let selectedElement = null;
    let draggedElement = null;

    // تابع کمکی دسترسی به سند آی‌فریم
    function getIframeDoc() {
        return iframe.contentDocument || iframe.contentWindow.document;
    }

    // لود فونت Vazirmatn و بازیابی تنظیمات پس از بارگذاری آی‌فریم
    iframe.addEventListener('load', function () {
        initIframe();
    });

    if (iframe.contentDocument && iframe.contentDocument.readyState === 'complete') {
        initIframe();
    }

    function initIframe() {
        const iframeDoc = getIframeDoc();
        if (!iframeDoc) return;

        // لود فونت وزیرمتن در آی‌فریم
        if (!iframeDoc.getElementById('custom-font-link')) {
            const fontLink = iframeDoc.createElement('link');
            fontLink.id = 'custom-font-link';
            fontLink.rel = 'stylesheet';
            fontLink.href = 'https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css';
            iframeDoc.head.appendChild(fontLink);
        }

        loadSavedSettings();
    }

    // ==========================================
    // ۲. پوسته‌های آماده (Themes) - اعمال لایو و آنی
    // ==========================================
    const themePresets = {
        'default': { primaryColor: '#3699ff', headerBg: '#1e1e2d', themeMode: 'dark', borderRadius: '6px' },
        'emerald': { primaryColor: '#10b981', headerBg: '#0f172a', themeMode: 'dark', borderRadius: '8px' },
        'sunset': { primaryColor: '#f97316', headerBg: '#1c1917', themeMode: 'dark', borderRadius: '12px' },
        'minimal-light': { primaryColor: '#2563eb', headerBg: '#ffffff', themeMode: 'light', borderRadius: '4px' },
        'cyberpunk': { primaryColor: '#ec4899', headerBg: '#0d0221', themeMode: 'dark', borderRadius: '0px' }
    };

    if (presetThemeSelect) {
        presetThemeSelect.addEventListener('change', function () {
            const preset = themePresets[this.value];
            if (preset) {
                primaryColor.value = preset.primaryColor;
                headerBg.value = preset.headerBg;
                themeMode.value = preset.themeMode;
                borderRadius.value = preset.borderRadius;

                if (primaryColorHex) primaryColorHex.innerText = preset.primaryColor;
                if (headerBgHex) headerBgHex.innerText = preset.headerBg;

                applyGlobalStyles();
            }
        });
    }

    function applyGlobalStyles() {
        const iframeDoc = getIframeDoc();
        if (!iframeDoc || !iframeDoc.head) return;

        const color = primaryColor.value;
        const hBg = headerBg.value;
        const radius = borderRadius.value;
        const isDark = themeMode.value === 'dark';

        // ۱. تنظیم متغیرهای root در آی‌فریم
        iframeDoc.documentElement.style.setProperty('--primary-color', color);
        iframeDoc.documentElement.style.setProperty('--header-bg', hBg);
        iframeDoc.documentElement.style.setProperty('--btn-radius', radius);

        // ۲. تزریق مستقیم CSS برای اعمال اجباری روی دکمه‌ها، آیکون‌ها و بخش‌های سبز رنگ
        let dynamicStyle = iframeDoc.getElementById('dynamic-customizer-style');
        if (!dynamicStyle) {
            dynamicStyle = iframeDoc.createElement('style');
            dynamicStyle.id = 'dynamic-customizer-style';
            iframeDoc.head.appendChild(dynamicStyle);
        }

        dynamicStyle.innerHTML = `
            :root {
                --primary-color: ${color} !important;
                --header-bg: ${hBg} !important;
                --btn-radius: ${radius} !important;
            }
            
            /* تغییر شعاع انحنای تمام دکمه‌ها و هدر */
            button, .btn, [class*="btn-"], a.btn, .hero-btn, header, .site-header {
                border-radius: ${radius} !important;
            }

            /* اعمال رنگ اصلی پوسته روی دکمه‌ها، آیکون‌ها و باکس‌ها */
            button, 
            .btn, 
            [class*="btn-"], 
            a.btn, 
            .hero-btn, 
            .btn-primary, 
            [class*="bg-primary"],
            .feature-icon, 
            .icon-wrapper,
            .service-card .icon {
                background-color: ${color} !important;
                border-color: ${color} !important;
            }

            /* تغییر رنگ پس‌زمینه هدر */
            header, navbar, .main-header, .header-wrapper, [class*="header-"] {
                background-color: ${hBg} !important;
            }

            /* تغییر رنگ متن‌های اصلی و لینک‌ها */
            .text-primary, a:not(.btn) {
                color: ${color} !important;
            }
        `;

        // اعمال مستقیم روی دکمه‌ها برای شکستن inline styleهای سبز قبلی
        iframeDoc.querySelectorAll('button, .btn, a.btn, .hero-btn').forEach(el => {
            el.style.backgroundColor = color;
            el.style.borderColor = color;
        });

        // ۳. اعمال حالت تاریک / روشن
        if (isDark) {
            iframeDoc.body.classList.add('dark-mode');
            iframeDoc.body.classList.remove('light-mode');
        } else {
            iframeDoc.body.classList.add('light-mode');
            iframeDoc.body.classList.remove('dark-mode');
        }
    }

    [primaryColor, headerBg, themeMode, borderRadius].forEach(el => {
        if (el) {
            el.addEventListener('input', () => {
                if (primaryColorHex) primaryColorHex.innerText = primaryColor.value;
                if (headerBgHex) headerBgHex.innerText = headerBg.value;
                applyGlobalStyles();
            });
            el.addEventListener('change', applyGlobalStyles);
        }
    });

    // ==========================================
    // ۳. حالت انتخاب المان و ویرایش بصری
    // ==========================================
    if (toggleInspectBtn) {
        toggleInspectBtn.addEventListener('click', function () {
            isInspectMode = !isInspectMode;
            const iframeDoc = getIframeDoc();
            if (!iframeDoc) return;

            if (isInspectMode) {
                toggleInspectBtn.style.background = '#3699ff';
                toggleInspectBtn.style.color = '#fff';
                toggleInspectBtn.innerHTML = '<i class="fa-solid fa-check"></i> حالت انتخاب فعال است';
                enableEditing(iframeDoc);
            } else {
                toggleInspectBtn.style.background = '#2b2b40';
                toggleInspectBtn.style.color = '#a2a3b7';
                toggleInspectBtn.innerHTML = '<i class="fa-solid fa-arrow-pointer"></i> فعال‌سازی حالت انتخاب المان';
                disableEditing(iframeDoc);
                if (elementEditor) elementEditor.style.display = 'none';
            }
        });
    }

    // ==========================================
    // اصلاح‌شده: حالت انتخاب و جابه‌جایی هوشمند المان‌ها
    // ==========================================

    function enableEditing(iframeDoc) {
        let style = iframeDoc.getElementById('edit-mode-style');
        if (!style) {
            style = iframeDoc.createElement('style');
            style.id = 'edit-mode-style';
            style.innerHTML = `
                .hover-outline { outline: 2px dashed #3699ff !important; cursor: move !important; }
                .customizer-selected { outline: 3px solid #1bc5bd !important; }
            `;
            iframeDoc.head.appendChild(style);
        }

        // انتخاب هم المان‌های متنی و هم بلوک‌های اصلی (باکس‌ها، کارت‌ها و ستون‌ها)
        const elements = iframeDoc.body.querySelectorAll('h1, h2, h3, h4, h5, h6, p, a, span, button, img, .card, section, li, [class*="col-"]');
        elements.forEach(el => {
            el.addEventListener('mouseover', handleMouseOver);
            el.addEventListener('mouseout', handleMouseOut);
            el.addEventListener('click', handleElementClick);

            el.setAttribute('draggable', 'true');
            el.addEventListener('dragstart', handleDragStart);
            el.addEventListener('dragover', handleDragOver);
            el.addEventListener('drop', handleDrop);
        });
    }

    // تابع کمکی برای یافتن کارت یا بلوک اصلی المان
    function getMoveableTarget(el) {
        if (!el) return null;
        // اگر المان خودش بخش، کارت یا ستون است همان را برمی‌گرداند، در غیر این صورت نزدیک‌ترین کانتینر آن را پیدا می‌کند
        return el.closest('.card, section, [class*="col-"], li, tr') || el;
    }

    // ۴.۶ جابه‌جایی دقیق با دکمه‌های بالا و پایین (مستقیم یا کانتینر اصلی)
    if (moveUpBtn) {
        moveUpBtn.addEventListener('click', function () {
            if (!selectedElement) return;
            // تلاش برای جابه‌جا کردن خود المان یا بلوک والد آن
            const target = selectedElement.previousElementSibling ? selectedElement : getMoveableTarget(selectedElement);
            if (target && target.previousElementSibling) {
                target.parentNode.insertBefore(target, target.previousElementSibling);
            }
        });
    }

    if (moveDownBtn) {
        moveDownBtn.addEventListener('click', function () {
            if (!selectedElement) return;
            const target = selectedElement.nextElementSibling ? selectedElement : getMoveableTarget(selectedElement);
            if (target && target.nextElementSibling) {
                target.parentNode.insertBefore(target.nextElementSibling, target);
            }
        });
    }

    // ۴.۷ جابه‌جایی هوشمند با Drag & Drop
    function handleDragStart(e) {
        if (!isInspectMode) return;
        e.stopPropagation();
        // جابه‌جایی بلوک اصلی هنگام کشیدن المان‌های داخلی
        draggedElement = getMoveableTarget(this);
        e.dataTransfer.effectAllowed = 'move';
    }

    function handleDragOver(e) {
        if (!isInspectMode) return;
        e.preventDefault();
        e.dataTransfer.dropEffect = 'move';
    }

    function handleDrop(e) {
        if (!isInspectMode) return;
        e.preventDefault();
        e.stopPropagation();

        if (!draggedElement) return;

        const dropTarget = getMoveableTarget(this);

        if (dropTarget && draggedElement !== dropTarget && draggedElement.parentNode === dropTarget.parentNode) {
            const children = Array.from(dropTarget.parentNode.children);
            const draggedIdx = children.indexOf(draggedElement);
            const targetIdx = children.indexOf(dropTarget);

            if (draggedIdx < targetIdx) {
                dropTarget.parentNode.insertBefore(draggedElement, dropTarget.nextSibling);
            } else {
                dropTarget.parentNode.insertBefore(draggedElement, dropTarget);
            }
        }
    }

    function disableEditing(iframeDoc) {
        const elements = iframeDoc.body.querySelectorAll('*');
        elements.forEach(el => {
            el.contentEditable = "false";
            el.removeAttribute('draggable');
            el.classList.remove('hover-outline', 'customizer-selected');
            el.removeEventListener('mouseover', handleMouseOver);
            el.removeEventListener('mouseout', handleMouseOut);
            el.removeEventListener('click', handleElementClick);
            el.removeEventListener('dragstart', handleDragStart);
            el.removeEventListener('dragover', handleDragOver);
            el.removeEventListener('drop', handleDrop);
        });

        const style = iframeDoc.getElementById('edit-mode-style');
        if (style) style.remove();
    }

    function handleMouseOver(e) {
        if (!isInspectMode) return;
        e.stopPropagation();
        this.classList.add('hover-outline');
    }

    function handleMouseOut(e) {
        if (!isInspectMode) return;
        this.classList.remove('hover-outline');
    }

    function handleElementClick(e) {
        if (!isInspectMode) return;
        e.preventDefault();
        e.stopPropagation();

        const iframeDoc = getIframeDoc();

        iframeDoc.querySelectorAll('.customizer-selected').forEach(el => el.classList.remove('customizer-selected'));

        selectedElement = this;
        selectedElement.classList.remove('hover-outline');
        selectedElement.classList.add('customizer-selected');
        selectedElement.contentEditable = "true";

        if (elementEditor) {
            elementEditor.style.display = 'block';
            selectedTagName.innerText = selectedElement.tagName.toLowerCase() + (selectedElement.id ? '#' + selectedElement.id : '');

            elementTextInput.value = selectedElement.innerText || '';

            const computedStyle = window.getComputedStyle(selectedElement);
            elementTextColor.value = rgbToHex(computedStyle.color);
            elementBgColor.value = rgbToHex(computedStyle.backgroundColor);

            if (elementTextColorHex) elementTextColorHex.innerText = elementTextColor.value;
            if (elementBgColorHex) elementBgColorHex.innerText = elementBgColor.value;

            if (fontFamily) fontFamily.value = computedStyle.fontFamily.replace(/"/g, '');
            if (baseFontSize) baseFontSize.value = parseInt(computedStyle.fontSize) || 16;
        }
    }

    // ==========================================
    // ۴. اعمال تغییرات روی المان انتخابی
    // ==========================================

    // ۴.۱ تغییر متن
    if (elementTextInput) {
        elementTextInput.addEventListener('input', function () {
            if (selectedElement) selectedElement.innerText = this.value;
        });
    }

    // ۴.۲ تغییر رنگ متن المان انتخابی
    if (elementTextColor) {
        elementTextColor.addEventListener('input', function () {
            if (selectedElement) {
                selectedElement.style.color = this.value;
                if (elementTextColorHex) elementTextColorHex.innerText = this.value;
            }
        });
    }

    // ۴.۳ تغییر رنگ پس‌زمینه المان انتخابی
    if (elementBgColor) {
        elementBgColor.addEventListener('input', function () {
            if (selectedElement) {
                selectedElement.style.backgroundColor = this.value;
                if (elementBgColorHex) elementBgColorHex.innerText = this.value;
            }
        });
    }

    // ۴.۴ تغییر فونت فقط برای المان انتخابی
    if (fontFamily) {
        fontFamily.addEventListener('change', function () {
            if (selectedElement) {
                selectedElement.style.fontFamily = this.value;
            } else {
                const iframeDoc = getIframeDoc();
                if (iframeDoc) iframeDoc.body.style.fontFamily = this.value;
            }
        });
    }

    // ۴.۵ تغییر اندازه فونت فقط برای المان انتخابی
    if (baseFontSize) {
        baseFontSize.addEventListener('input', function () {
            if (selectedElement) {
                selectedElement.style.fontSize = this.value + 'px';
            } else {
                const iframeDoc = getIframeDoc();
                if (iframeDoc) iframeDoc.body.style.fontSize = this.value + 'px';
            }
        });
    }

    // ۴.۶ جابه‌جایی دقیق با دکمه‌های بالا و پایین
    if (moveUpBtn) {
        moveUpBtn.addEventListener('click', function () {
            if (selectedElement && selectedElement.previousElementSibling) {
                selectedElement.parentNode.insertBefore(selectedElement, selectedElement.previousElementSibling);
            }
        });
    }

    if (moveDownBtn) {
        moveDownBtn.addEventListener('click', function () {
            if (selectedElement && selectedElement.nextElementSibling) {
                selectedElement.parentNode.insertBefore(selectedElement.nextElementSibling, selectedElement);
            }
        });
    }

    // ۴.۷ جابه‌جایی با Drag & Drop موس
    function handleDragStart(e) {
        if (!isInspectMode) return;
        draggedElement = this;
        e.dataTransfer.effectAllowed = 'move';
    }

    function handleDragOver(e) {
        if (!isInspectMode) return;
        e.preventDefault();
        e.dataTransfer.dropEffect = 'move';
    }

    function handleDrop(e) {
        if (!isInspectMode) return;
        e.preventDefault();
        e.stopPropagation();

        if (draggedElement && draggedElement !== this && draggedElement.parentNode === this.parentNode) {
            const children = Array.from(this.parentNode.children);
            const draggedIdx = children.indexOf(draggedElement);
            const targetIdx = children.indexOf(this);

            if (draggedIdx < targetIdx) {
                this.parentNode.insertBefore(draggedElement, this.nextSibling);
            } else {
                this.parentNode.insertBefore(draggedElement, this);
            }
        }
    }

    // ==========================================
    // ۵. ذخیره واقعی و لغو تغییرات
    // ==========================================
    if (saveBtn) {
        saveBtn.addEventListener('click', function () {
            const iframeDoc = getIframeDoc();
            if (!iframeDoc) return;

            // کلون کدهای HTML و پاکسازی کلاس‌ها و اتریبیوت‌های ویرایشگر قبل از ذخیره
            const cleanBody = iframeDoc.body.cloneNode(true);
            cleanBody.querySelectorAll('*').forEach(el => {
                el.classList.remove('customizer-selected', 'hover-outline');
                el.removeAttribute('contenteditable');
                el.removeAttribute('draggable');
            });

            // حذف کدهای استایل ویرایشگر
            const editStyle = cleanBody.querySelector('#edit-mode-style');
            if (editStyle) editStyle.remove();

            const customizerData = {
                preset: presetThemeSelect ? presetThemeSelect.value : 'custom',
                primaryColor: primaryColor.value,
                headerBg: headerBg.value,
                themeMode: themeMode.value,
                borderRadius: borderRadius.value,
                htmlContent: cleanBody.innerHTML
            };

            localStorage.setItem('site_customizer_settings', JSON.stringify(customizerData));
            alert('تغییرات با موفقیت ذخیره شدند!');
        });
    }

    if (resetBtn) {
        resetBtn.addEventListener('click', function () {
            if (confirm('آیا مطمئن هستید؟ تمام تغییرات پاک شده و صفحه بازنشانی می‌شود.')) {
                localStorage.removeItem('site_customizer_settings');
                iframe.contentWindow.location.reload();
            }
        });
    }

    function loadSavedSettings() {
        const savedData = localStorage.getItem('site_customizer_settings');
        if (!savedData) return;

        const data = JSON.parse(savedData);
        const iframeDoc = getIframeDoc();

        if (data.preset && presetThemeSelect) presetThemeSelect.value = data.preset;
        if (data.primaryColor) primaryColor.value = data.primaryColor;
        if (data.headerBg) headerBg.value = data.headerBg;
        if (data.themeMode) themeMode.value = data.themeMode;
        if (data.borderRadius) borderRadius.value = data.borderRadius;

        if (data.htmlContent && iframeDoc) {
            iframeDoc.body.innerHTML = data.htmlContent;
        }

        applyGlobalStyles();
    }

    function rgbToHex(rgb) {
        if (!rgb || rgb === 'transparent' || rgb.includes('rgba(0, 0, 0, 0)')) return '#ffffff';
        const rgbValues = rgb.match(/\d+/g);
        if (!rgbValues) return '#ffffff';
        return "#" + ((1 << 24) + (parseInt(rgbValues[0]) << 16) + (parseInt(rgbValues[1]) << 8) + parseInt(rgbValues[2])).toString(16).slice(1);
    }
});