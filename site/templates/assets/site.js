(function () {
    'use strict';

    /* Legacy Elementor locations are visually replaced by this plugin. */
    document.querySelectorAll('.elementor-location-header, .elementor-location-footer, .elementor-289, .elementor-795').forEach(function (element) {
        element.remove();
    });

    document.querySelectorAll('input[type="tel"]').forEach(function (input) {
        input.addEventListener('input', function () {
            var digits = input.value.replace(/\D/g, '').replace(/^8/, '7').slice(0, 11);
            if (!digits) {
                input.value = '';
                return;
            }
            if (digits.charAt(0) !== '7') {
                digits = '7' + digits;
            }
            var value = '+7';
            if (digits.length > 1) value += ' (' + digits.slice(1, 4);
            if (digits.length >= 4) value += ') ' + digits.slice(4, 7);
            if (digits.length >= 7) value += '-' + digits.slice(7, 9);
            if (digits.length >= 9) value += '-' + digits.slice(9, 11);
            input.value = value;
        });
    });

    if (document.body.classList.contains('zr-redesign-home') && window.zrAnalytics && window.zrAnalytics.gtmId) {
        var analyticsLoaded = false;
        var loadAnalytics = function () {
            if (analyticsLoaded) return;
            analyticsLoaded = true;
            window.dataLayer = window.dataLayer || [];
            window.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
            var script = document.createElement('script');
            script.async = true;
            script.src = 'https://www.googletagmanager.com/gtm.js?id=' + encodeURIComponent(window.zrAnalytics.gtmId);
            document.head.appendChild(script);
        };

        ['pointerdown', 'touchstart', 'keydown', 'scroll'].forEach(function (eventName) {
            window.addEventListener(eventName, loadAnalytics, { once: true, passive: true });
        });
    }

    var header = document.querySelector('[data-zr-header]');
    var toggle = document.querySelector('.zr-menu-toggle');
    var nav = document.getElementById('zr-menu');

    if (header && toggle && nav) {
        var toggleLabel = toggle.querySelector('.screen-reader-text');
        var closeMenu = function (restoreFocus) {
            toggle.setAttribute('aria-expanded', 'false');
            header.classList.remove('zr-menu-open');
            if (toggleLabel) toggleLabel.textContent = 'Открыть меню';
            if (restoreFocus) toggle.focus();
        };

        toggle.addEventListener('click', function () {
            var open = toggle.getAttribute('aria-expanded') === 'true';
            toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
            header.classList.toggle('zr-menu-open', !open);
            if (toggleLabel) toggleLabel.textContent = open ? 'Открыть меню' : 'Закрыть меню';
        });

        nav.addEventListener('click', function (event) {
            if (event.target.closest('a')) {
                closeMenu(false);
            }
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && header.classList.contains('zr-menu-open')) {
                closeMenu(true);
            }
        });

        document.addEventListener('click', function (event) {
            if (header.classList.contains('zr-menu-open') && !header.contains(event.target)) {
                closeMenu(false);
            }
        });

        window.addEventListener('resize', function () {
            if (window.innerWidth > 1020 && header.classList.contains('zr-menu-open')) {
                closeMenu(false);
            }
        }, { passive: true });
    }

    document.querySelectorAll('[data-zr-service]').forEach(function (link) {
        link.addEventListener('click', function () {
            var comment = document.getElementById('zr-contact-comment');
            if (comment && !comment.value.trim()) {
                comment.value = link.getAttribute('data-zr-service') || '';
            }
        });
    });

    document.querySelectorAll('.zr-comparison__range').forEach(function (range) {
        var frame = range.closest('.zr-comparison__frame');
        if (!frame) return;
        var fitLayer = function () {
            var w = frame.clientWidth;
            if (w > 0) {
                frame.style.setProperty('--zr-comp-width', w + 'px');
            }
        };
        var apply = function () {
            frame.style.setProperty('--split', range.value + '%');
        };
        apply();
        fitLayer();
        range.addEventListener('input', apply);
        if (typeof ResizeObserver !== 'undefined') {
            new ResizeObserver(fitLayer).observe(frame);
        } else {
            window.addEventListener('resize', fitLayer);
        }
        frame.querySelectorAll('.zr-comparison__before img, .zr-comparison__after').forEach(function (img) {
            img.addEventListener('load', fitLayer);
        });
    });

    document.querySelectorAll('[data-zr-carousel]').forEach(function (carousel) {
        var track = carousel.querySelector('[data-zr-carousel-track]');
        var previous = carousel.querySelector('[data-zr-carousel-prev]');
        var next = carousel.querySelector('[data-zr-carousel-next]');
        if (!track || !previous || !next) return;

        var getStep = function () {
            var firstItem = track.firstElementChild;
            if (!firstItem) return track.clientWidth;
            var styles = window.getComputedStyle(track);
            var gap = parseFloat(styles.columnGap || styles.gap) || 0;
            return firstItem.getBoundingClientRect().width + gap;
        };

        var updateControls = function () {
            var maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
            previous.disabled = track.scrollLeft <= 2;
            next.disabled = track.scrollLeft >= maxScroll - 2;
        };

        var move = function (direction) {
            track.scrollBy({ left: direction * getStep(), behavior: 'smooth' });
        };

        previous.addEventListener('click', function () { move(-1); });
        next.addEventListener('click', function () { move(1); });
        track.addEventListener('scroll', function () {
            window.requestAnimationFrame(updateControls);
        }, { passive: true });
        window.addEventListener('resize', updateControls, { passive: true });
        updateControls();
    });

    var hero = document.querySelector('.zr-hero, .zr-inner-hero');
    var mobileCta = document.querySelector('.zr-mobile-cta');
    var updatePageVisibility = function () {
        document.body.classList.toggle('zr-page-hidden', document.hidden);
    };
    document.addEventListener('visibilitychange', updatePageVisibility);
    updatePageVisibility();
    if (hero && mobileCta && 'IntersectionObserver' in window) {
        var setHeroVisibility = function (visible) {
            document.body.classList.toggle('zr-hero-visible', visible);
        };
        setHeroVisibility(hero.getBoundingClientRect().bottom > 0);
        new IntersectionObserver(function (entries) {
            setHeroVisibility(entries[0].isIntersecting);
        }, { threshold: 0.08 }).observe(hero);
    }
})();
