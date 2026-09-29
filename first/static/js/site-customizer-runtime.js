document.addEventListener('DOMContentLoaded', function () {
    var SETTINGS_URL = '/customizer/settings/';

    function safeQuery(selector) {
        try {
            return document.querySelector(selector);
        } catch (error) {
            return null;
        }
    }

    function setDirectText(element, value) {
        var textNodes = Array.prototype.filter.call(
            element.childNodes,
            function (node) {
                return node.nodeType === Node.TEXT_NODE && node.nodeValue.trim();
            }
        );

        if (textNodes.length) {
            textNodes[0].nodeValue = value;
            for (var i = 1; i < textNodes.length; i += 1) {
                textNodes[i].nodeValue = '';
            }
            return;
        }

        if (!element.children.length) {
            element.textContent = value;
        }
    }

    function applyGlobal(settings) {
        if (!settings || !settings.enabled) return;

        var root = document.documentElement;
        var color = settings.primaryColor;
        var headerBg = settings.headerBg;
        var radius = settings.borderRadius;

        if (color) {
            root.style.setProperty('--accent', color);
            root.style.setProperty('--primary-color', color);
        }

        if (
            settings.themeMode &&
            !['light', 'dark'].includes(localStorage.getItem('myfit-theme'))
        ) {
            root.setAttribute('data-theme', settings.themeMode);
            root.style.colorScheme = settings.themeMode;
        }

        if (settings.fontFamily) {
            document.body.style.fontFamily = settings.fontFamily;
        }

        if (settings.baseFontSize) {
            document.body.style.fontSize = String(settings.baseFontSize) + 'px';
        }

        var style = document.getElementById('saved-site-customizer-style');
        if (!style) {
            style = document.createElement('style');
            style.id = 'saved-site-customizer-style';
            document.head.appendChild(style);
        }

        style.textContent = [
            '.site-header { background: ' + headerBg + ' !important; }',
            '.btn, .hero-btn, .hero-quick-card, .feature-card, .program-card,',
            '.expert-card, .article-card, .footer-cta-button {',
            '  border-radius: ' + radius + ' !important;',
            '}'
        ].join('\n');
    }

    function applyElements(settings) {
        if (!settings || !settings.enabled) return;
        if ((settings.pagePath || '/') !== window.location.pathname) return;

        (settings.elements || []).forEach(function (item) {
            var element = safeQuery(item.selector);
            if (!element) return;

            var x = Number(item.x) || 0;
            var y = Number(item.y) || 0;
            element.style.translate = x + 'px ' + y + 'px';

            if (item.textChanged) {
                setDirectText(element, item.text || '');
            }
            if (item.textColor) {
                element.style.color = item.textColor;
            }
            if (item.backgroundColor) {
                element.style.backgroundColor = item.backgroundColor;
            }
        });
    }

    fetch(SETTINGS_URL, {
        credentials: 'same-origin',
        headers: { 'Accept': 'application/json' }
    })
        .then(function (response) {
            if (!response.ok) throw new Error('Unable to load customizer settings');
            return response.json();
        })
        .then(function (settings) {
            applyGlobal(settings);
            applyElements(settings);
        })
        .catch(function () {
            // Keep the site's native styles if customization settings are unavailable.
        });
});
