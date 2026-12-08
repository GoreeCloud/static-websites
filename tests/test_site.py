"""Dependency-free source acceptance checks for the single-page GoreeCloud site."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.h1_count = 0
        self.has_lang = False
        self.scripts = 0
        self.script_sources = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "html":
            self.has_lang = attrs.get("lang") == "en"
        if tag == "a":
            self.links.append(attrs)
        if tag == "img":
            self.images.append(attrs)
        if tag == "h1":
            self.h1_count += 1
        if tag == "script":
            self.scripts += 1
            self.script_sources.append(attrs.get("src"))


class HomepageAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets/site.css").read_text(encoding="utf-8")
        cls.markup = Markup()
        cls.markup.feed(cls.html)

    def test_only_one_public_content_page(self):
        self.assertEqual({p.name for p in ROOT.glob("*.html")}, {"index.html", "404.html"})
        self.assertIn('name="robots" content="noindex"', (ROOT / "404.html").read_text())
        self.assertIn("GoreeCloud", self.html)
        self.assertNotIn('data-glaze-version=', self.html)
        self.assertIn('data-gc-theme="light"', self.html)
        self.assertIn('data-gc-theme="light"', (ROOT / "404.html").read_text())
        self.assertIn('class="mobile-menu"', self.html)
        self.assertIn('data-theme-toggle', self.html)
        for filename in ("index.html", "404.html"):
            page = (ROOT / filename).read_text()
            self.assertNotIn("<style", page)
            self.assertNotIn(" style=", page)
            self.assertIn('<script src="/assets/theme.js" defer></script>', page)

    def test_semantics_and_single_heading(self):
        self.assertTrue(self.markup.has_lang)
        self.assertEqual(self.markup.h1_count, 1)
        self.assertEqual(self.markup.scripts, 1)
        self.assertEqual(self.markup.script_sources, ["/assets/theme.js"])
        self.assertIn('data-gc-theme="light"', self.html)
        self.assertEqual(len(self.markup.ids), len(set(self.markup.ids)))
        self.assertIn('href="#content"', self.html)

    def test_mobile_menu_name_and_fragment_focus_targets(self):
        self.assertIn('<summary aria-label="Navigation menu">', self.html)
        for target in ("content", "top", "pillars", "approach", "source"):
            self.assertIn(f'id="{target}" tabindex="-1"', self.html)

    def test_all_navigation_targets(self):
        self.assertGreaterEqual(len(self.markup.links), 7)
        for anchor in self.markup.links:
            dest = anchor.get("href", "")
            if dest.startswith("#"):
                self.assertIn(dest[1:], self.markup.ids, dest)
            else:
                self.assertIn(dest, {
                    "https://github.com/GoreeCloud",
                    "https://github.com/GoreeCloud/goreecloud-suite",
                })
                self.assertEqual(anchor.get("target"), "_blank")
                rel = set(anchor.get("rel", "").split())
                self.assertTrue({"noopener", "noreferrer"} <= rel)

    def test_public_suite_discovery_and_mission(self):
        catalog = "https://github.com/GoreeCloud/goreecloud-suite"
        links = [a for a in self.markup.links if a.get("href") == catalog]
        self.assertEqual(len(links), 1)
        self.assertIn("Browse the Suite", self.html)
        self.assertIn("personal and family technology project, not a business", self.html)
        self.assertIn("public catalog of user-facing applications and services", self.html)
        self.assertIn("Public source does not imply a product is released, deployed, or generally available.", self.html)

    def test_all_assets_local_and_safe(self):
        for img in self.markup.images:
            self.assertIn("alt", img)
            source = img["src"]
            self.assertTrue(source.startswith("/assets/"))
            self.assertTrue((ROOT / source.lstrip("/")).is_file(), source)
        self.assertNotIn("@import", self.css)
        self.assertNotIn("url(", self.css)
        self.assertNotIn("https://", self.css)
        self.assertNotIn("http://", self.css)
        theme_js = (ROOT / "assets/theme.js").read_text()
        self.assertIn("goreecloud.website.appearance", theme_js)
        self.assertIn("localStorage", theme_js)
        self.assertNotIn("fetch(", theme_js)
        self.assertNotIn("XMLHttpRequest", theme_js)
        for svg in (ROOT / "assets").glob("*.svg"):
            markup = svg.read_text(encoding="utf-8")
            self.assertTrue(ET.fromstring(markup).tag.endswith("svg"))
            markup = markup.replace("http://www.w3.org/2000/svg", "").lower()
            for dangerous in ("<script", "<foreignobject", "javascript:", "https://", "http://",
                              " onload=", " onerror=", "<animate", "<set"):
                self.assertNotIn(dangerous, markup, svg.name)

    def test_single_url_sitemap(self):
        urls = ET.parse(ROOT / "sitemap.xml").findall(".//{*}loc")
        self.assertEqual([url.text for url in urls], ["https://www.goreecloud.com/"])
        robots = (ROOT / "robots.txt").read_text()
        self.assertIn("Sitemap: https://www.goreecloud.com/sitemap.xml", robots)

    def test_hardened_static_headers(self):
        headers = (ROOT / "_headers").read_text()
        for rule in ("default-src 'self'", "script-src 'self'", "object-src 'none'",
                     "frame-ancestors 'none'", "connect-src 'none'",
                     "X-Content-Type-Options: nosniff", "Referrer-Policy: no-referrer"):
            self.assertIn(rule, headers)
        self.assertNotIn("'unsafe-inline'", headers)

    def test_pillar_boundaries_and_no_fake_release_claim(self):
        for label in ("GoreeShield", "Wardveil", "GoreeCloud Mesh", "GoreeCloud UI",
                      "GoreeCloud Identity", "Public source does not imply"):
            self.assertIn(label, self.html)

    def test_mobile_glow_cannot_force_rightward_scroll(self):
        section = re.search(r"\.ambient-b\s*\{([^}]+)\}", self.css)
        self.assertIsNotNone(section)
        self.assertRegex(section.group(1), r"\bright:\s*0\s*;")
        self.assertNotRegex(section.group(1), r"right:\s*-")
        self.assertIn(".orbit-one { width: 76%;", self.css)
        self.assertIn("prefers-reduced-motion", self.css)
        self.assertIn("forced-colors", self.css)
        self.assertIn(".footer-links a { display: inline-flex; align-items: center; min-height: 44px;", self.css)
        self.assertIn("@media (max-width: 360px)", self.css)
        self.assertIn("prefers-reduced-transparency", self.css)
        self.assertIn('data-gc-theme="dark"', self.css)
        self.assertNotIn("transition: background-color", self.css)


    def test_mobile_menu_stays_scrollable_in_short_viewports(self):
        rule = re.search(r"\.mobile-nav\s*\{([^}]+)\}", self.css)
        self.assertIsNotNone(rule)
        for contract in (
            "max-height: calc(100vh - 100px)",
            "max-height: calc(100dvh - 100px - env(safe-area-inset-bottom, 0px))",
            "overflow-y: auto",
            "overscroll-behavior-y: contain",
            "scroll-padding-block: 10px",
            "grid-auto-rows: min-content",
        ):
            self.assertIn(contract, rule.group(1))

    def test_supporting_copy_remains_readable_at_standard_sizes(self):
        rules = {
            ".pillar-card .card-body p": "15px",
            ".card-index": "11px",
            ".card-tag": "12px",
            ".pillar-note": "13px",
            ".approach-item p": "15px",
            ".hero-footnote": "13px",
        }
        for selector, min_size in rules.items():
            match = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]+)\}", self.css)
            self.assertIsNotNone(match, selector)
            self.assertIn("font-size: " + min_size + ";", match.group(1), selector)

    def test_mobile_readability_and_font_fallback(self):
        self.assertIn('font-family: var(--gc-font-ui);', self.css)
        self.assertIn('font-synthesis: weight style;', self.css)
        self.assertNotIn('font-synthesis: none', self.css)
        self.assertIn('font-weight: 500;', self.css)
        mobile = self.css.split('@media (max-width: 600px) {', 1)[1].split('@media (max-width: 360px)', 1)[0]
        for contract in (
            'font-family: Roboto, Arial, var(--gc-font-ui)',
            'font-size: clamp(42px,11.6vw,65px)',
            '.section { padding-top: 56px; }',
            '.pillar-card { min-height: 0;',
            '.hero-footnote { margin-top: 20px; font-size: 13px;',
            '.pillar-card .card-body p { font-size: 16px;',
            '.art-legend { display: grid;',
        ):
            self.assertIn(contract, mobile)
        self.assertIn('<ul class="art-legend" aria-hidden="true">', self.html)
        for number, label in enumerate(("GoreeShield", "Wardveil", "GoreeCloud Mesh", "GoreeCloud UI"), 1):
            self.assertIn(f'<li><b>{number:02d}</b> {label}</li>', self.html)

    def test_pillar_glyphs_follow_pinned_gc_ui_catalogue(self):
        self.assertIn("2c5642c197c84f63c8143888e822f8d67a5f950f", self.html)
        glyphs = re.findall(r'<span class="card-glyph" aria-hidden="true">(<svg.*?</svg>)</span>', self.html)
        self.assertEqual(len(glyphs), 4)
        for svg, expected in zip(glyphs, ("eyeOff", "shield", "share", "grid")):
            element = ET.fromstring(svg)
            self.assertEqual(element.attrib["data-gc-icon"], expected)
            self.assertEqual(element.attrib["aria-hidden"], "true")
            self.assertEqual(element.attrib["viewBox"], "0 0 24 24")
            self.assertEqual(element.attrib["stroke-width"], "1.8")
            self.assertEqual(element.attrib["stroke"], "currentColor")
            self.assertTrue(all(child.tag.split("}")[-1] in {"path", "circle", "rect"} for child in element))
        self.assertNotIn('class="card-tag"><span', self.html)

    def test_light_dark_semantic_text_contrast(self):
        def luminance(h):
            vals = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
            return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

        tested_pairs = {
            "light canvas text": ("#1B2030", "#F6F7FB"),
            "light supporting copy": ("#505B70", "#FFFFFF"),
            "light primary button": ("#FFFFFF", "#00697A"),
            "dark canvas text": ("#F2F4FB", "#0D121D"),
            "dark supporting copy": ("#CED5E5", "#171D2A"),
            "dark primary button": ("#003A42", "#8BE7F1"),
        }
        for name, (fg, bg) in tested_pairs.items():
            values = sorted((luminance(fg), luminance(bg)))
            self.assertGreaterEqual((values[1] + 0.05) / (values[0] + 0.05), 4.5, name)

    def test_container_delivery_is_scoped_and_hardened(self):
        dockerfile = (ROOT / "Dockerfile").read_text()
        compose = (ROOT / "compose.yaml").read_text()
        nginx = (ROOT / "docker/site.conf").read_text()
        self.assertIn("nginx-unprivileged@sha256:", dockerfile)
        self.assertIn("USER 101:101", dockerfile)
        self.assertIn("COPY assets/", dockerfile)
        self.assertNotIn("COPY . ", dockerfile)
        for text in ("127.0.0.1:18080:8080", "user: \"101:101\"", "read_only: true",
                     "cap_drop:", "no-new-privileges:true", "tmpfs:"):
            self.assertIn(text, compose)
        self.assertIn("try_files $uri =404;", nginx)
        self.assertIn("error_page 404 /404.html;", nginx)
        self.assertIn("script-src 'self'", nginx)
        # HTTP loopback must not instruct browsers to upgrade CSS/image requests to HTTPS.
        self.assertNotIn("upgrade-insecure-requests", nginx)


if __name__ == "__main__":
    unittest.main()
