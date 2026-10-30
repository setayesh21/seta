"""Smoke tests for the Custo-inspired MyFit redesign.

Run: python manage.py test first.test_custo_motion
"""
from pathlib import Path

from django.conf import settings
from django.template.loader import get_template
from django.test import SimpleTestCase
from django.urls import reverse


STATIC = Path(settings.BASE_DIR) / "first" / "static"


class CustoMotionDesignTests(SimpleTestCase):
    def test_all_primary_templates_compile(self):
        pages = [
            "base.html", "index.html", "programs.html", "experts_page.html",
            "experts_all.html", "articles/articles.html",
            "accounts/login.html", "accounts/signup.html",
            "dashboard/dashboard_base.html",
        ]
        for page in pages:
            with self.subTest(page=page):
                self.assertIsNotNone(get_template(page))

    def test_public_routes_are_present(self):
        for name in ["home", "programs", "experts_page", "experts_all", "articles", "login", "signup", "assessment"]:
            with self.subTest(route=name):
                self.assertTrue(reverse(f"first:{name}").startswith("/"))

    def test_theme_tokens_and_motion(self):
        css = (STATIC / "css" / "custo-motion.css").read_text(encoding="utf-8")
        js = (STATIC / "js" / "custo-motion.js").read_text(encoding="utf-8")
        for token in ["#9ea29f", "#4b514d", "#d8d8d8", "prefers-reduced-motion", ".custo-hero-track"]:
            with self.subTest(token=token):
                self.assertIn(token, css)
        for feature in ["requestAnimationFrame", "IntersectionObserver", "--hero-p", "aria-expanded", "ScrollTrigger", "scrub:", "pin: hero", "pin: galleryShell", "gsap.timeline"]:
            with self.subTest(feature=feature):
                self.assertIn(feature, js)

    def test_original_photography_is_reused(self):
        paths = [
            "images/hero-desktop-night.webp",
            "images/hero-mobile.webp",
            "images/programs/hero-day.webp",
            "images/experts/experts-hero-day.webp",
            "images/articles/articles-hero-day.webp",
            "images/login-image.webp", "images/signup-image.webp",
        ]
        for image in paths:
            with self.subTest(image=image):
                self.assertTrue((STATIC / image).is_file(), image)
        homepage = get_template("index.html").template.source
        self.assertIn("hero-desktop-night.webp", homepage)
        self.assertIn("data-scroll-hero", homepage)
        self.assertIn("data-hero-outro", homepage)
        shared = get_template("base.html").template.source
        self.assertIn("ScrollTrigger.min.js", shared)
        self.assertIn("lenis.min.js", shared)
        self.assertIn("smoothTick = time => smooth.raf(time * 1000)", js)
