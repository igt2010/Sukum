from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
AMAZON_BOOK_URL = "https://www.amazon.es/dp/B0HRMMMY6G"
BOOK_SHORT_LINK = "libro/index.html"
BREVO_ACTION = (
    "https://ddd18a52.sibforms.com/serve/MUIFANobI6DcLisJ63DEztoMiycK_DFusd1RsILbsjIO"
    "ij4A9fYcNML5ALAKcV6UZ4tgM-rbpsEV6LH6PZVl2oFRV8xu_mZBw5UHtqQ_w4b1o3tv4dH7T_eXk89s"
    "D4JfXr7xDb4L2-f9O7_BVsW5lDsOo0T-4QDiDDt4QM4ERnyDFlyca7dawyHBia9PMI9456vB00toeWXv-JFzFg=="
)
# Una página y un formulario de Brevo por guía activa.
GUIDES = {
    "ritual-de-luz-mananas.html": {
        "name": "Mañanas",
        "cover": "images/ritual-de-luz-mananas.jpg",
        "success": "Próximamente te enviaremos el Ritual",
        "action": (
            "https://ddd18a52.sibforms.com/serve/MUIFAJPuvGswWPrJEpRv76DbziNB-OT5U4GqnjRp"
            "rPIUd9kpfGFHLaTVBBMWrAGSENIOGHbOJFD5fg11DJwdx05yzNs1mOvKB1hRpG1LFPwpcEBTLMLF"
            "MCx7aBTgGapYvVqEstG_pOpsKdOEJvGrDjryIomvlphB3Wq3VeQ42VCp83CEyekZguLn8Z0OyH9U"
            "udrzcss16f7yZ-rNqg=="
        ),
    },
    "ritual-de-luz-noches.html": {
        "name": "Noches",
        "cover": "images/ritual-de-luz-noches.jpg",
        "success": "Próximamente te enviaremos el ritual de luz - noches",
        "action": (
            "https://ddd18a52.sibforms.com/serve/MUIFAJwDV1bWhAj498f6eJ-KxeK77KNsYPpGJR2d"
            "u9dYlZbhJZobupvUPnauT35N5uiM0B9crWmzDRcoI77gvsI8faY2nC70ADLi7bi_wGPIW3QE37U7"
            "_gtXb5u7j3JwTRdnbb7DaRV3HLtmfTfhKKMF0Vh8cJ77c4gjsDtZkQC3gWJC0Sf3v4B2qx8RfJUx"
            "ubXFb5cDUJbRVuXqog=="
        ),
    },
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.scripts = []
        self.forms = []
        self.headings = []
        self.controls = []
        self.metas = []
        self.head_links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        if tag == "meta":
            self.metas.append(values)
        if tag == "link":
            self.head_links.append(values)
        if tag == "a":
            self.links.append(values)
        if tag == "script" and values.get("src"):
            self.scripts.append(values["src"])
        if tag == "form":
            self.forms.append(values)
        if tag in {"input", "button"}:
            self.controls.append(values)
        if tag in {"h1", "h2", "h3"}:
            self.headings.append(tag)


def parse(name):
    parser = PageParser()
    parser.feed((ROOT / name).read_text(encoding="utf-8"))
    return parser


def jpeg_size(data):
    """Return (width, height) from the first JPEG start-of-frame marker."""
    offset = 2
    while offset < len(data) - 9:
        marker = data[offset + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[offset + 5 : offset + 7], "big")
            width = int.from_bytes(data[offset + 7 : offset + 9], "big")
            return width, height
        offset += 2 + int.from_bytes(data[offset + 2 : offset + 4], "big")
    raise ValueError("JPEG sin dimensiones")


class SiteContractTests(unittest.TestCase):
    def test_main_page_has_required_sections(self):
        page = parse("index.html")
        self.assertTrue(
            {"inicio", "filosofia", "diario", "recursos", "nosotras", "contacto"}
            <= page.ids
        )

    def test_main_page_has_single_h1_and_site_script(self):
        page = parse("index.html")
        self.assertEqual(page.headings.count("h1"), 1)
        self.assertTrue(
            any(src.split("?")[0] == "scripts/site.js" for src in page.scripts)
        )

    def test_assets_are_versioned_so_browsers_never_mix_old_css_with_new_html(self):
        import re

        versions = set()
        for name in ("index.html", *GUIDES, "aviso-legal.html", "privacidad.html", "cookies.html"):
            source = (ROOT / name).read_text(encoding="utf-8")
            css = re.findall(r'href="styles\.css\?v=([\w.-]+)"', source)
            self.assertEqual(len(css), 1, f"{name}: styles.css sin versión")
            versions.update(css)
        for name in ("index.html", *GUIDES):
            script = re.findall(
                r'src="scripts/site\.js\?v=([\w.-]+)"',
                (ROOT / name).read_text(encoding="utf-8"),
            )
            self.assertEqual(len(script), 1, f"{name}: site.js sin versión")
            versions.update(script)
        self.assertEqual(len(versions), 1, f"versiones distintas: {versions}")

    def test_amazon_and_legal_links_exist(self):
        page = parse("index.html")
        hrefs = {link.get("href") for link in page.links}
        self.assertIn(AMAZON_BOOK_URL, hrefs)
        self.assertNotIn("https://www.amazon.es/dp/B0HQ4X8MDZ", hrefs)
        self.assertTrue(
            {"aviso-legal.html", "privacidad.html", "cookies.html"} <= hrefs
        )

    def test_book_short_link_redirects_immediately_to_amazon(self):
        self.assertTrue((ROOT / BOOK_SHORT_LINK).is_file())
        # A root libro.html would compete with libro/ for the /libro path.
        self.assertFalse((ROOT / "libro.html").exists())
        page = parse(BOOK_SHORT_LINK)
        refreshes = [
            meta.get("content")
            for meta in page.metas
            if (meta.get("http-equiv") or "").lower() == "refresh"
        ]
        self.assertEqual(refreshes, [f"0; url={AMAZON_BOOK_URL}"])
        canonicals = [
            link.get("href") for link in page.head_links if link.get("rel") == "canonical"
        ]
        self.assertEqual(canonicals, [AMAZON_BOOK_URL])

    def test_book_short_link_has_visible_fallback_in_spanish(self):
        page = parse(BOOK_SHORT_LINK)
        self.assertEqual([link.get("href") for link in page.links], [AMAZON_BOOK_URL])
        self.assertNotIn("hidden", page.links[0])
        source = (ROOT / BOOK_SHORT_LINK).read_text(encoding="utf-8")
        self.assertIn('<html lang="es">', source)
        self.assertRegex(source, r"<a [^>]*>Descubre Sukum 7 en Amazon</a>")

    def test_book_short_link_matches_main_page_amazon_link(self):
        main_links = {
            link["href"]
            for link in parse("index.html").links
            if "amazon." in (link.get("href") or "")
        }
        self.assertEqual(main_links, {AMAZON_BOOK_URL})

    def test_book_short_link_has_social_preview_tags(self):
        source = (ROOT / BOOK_SHORT_LINK).read_text(encoding="utf-8")
        head = PageParser()
        head.feed(source.split("</head>")[0])
        keys = [meta.get("property") or meta.get("name") for meta in head.metas]
        tags = {
            key: meta.get("content", "")
            for key, meta in zip(keys, head.metas)
            if key
        }
        for key in (
            "og:type",
            "og:url",
            "og:title",
            "og:description",
            "og:image",
            "og:image:width",
            "og:image:height",
            "twitter:card",
        ):
            self.assertEqual(keys.count(key), 1, key)
            self.assertTrue(tags[key].strip(), key)

        site = f"https://{(ROOT / 'CNAME').read_text(encoding='utf-8').strip()}/"
        self.assertEqual(tags["og:type"], "website")
        self.assertEqual(tags["og:url"], f"{site}libro/")
        self.assertEqual(tags["twitter:card"], "summary_large_image")
        self.assertEqual(tags["og:image"], f"{site}images/libro-sukum-7.jpg")

        image_path = tags["og:image"].removeprefix(site)
        self.assertIn(f'src="{image_path}"', (ROOT / "index.html").read_text(encoding="utf-8"))
        data = (ROOT / image_path).read_bytes()
        self.assertTrue(data.startswith(b"\xff\xd8"), "og:image debe ser JPEG")
        self.assertLess(len(data), 600_000, "WhatsApp pide imágenes de menos de 600 KB")
        width, height = jpeg_size(data)
        self.assertGreaterEqual(width, 600)
        self.assertGreaterEqual(height, 315)
        self.assertEqual(tags["og:image:width"], str(width))
        self.assertEqual(tags["og:image:height"], str(height))

    def test_meditations_are_not_exposed(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8").lower()
        self.assertNotIn("<audio", source)
        self.assertNotIn('id="meditaciones"', source)
        self.assertNotIn(".mp3", source)

    def test_newsletter_form_posts_to_brevo(self):
        page = parse("index.html")
        self.assertEqual(len(page.forms), 1)
        form = page.forms[0]
        self.assertEqual(form.get("id"), "sib-form")
        self.assertEqual(form.get("method"), "POST")
        self.assertEqual(form.get("action"), BREVO_ACTION)
        self.assertTrue({"sib-form-container", "success-message", "error-message"} <= page.ids)
        self.assertIn("https://sibforms.com/forms/end-form/build/main.js", page.scripts)

    def test_newsletter_fields_are_enabled(self):
        controls = parse("index.html").controls
        fields = {c["name"]: c for c in controls if "name" in c}
        self.assertEqual(set(fields), {"EMAIL", "email_address_check", "locale"})
        self.assertIn("required", fields["EMAIL"])
        self.assertIn("input--hidden", fields["email_address_check"]["class"])
        self.assertEqual(fields["locale"]["value"], "es")
        submits = [c for c in controls if c.get("type") == "submit"]
        self.assertEqual(len(submits), 1)
        for control in controls:
            self.assertNotIn("disabled", control)

    def test_newsletter_requires_unchecked_consent(self):
        boxes = [c for c in parse("index.html").controls if c.get("type") == "checkbox"]
        self.assertEqual(len(boxes), 1)
        self.assertIn("required", boxes[0])
        self.assertNotIn("checked", boxes[0])
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        form = re.search(r"<form.*?</form>", source, re.S).group(0)
        self.assertRegex(form, r'class="sib-optin[^"]*" data-required="true"')
        self.assertIn(f'for="{boxes[0]["id"]}"', form)
        self.assertIn('href="privacidad.html"', form)

    def test_newsletter_is_no_longer_blocked(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        section = re.search(r'<section id="contacto".*?</section>', source, re.S).group(0)
        self.assertNotIn("próximamente", section.lower())
        script = (ROOT / "scripts" / "site.js").read_text(encoding="utf-8")
        self.assertNotIn("preventDefault", script)
        for hook in ("data-brevo-pending", "data-form-status"):
            self.assertNotIn(hook, script)
            self.assertNotIn(hook, source)

    def test_ritual_form_posts_to_its_own_brevo_form(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                page = parse(page_name)
                self.assertEqual(page.headings.count("h1"), 1)
                # El script de Brevo solo maneja un formulario por página.
                self.assertEqual(len(page.forms), 1)
                form = page.forms[0]
                self.assertEqual(form.get("id"), "sib-form")
                self.assertEqual(form.get("method"), "POST")
                self.assertEqual(form.get("action"), guide["action"])
                self.assertNotEqual(guide["action"], BREVO_ACTION)
                self.assertTrue(
                    {"sib-form-container", "sib-container", "success-message", "error-message"}
                    <= page.ids
                )
                self.assertIn("https://sibforms.com/forms/end-form/build/main.js", page.scripts)

    def test_ritual_fields_match_the_brevo_embed(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                controls = parse(page_name).controls
                fields = {c["name"]: c for c in controls if "name" in c}
                self.assertEqual(set(fields), {"EMAIL", "email_address_check", "locale"})
                self.assertIn("required", fields["EMAIL"])
                self.assertIn("input--hidden", fields["email_address_check"]["class"])
                self.assertEqual(fields["locale"]["value"], "es")
                submits = [c for c in controls if c.get("type") == "submit"]
                self.assertEqual(len(submits), 1)
                self.assertEqual(submits[0].get("form"), "sib-form")
                for control in controls:
                    self.assertNotIn("disabled", control)

    def test_ritual_requires_unchecked_browser_only_consent(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                boxes = [c for c in parse(page_name).controls if c.get("type") == "checkbox"]
                self.assertEqual(len(boxes), 1)
                self.assertIn("required", boxes[0])
                self.assertNotIn("checked", boxes[0])
                self.assertNotIn("name", boxes[0])
                form = re.search(r"<form.*?</form>", (ROOT / page_name).read_text(encoding="utf-8"), re.S).group(0)
                self.assertRegex(form, r'class="sib-optin[^"]*" data-required="true"')
                label = re.search(rf'<label for="{boxes[0]["id"]}".*?</label>', form, re.S).group(0)
                self.assertIn('href="privacidad.html"', label)
                text = " ".join(re.sub(r"<[^>]+>", "", label).split())
                for expected in ("esta guía por correo", "he leído la política de privacidad", "baja en cualquier momento"):
                    self.assertIn(expected, text)

    def test_ritual_page_messages(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                source = (ROOT / page_name).read_text(encoding="utf-8")
                for panel, message in (
                    ("success-message", guide["success"]),
                    ("error-message", "No hemos podido tramitar tu solicitud. Inténtalo de nuevo."),
                ):
                    found = re.search(rf'id="{panel}"[^>]*>\s*<span[^>]*>([^<]*)</span>', source)
                    self.assertEqual(found.group(1), message)
                # Los mensajes de validación son los mismos que trae el código de Brevo.
                config = r"window\.REQUIRED_CODE_ERROR_MESSAGE.*?var AUTOHIDE = Boolean\(0\);"
                home = (ROOT / "index.html").read_text(encoding="utf-8")
                self.assertEqual(re.search(config, source, re.S).group(0), re.search(config, home, re.S).group(0))

    def test_ritual_page_copy_is_about_the_ritual(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                source = (ROOT / page_name).read_text(encoding="utf-8")
                visible = re.sub(r"<script.*?</script>|<!--.*?-->", "", source, flags=re.S)
                text = " ".join(re.sub(r"<[^>]+>", " ", visible).split()).lower()
                for stale in ("newsletter", "suscrib", "suscrip", "novedades"):
                    self.assertNotIn(stale, text)
                for pattern in (r"<h1[^>]*>(.*?)</h1>", r'<label for="EMAIL">(.*?)</label>', r"</svg>\s*([^<]*)</button>"):
                    self.assertIn("Ritual", re.search(pattern, source, re.S).group(1))

    def test_ritual_page_links_resolve(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                home = parse("index.html")
                hrefs = {link.get("href") for link in parse(page_name).links}
                self.assertTrue({"aviso-legal.html", "privacidad.html", "cookies.html"} <= hrefs)
                for href in hrefs:
                    if href.startswith(("#", "mailto:")):
                        continue
                    path, _, anchor = href.partition("#")
                    self.assertTrue((ROOT / path).is_file(), href)
                    if anchor:
                        self.assertEqual(path, "index.html")
                        self.assertIn(anchor, home.ids)

    def test_ritual_page_shows_its_guide(self):
        for page_name, guide in GUIDES.items():
            with self.subTest(page=page_name):
                source = (ROOT / page_name).read_text(encoding="utf-8")
                self.assertIn(f"<title>Ritual de Luz · {guide['name']} · Sukum</title>", source)
                self.assertRegex(source, rf"<h1[^>]*>Ritual de Luz&nbsp;· {guide['name']}</h1>")
                cover = re.search(r'<img\s+src="(images/[^"]+\.jpg)"\s+width="(\d+)"\s+height="(\d+)"\s+alt="([^"]+)"', source)
                self.assertIsNotNone(cover)
                self.assertEqual(cover.group(1), guide["cover"])
                size = jpeg_size((ROOT / cover.group(1)).read_bytes())
                self.assertEqual(size, (int(cover.group(2)), int(cover.group(3))))
                self.assertNotIn("noindex", source)
                self.assertNotIn(guide["action"], (ROOT / "index.html").read_text(encoding="utf-8"))

    def test_each_form_has_its_own_brevo_action(self):
        actions = [BREVO_ACTION, *(guide["action"] for guide in GUIDES.values())]
        self.assertEqual(len(set(actions)), len(actions))
        self.assertFalse((ROOT / "ritual-de-luz.html").exists())

    def test_only_active_guides_link_to_their_forms(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        cards = {
            re.search(r"<h3>(.*?)</h3>", card).group(1): card
            for card in re.findall(r'<article class="resource-card">.*?</article>', home, re.S)
        }
        for page_name, guide in GUIDES.items():
            card = cards.pop(f"Ritual de Luz · {guide['name']}")
            self.assertRegex(card, rf'<a [^>]*href="{re.escape(page_name)}">\s*Quiero esta guía\s*</a>')
            self.assertIn(guide["cover"], card)
            self.assertNotIn("data-resource-open", card)
            self.assertEqual(home.count(page_name), 1)
        self.assertEqual(set(cards), {"Soplo de Luz · Respiración consciente"})
        for card in cards.values():
            self.assertRegex(card, r'<button [^>]*type="button" data-resource-open>')
            self.assertNotIn("<a ", card)

    def test_coming_soon_dialog_does_not_contradict_the_active_form(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        dialog = " ".join(re.search(r"<dialog.*?</dialog>", home, re.S).group(0).split()).lower()
        self.assertIn("este recurso estará disponible próximamente", dialog)
        for stale in ("no solicitamos", "ningún dato personal", "las guías gratuitas"):
            self.assertNotIn(stale, dialog)

    def test_site_contains_no_api_keys(self):
        files = [*ROOT.glob("*.html"), ROOT / BOOK_SHORT_LINK, *(ROOT / "scripts").glob("*.js")]
        for path in files:
            source = path.read_text(encoding="utf-8").lower()
            for forbidden in ("api-key", "api_key", "apikey", "xkeysib-", "xsmtpsib-", "api.brevo.com"):
                self.assertNotIn(forbidden, source, f"{path.name}: {forbidden}")

    def test_interactive_hooks_match_site_script_contract(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertEqual(source.count("data-dialog-close"), 2)
        self.assertNotIn("data-resource-close", source)

    def test_site_script_uses_only_hooks_present_in_the_page(self):
        script = (ROOT / "scripts" / "site.js").read_text(encoding="utf-8")
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for hook in (
            "data-menu-toggle",
            "data-navigation",
            "data-resource-open",
            "data-resource-dialog",
            "data-dialog-close",
        ):
            self.assertIn(hook, script)
            self.assertIn(hook, page)

    def test_site_script_never_sends_data(self):
        script = (ROOT / "scripts" / "site.js").read_text(encoding="utf-8")
        for forbidden in ("fetch(", "XMLHttpRequest", "sendBeacon", "api-key"):
            self.assertNotIn(forbidden, script)

    def test_legal_pages_exist_and_are_marked_as_drafts(self):
        for name in ("aviso-legal.html", "privacidad.html", "cookies.html"):
            source = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("Borrador", source)
            self.assertIn('href="index.html', source)

    def test_legal_drafts_describe_the_active_newsletter(self):
        privacy = " ".join((ROOT / "privacidad.html").read_text(encoding="utf-8").split())
        for stale in ("desactivados", "Se prevé utilizar Brevo"):
            self.assertNotIn(stale, privacy)
        for expected in ("Brevo", "consentimiento", "mailto:info@sukum.es", "AEPD"):
            self.assertIn(expected, privacy)
        self.assertIn("Brevo", (ROOT / "cookies.html").read_text(encoding="utf-8"))

    def test_legal_drafts_describe_guide_delivery(self):
        privacy = " ".join((ROOT / "privacidad.html").read_text(encoding="utf-8").split())
        for stale in ("todavía no están disponibles", "no recogemos datos"):
            self.assertNotIn(stale, privacy)
        for expected in (
            "solicitas una guía gratuita",
            "enviarte la guía gratuita que solicites",
            "independiente de la entrega de una guía",
            "las solicitudes de guías y los envíos a través de Brevo",
            "Estos datos no están completados todavía",
        ):
            self.assertIn(expected, privacy)
        cookies = " ".join((ROOT / "cookies.html").read_text(encoding="utf-8").split())
        self.assertIn("de las guías gratuitas cargan un script desde los servidores de Brevo", cookies)


if __name__ == "__main__":
    unittest.main()
