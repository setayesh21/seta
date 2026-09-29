document.addEventListener('DOMContentLoaded', function () {
    var iframe = document.getElementById('previewFrame');
    var settingsUrl = document.body.dataset.settingsUrl || '/customizer/settings/';
    var csrfInput = document.querySelector('#customizerCsrfForm input[name="csrfmiddlewaretoken"]');

    var presetThemeSelect = document.getElementById('presetThemeSelect');
    var primaryColor = document.getElementById('primaryColor');
    var primaryColorHex = document.getElementById('primaryColorHex');
    var headerBg = document.getElementById('headerBg');
    var headerBgHex = document.getElementById('headerBgHex');
    var themeMode = document.getElementById('themeMode');
    var borderRadius = document.getElementById('borderRadius');
    var fontFamily = document.getElementById('fontFamily');
    var baseFontSize = document.getElementById('baseFontSize');

    var toggleInspectBtn = document.getElementById('toggleInspectBtn');
    var elementEditor = document.getElementById('elementEditor');
    var selectedTagName = document.getElementById('selectedTagName');
    var elementTextInput = document.getElementById('elementTextInput');
    var elementTextColor = document.getElementById('elementTextColor');
    var elementTextColorHex = document.getElementById('elementTextColorHex');
    var elementBgColor = document.getElementById('elementBgColor');
    var elementBgColorHex = document.getElementById('elementBgColorHex');
    var moveUpBtn = document.getElementById('moveUpBtn');
    var moveDownBtn = document.getElementById('moveDownBtn');

    var saveButtons = Array.prototype.slice.call(
        document.querySelectorAll('.js-customizer-save')
    );
    var resetButtons = Array.prototype.slice.call(
        document.querySelectorAll('.js-customizer-reset')
    );

    var isInspectMode = false;
    var selectedElement = null;
    var dragState = null;
    var currentSettings = null;

    var themePresets = {
        'default': {
            primaryColor: '#3699ff',
            headerBg: '#1e1e2d',
            themeMode: 'dark',
            borderRadius: '6px'
        },
        'emerald': {
            primaryColor: '#10b981',
            headerBg: '#0f172a',
            themeMode: 'dark',
            borderRadius: '8px'
        },
        'sunset': {
            primaryColor: '#f97316',
            headerBg: '#1c1917',
            themeMode: 'dark',
            borderRadius: '12px'
        },
        'minimal-light': {
            primaryColor: '#2563eb',
            headerBg: '#ffffff',
            themeMode: 'light',
            borderRadius: '4px'
        },
        'cyberpunk': {
            primaryColor: '#ec4899',
            headerBg: '#0d0221',
            themeMode: 'dark',
            borderRadius: '0px'
        }
    };

    function getIframeDoc() {
        if (!iframe) return null;
        return iframe.contentDocument || (
            iframe.contentWindow && iframe.contentWindow.document
        );
    }

    function safeQuery(doc, selector) {
        try {
            return doc.querySelector(selector);
        } catch (error) {
            return null;
        }
    }

    function rgbToHex(rgb) {
        if (
            !rgb ||
            rgb === 'transparent' ||
            rgb.indexOf('rgba(0, 0, 0, 0)') !== -1
        ) {
            return '#ffffff';
        }

        var values = rgb.match(/\d+/g);
        if (!values || values.length < 3) return '#ffffff';

        return '#' + [0, 1, 2].map(function (index) {
            return Number(values[index]).toString(16).padStart(2, '0');
        }).join('');
    }

    function setButtonBusy(buttons, busy, success) {
        buttons.forEach(function (button) {
            if (!button.dataset.originalHtml) {
                button.dataset.originalHtml = button.innerHTML;
            }

            button.disabled = busy;
            if (busy) {
                button.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> در حال ذخیره...';
            } else if (success) {
                button.innerHTML = '<i class="fa-solid fa-check"></i> ذخیره شد';
                window.setTimeout(function () {
                    button.innerHTML = button.dataset.originalHtml;
                }, 1200);
            } else {
                button.innerHTML = button.dataset.originalHtml;
            }
        });
    }

    function getDirectText(element) {
        var nodes = Array.prototype.filter.call(
            element.childNodes,
            function (node) {
                return node.nodeType === Node.TEXT_NODE && node.nodeValue.trim();
            }
        );

        if (nodes.length) {
            return nodes.map(function (node) {
                return node.nodeValue.trim();
            }).join(' ').trim();
        }

        if (!element.children.length) {
            return element.textContent.trim();
        }

        return '';
    }

    function setDirectText(element, value) {
        var nodes = Array.prototype.filter.call(
            element.childNodes,
            function (node) {
                return node.nodeType === Node.TEXT_NODE && node.nodeValue.trim();
            }
        );

        if (nodes.length) {
            nodes[0].nodeValue = value;
            for (var i = 1; i < nodes.length; i += 1) {
                nodes[i].nodeValue = '';
            }
            return true;
        }

        if (!element.children.length) {
            element.textContent = value;
            return true;
        }

        return false;
    }

    function buildSelector(element) {
        if (element.id) {
            return '#' + CSS.escape(element.id);
        }

        var doc = element.ownerDocument;
        var parts = [];
        var node = element;

        while (node && node.nodeType === 1 && node !== doc.body) {
            if (node.id) {
                parts.unshift('#' + CSS.escape(node.id));
                return parts.join(' > ');
            }

            var part = node.tagName.toLowerCase();
            var parent = node.parentElement;

            if (parent) {
                var sameTag = Array.prototype.filter.call(
                    parent.children,
                    function (child) {
                        return child.tagName === node.tagName;
                    }
                );

                if (sameTag.length > 1) {
                    part += ':nth-of-type(' + (sameTag.indexOf(node) + 1) + ')';
                }
            }

            parts.unshift(part);

            if (parent && parent.id) {
                parts.unshift('#' + CSS.escape(parent.id));
                return parts.join(' > ');
            }

            node = parent;
        }

        return 'body > ' + parts.join(' > ');
    }

    function getEditableTarget(node) {
        if (!node || node.nodeType !== 1) return null;

        var interactive = node.closest('button, a');
        if (interactive) return interactive;

        var textTarget = node.closest(
            'h1, h2, h3, h4, h5, h6, p, .section-label, .program-category, .expert-type'
        );
        if (textTarget) return textTarget;

        var image = node.closest('img');
        if (image) return image;

        var block = node.closest(
            'article, .feature-card, .program-card, .expert-card, .article-card, section, li'
        );
        return block || node;
    }

    function markModified(element) {
        element.dataset.customizerModified = 'true';
    }

    function getOffset(element) {
        return {
            x: Number(element.dataset.customizerX) || 0,
            y: Number(element.dataset.customizerY) || 0
        };
    }

    function setOffset(element, x, y) {
        x = Math.round(x * 10) / 10;
        y = Math.round(y * 10) / 10;

        element.dataset.customizerX = String(x);
        element.dataset.customizerY = String(y);
        element.style.translate = x + 'px ' + y + 'px';
        markModified(element);
    }

    function ensureEditStyles(doc) {
        var style = doc.getElementById('edit-mode-style');
        if (style) return;

        style = doc.createElement('style');
        style.id = 'edit-mode-style';
        style.textContent = [
            '.customizer-hover { outline: 2px dashed #3699ff !important; cursor: grab !important; }',
            '.customizer-selected { outline: 3px solid #1bc5bd !important; cursor: grab !important; }',
            '.customizer-dragging { cursor: grabbing !important; user-select: none !important; }'
        ].join('\n');
        doc.head.appendChild(style);
    }

    function selectElement(element) {
        var doc = getIframeDoc();
        if (!doc || !element) return;

        doc.querySelectorAll('.customizer-selected').forEach(function (item) {
            item.classList.remove('customizer-selected');
        });

        selectedElement = element;
        selectedElement.classList.remove('customizer-hover');
        selectedElement.classList.add('customizer-selected');

        if (!elementEditor) return;

        elementEditor.style.display = 'block';
        selectedTagName.textContent =
            selectedElement.tagName.toLowerCase() +
            (selectedElement.id ? '#' + selectedElement.id : '');

        var directText = getDirectText(selectedElement);
        elementTextInput.value = directText;
        elementTextInput.disabled = directText === '' && selectedElement.children.length > 0;
        elementTextInput.placeholder = elementTextInput.disabled
            ? 'برای این بلوک متن مستقیم قابل ویرایش نیست'
            : 'متن جدید را وارد کنید...';

        var computed = iframe.contentWindow.getComputedStyle(selectedElement);
        elementTextColor.value = rgbToHex(computed.color);
        elementBgColor.value = rgbToHex(computed.backgroundColor);
        elementTextColorHex.textContent = elementTextColor.value;
        elementBgColorHex.textContent = elementBgColor.value;
    }

    function onPointerOver(event) {
        if (!isInspectMode || dragState) return;

        var target = getEditableTarget(event.target);
        if (!target || target === selectedElement) return;

        target.classList.add('customizer-hover');
    }

    function onPointerOut(event) {
        if (!isInspectMode) return;

        var target = getEditableTarget(event.target);
        if (target && target !== selectedElement) {
            target.classList.remove('customizer-hover');
        }
    }

    function onPointerDown(event) {
        if (!isInspectMode || event.button !== 0) return;

        var target = getEditableTarget(event.target);
        if (!target) return;

        event.preventDefault();
        event.stopPropagation();

        selectElement(target);

        var offset = getOffset(target);
        dragState = {
            element: target,
            startX: event.clientX,
            startY: event.clientY,
            originX: offset.x,
            originY: offset.y,
            moved: false
        };

        target.classList.add('customizer-dragging');

        var doc = getIframeDoc();
        doc.addEventListener('pointermove', onPointerMove, true);
        doc.addEventListener('pointerup', onPointerUp, true);
        doc.addEventListener('pointercancel', onPointerUp, true);
    }

    function onPointerMove(event) {
        if (!dragState) return;

        var dx = event.clientX - dragState.startX;
        var dy = event.clientY - dragState.startY;

        if (Math.abs(dx) > 2 || Math.abs(dy) > 2) {
            dragState.moved = true;
        }

        setOffset(
            dragState.element,
            dragState.originX + dx,
            dragState.originY + dy
        );

        event.preventDefault();
        event.stopPropagation();
    }

    function onPointerUp(event) {
        if (!dragState) return;

        var doc = getIframeDoc();
        dragState.element.classList.remove('customizer-dragging');

        doc.removeEventListener('pointermove', onPointerMove, true);
        doc.removeEventListener('pointerup', onPointerUp, true);
        doc.removeEventListener('pointercancel', onPointerUp, true);

        dragState = null;
        event.preventDefault();
        event.stopPropagation();
    }

    function onInspectClick(event) {
        if (!isInspectMode) return;
        event.preventDefault();
        event.stopPropagation();
    }

    function enableEditing(doc) {
        ensureEditStyles(doc);
        doc.addEventListener('pointerover', onPointerOver, true);
        doc.addEventListener('pointerout', onPointerOut, true);
        doc.addEventListener('pointerdown', onPointerDown, true);
        doc.addEventListener('click', onInspectClick, true);
    }

    function disableEditing(doc) {
        doc.removeEventListener('pointerover', onPointerOver, true);
        doc.removeEventListener('pointerout', onPointerOut, true);
        doc.removeEventListener('pointerdown', onPointerDown, true);
        doc.removeEventListener('click', onInspectClick, true);

        doc.querySelectorAll(
            '.customizer-hover, .customizer-selected, .customizer-dragging'
        ).forEach(function (element) {
            element.classList.remove(
                'customizer-hover',
                'customizer-selected',
                'customizer-dragging'
            );
        });

        selectedElement = null;
        dragState = null;

        if (elementEditor) {
            elementEditor.style.display = 'none';
        }
    }

    function applyGlobalStyles() {
        var doc = getIframeDoc();
        if (!doc || !doc.head || !doc.body) return;

        var color = primaryColor.value;
        var hBg = headerBg.value;
        var radius = borderRadius.value;
        var mode = themeMode.value;

        doc.documentElement.setAttribute('data-theme', mode);
        doc.documentElement.style.colorScheme = mode;
        doc.documentElement.style.setProperty('--accent', color);
        doc.documentElement.style.setProperty('--primary-color', color);

        doc.body.style.fontFamily = fontFamily.value || '';
        doc.body.style.fontSize = String(baseFontSize.value || 16) + 'px';

        var style = doc.getElementById('dynamic-customizer-style');
        if (!style) {
            style = doc.createElement('style');
            style.id = 'dynamic-customizer-style';
            doc.head.appendChild(style);
        }

        style.textContent = [
            '.site-header { background: ' + hBg + ' !important; }',
            '.btn, .hero-btn, .hero-quick-card, .feature-card, .program-card,',
            '.expert-card, .article-card, .footer-cta-button {',
            '  border-radius: ' + radius + ' !important;',
            '}'
        ].join('\n');

        primaryColorHex.textContent = color;
        headerBgHex.textContent = hBg;
    }

    function applySavedElements(settings) {
        var doc = getIframeDoc();
        if (!doc || !settings) return;
        if ((settings.pagePath || '/') !== iframe.contentWindow.location.pathname) return;

        (settings.elements || []).forEach(function (item) {
            var element = safeQuery(doc, item.selector);
            if (!element) return;

            setOffset(element, Number(item.x) || 0, Number(item.y) || 0);

            if (item.textChanged) {
                setDirectText(element, item.text || '');
                element.dataset.customizerTextChanged = 'true';
            }

            if (item.textColor) {
                element.style.color = item.textColor;
                element.dataset.customizerTextColor = item.textColor;
            }

            if (item.backgroundColor) {
                element.style.backgroundColor = item.backgroundColor;
                element.dataset.customizerBackgroundColor = item.backgroundColor;
            }
        });
    }

    function applySettingsToControls(settings) {
        if (!settings || !settings.enabled) return;

        if (settings.preset) presetThemeSelect.value = settings.preset;
        if (settings.primaryColor) primaryColor.value = settings.primaryColor;
        if (settings.headerBg) headerBg.value = settings.headerBg;
        if (settings.themeMode) themeMode.value = settings.themeMode;
        if (settings.borderRadius) borderRadius.value = settings.borderRadius;
        if (settings.fontFamily) fontFamily.value = settings.fontFamily;
        if (settings.baseFontSize) baseFontSize.value = settings.baseFontSize;
    }

    function fetchSettings() {
        return fetch(settingsUrl, {
            credentials: 'same-origin',
            headers: { 'Accept': 'application/json' }
        })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error('خطا در دریافت تنظیمات');
                }
                return response.json();
            })
            .then(function (settings) {
                currentSettings = settings;
                return settings;
            });
    }

    function initIframe() {
        var doc = getIframeDoc();
        if (!doc || !doc.head || !doc.body) return;

        if (!doc.getElementById('custom-font-link')) {
            var fontLink = doc.createElement('link');
            fontLink.id = 'custom-font-link';
            fontLink.rel = 'stylesheet';
            fontLink.href = 'https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css';
            doc.head.appendChild(fontLink);
        }

        fetchSettings()
            .then(function (settings) {
                if (settings.enabled) {
                    applySettingsToControls(settings);
                    applyGlobalStyles();
                    applySavedElements(settings);
                }

                if (isInspectMode) {
                    enableEditing(doc);
                }
            })
            .catch(function () {
                if (isInspectMode) {
                    enableEditing(doc);
                }
            });
    }

    function collectElements() {
        var doc = getIframeDoc();
        if (!doc) return [];

        return Array.prototype.map.call(
            doc.querySelectorAll('[data-customizer-modified="true"]'),
            function (element) {
                var item = {
                    selector: buildSelector(element),
                    x: Number(element.dataset.customizerX) || 0,
                    y: Number(element.dataset.customizerY) || 0
                };

                if (element.dataset.customizerTextChanged === 'true') {
                    item.textChanged = true;
                    item.text = getDirectText(element);
                }

                if (element.dataset.customizerTextColor) {
                    item.textColor = element.dataset.customizerTextColor;
                }

                if (element.dataset.customizerBackgroundColor) {
                    item.backgroundColor =
                        element.dataset.customizerBackgroundColor;
                }

                return item;
            }
        );
    }

    function collectSettings() {
        return {
            enabled: true,
            preset: presetThemeSelect.value || 'custom',
            primaryColor: primaryColor.value,
            headerBg: headerBg.value,
            themeMode: themeMode.value,
            borderRadius: borderRadius.value,
            fontFamily: fontFamily.value,
            baseFontSize: Number(baseFontSize.value) || 16,
            pagePath: iframe.contentWindow.location.pathname,
            elements: collectElements()
        };
    }

    function saveSettings() {
        setButtonBusy(saveButtons, true, false);

        fetch(settingsUrl, {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfInput ? csrfInput.value : ''
            },
            body: JSON.stringify(collectSettings())
        })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error('ذخیره انجام نشد');
                }
                return response.json();
            })
            .then(function (settings) {
                currentSettings = settings;
                setButtonBusy(saveButtons, false, true);
            })
            .catch(function (error) {
                setButtonBusy(saveButtons, false, false);
                window.alert(error.message || 'خطا در ذخیره تنظیمات');
            });
    }

    function resetSettings() {
        if (!window.confirm('تمام تنظیمات ذخیره‌شده کاستومایزر پاک شود؟')) {
            return;
        }

        fetch(settingsUrl, {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfInput ? csrfInput.value : ''
            },
            body: JSON.stringify({ reset: true })
        })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error('بازنشانی انجام نشد');
                }
                return response.json();
            })
            .then(function (settings) {
                currentSettings = settings;
                window.location.reload();
            })
            .catch(function (error) {
                window.alert(error.message || 'خطا در بازنشانی تنظیمات');
            });
    }

    iframe.addEventListener('load', initIframe);

    if (iframe.contentDocument && iframe.contentDocument.readyState === 'complete') {
        initIframe();
    }

    presetThemeSelect.addEventListener('change', function () {
        var preset = themePresets[this.value];
        if (!preset) return;

        primaryColor.value = preset.primaryColor;
        headerBg.value = preset.headerBg;
        themeMode.value = preset.themeMode;
        borderRadius.value = preset.borderRadius;
        applyGlobalStyles();
    });

    [primaryColor, headerBg, themeMode, borderRadius, fontFamily, baseFontSize]
        .forEach(function (control) {
            if (!control) return;
            control.addEventListener('input', applyGlobalStyles);
            control.addEventListener('change', applyGlobalStyles);
        });

    toggleInspectBtn.addEventListener('click', function () {
        var doc = getIframeDoc();
        if (!doc) return;

        isInspectMode = !isInspectMode;

        if (isInspectMode) {
            toggleInspectBtn.style.background = '#3699ff';
            toggleInspectBtn.style.color = '#fff';
            toggleInspectBtn.innerHTML =
                '<i class="fa-solid fa-hand"></i> حالت جابه‌جایی فعال است';
            enableEditing(doc);
        } else {
            toggleInspectBtn.style.background = '#2b2b40';
            toggleInspectBtn.style.color = '#a2a3b7';
            toggleInspectBtn.innerHTML =
                '<i class="fa-solid fa-arrow-pointer"></i> فعال‌سازی حالت انتخاب المان';
            disableEditing(doc);
        }
    });

    elementTextInput.addEventListener('input', function () {
        if (!selectedElement || this.disabled) return;

        if (setDirectText(selectedElement, this.value)) {
            selectedElement.dataset.customizerTextChanged = 'true';
            markModified(selectedElement);
        }
    });

    elementTextColor.addEventListener('input', function () {
        if (!selectedElement) return;

        selectedElement.style.color = this.value;
        selectedElement.dataset.customizerTextColor = this.value;
        elementTextColorHex.textContent = this.value;
        markModified(selectedElement);
    });

    elementBgColor.addEventListener('input', function () {
        if (!selectedElement) return;

        selectedElement.style.backgroundColor = this.value;
        selectedElement.dataset.customizerBackgroundColor = this.value;
        elementBgColorHex.textContent = this.value;
        markModified(selectedElement);
    });

    moveUpBtn.addEventListener('click', function () {
        if (!selectedElement) return;
        var offset = getOffset(selectedElement);
        setOffset(selectedElement, offset.x, offset.y - 10);
    });

    moveDownBtn.addEventListener('click', function () {
        if (!selectedElement) return;
        var offset = getOffset(selectedElement);
        setOffset(selectedElement, offset.x, offset.y + 10);
    });

    saveButtons.forEach(function (button) {
        button.addEventListener('click', saveSettings);
    });

    resetButtons.forEach(function (button) {
        button.addEventListener('click', resetSettings);
    });
});
