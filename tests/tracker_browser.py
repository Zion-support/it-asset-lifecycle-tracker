"""Verify the public-style routes without reaching any live site."""
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ziontechgroup.com"
BASE = "/it-asset-lifecycle-tracker/"
LANGUAGES = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr", "de": "de"}
DESTINATIONS = {
    code: ORIGIN + BASE + ("" if code == "en" else f"{code}/")
    for code in LANGUAGES
}
RMA_BASE = "/zion-ai-rma-tracker/"
RMA_PATHS = {
    code: RMA_BASE + ("" if code == "en" else f"index-{lang.lower()}.html")
    for code, lang in LANGUAGES.items()
}


WARRANTY_BASE = "/warranty-lens/"
WARRANTY_PATHS = {
    code: WARRANTY_BASE + ("" if code == "en" else f"index-{lang.lower()}.html")
    for code, lang in LANGUAGES.items()
}
WARRANTY_COPY = {
    'en': ('Review the fictional warranty evidence example', 'Use the checklist to organize evidence before relying on warranty coverage. It is read-only: it does not verify coverage or transfer any data from this sample.'),
    'pt': ('Revisar o exemplo fictício de evidências de garantia', 'Use o checklist para organizar evidências antes de considerar a cobertura da garantia. É apenas para leitura: não verifica a cobertura nem transfere dados deste exemplo.'),
    'es': ('Revisar el ejemplo ficticio de evidencias de garantía', 'Usa la lista para organizar las evidencias antes de dar por válida la cobertura de la garantía. Es solo de lectura: no verifica la cobertura ni transfiere datos de este ejemplo.'),
    'fr': ('Examiner l’exemple fictif de justificatifs de garantie', 'Utilisez la liste pour organiser les justificatifs avant de considérer la garantie comme acquise. Elle est en lecture seule : elle ne vérifie pas la couverture et ne transfère aucune donnée de cet exemple.'),
    'de': ('Fiktives Beispiel für Garantienachweise prüfen', 'Nutzen Sie die Checkliste, um Nachweise zu ordnen, bevor Sie sich auf eine Garantieabdeckung verlassen. Sie dient nur zum Lesen: Sie prüft die Abdeckung nicht und überträgt keine Daten aus diesem Beispiel.'),
}


STAFFING_LEGACY = "https://zion-support.github.io/it-staffing-calculator/"
STAFFING_BASE = "/it-staffing-calculator/"
STAFFING_PAGES = {
    code: STAFFING_BASE + ("" if code == "en" else f"index-{lang.lower()}.html")
    for code, lang in LANGUAGES.items()
}


EDITION_COPY = {
    "en": (
        "January 12, 2027",
        "January 13, 2032",
        "if eligible and enrolled",
        "not ordinary product support",
        "human verification",
        "Do not include product keys",
    ),
    "pt": (
        "12 de janeiro de 2027",
        "13 de janeiro de 2032",
        "elegibilidade e adesão",
        "não o suporte normal",
        "verificação humana",
        "Não inclua chaves de produto",
    ),
    "es": (
        "12 de enero de 2027",
        "13 de enero de 2032",
        "se cumplen los requisitos y se formaliza la inscripción",
        "no el soporte normal",
        "verificación humana",
        "No incluyas claves de producto",
    ),
    "fr": (
        "12 janvier 2027",
        "13 janvier 2032",
        "sous réserve d’éligibilité et d’inscription",
        "sans rétablir le support normal",
        "vérification humaine",
        "N’incluez ni clés de produit",
    ),
    "de": (
        "12. Januar 2027",
        "13. Januar 2032",
        "bei Berechtigung und Teilnahme",
        "keinen regulären Produktsupport",
        "von einer Person prüfen",
        "Keine Produktschlüssel",
    ),
}
EDITION_SOURCES = [
    "https://learn.microsoft.com/en-us/windows/iot/iot-enterprise/deployment/volume-license",
    "https://learn.microsoft.com/en-us/lifecycle/products/windows-10-enterprise-ltsc-2021",
    "https://learn.microsoft.com/en-us/lifecycle/products/windows-10-iot-enterprise-ltsc-2021",
    "https://techcommunity.microsoft.com/blog/Windows-ITpro-blog/plan-for-windows-10-enterprise-ltsc-2021-end-of-support/4539866",
]


class TrackerBrowserTests(unittest.TestCase):
    def test_native_pages_and_keyboard_navigation(self):
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()

            def offline_route(route):
                url = urlsplit(route.request.url)
                if route.request.method == "GET" and url.netloc == "ziontechgroup.com":
                    if url.path.startswith(BASE):
                        relative = url.path.removeprefix(BASE)
                        target = ROOT / (relative + "index.html" if not relative or relative.endswith("/") else relative)
                        if target.is_file():
                            types = {".css": "text/css", ".js": "text/javascript", ".html": "text/html"}
                            route.fulfill(path=target, content_type=types[target.suffix] + "; charset=utf-8")
                            return
                    for code, lang in LANGUAGES.items():
                        if url.path == STAFFING_PAGES[code]:
                            route.fulfill(
                                body=f'<html lang="{lang}"><h1>Staffing fixture</h1></html>',
                                content_type="text/html; charset=utf-8",
                            )
                            return
                        if url.path == WARRANTY_PATHS[code]:
                            route.fulfill(
                                body=f'<html lang="{lang}"><head><link rel="canonical" href="{ORIGIN + WARRANTY_PATHS[code]}"></head>'
                                     f'<body><h1>Warranty fixture</h1><section aria-labelledby="warranty-example">'
                                     f'<h2 id="warranty-example" tabindex="-1">Evidence fixture</h2><p>Fictional evidence fixture</p>'
                                     f'<p><a id="rma-example-link" href="{ORIGIN + RMA_PATHS[code]}#rma-example" hreflang="{lang}">'
                                     'RMA fixture link</a></p></section></body></html>',
                                content_type="text/html; charset=utf-8",
                            )
                            return
                        if url.path == RMA_PATHS[code]:
                            route.fulfill(
                                body=f'<html lang="{lang}"><h1>RMA fixture</h1>'
                                     f'<h2 id="rma-example" tabindex="-1">Checklist fixture</h2></html>',
                                content_type="text/html; charset=utf-8",
                            )
                            return
                        if url.path == f"/zion-app-network/directory-{code}.html":
                            route.fulfill(body=f'<html lang="{lang}"><h1>Directory fixture</h1></html>',
                                          content_type="text/html; charset=utf-8")
                            return
                route.abort()

            for width, height in ((390, 640), (1366, 768)):
                with browser.new_context(viewport={"width": width, "height": height}) as context:
                    context.route("**/*", offline_route)
                    page = context.new_page()
                    previous = None
                    for code, lang in LANGUAGES.items():
                        with self.subTest(lang=lang, width=width):
                            url = DESTINATIONS[code]
                            self.assertEqual(page.goto(url).status, 200)
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", url)
                            expect(page.locator('link[hreflang="x-default"]')).to_have_attribute("href", DESTINATIONS["en"])
                            expect(page.locator("nav a[aria-current=page]")).to_have_attribute("lang", lang)
                            for alternate, tag in LANGUAGES.items():
                                expect(page.locator(f'link[rel="alternate"][hreflang="{tag}"]')).to_have_attribute(
                                    "href", DESTINATIONS[alternate])
                            expect(page.locator("form, input, textarea, select")).to_have_count(0)
                            expect(page.locator("#sample-results tbody tr")).to_have_count(5)
                            expect(page.locator("#sample-results tbody th[scope=row]")).to_have_count(5)
                            edition = page.locator('section[aria-labelledby="edition-example"]')
                            expect(edition).to_have_count(1)
                            expect(edition.locator("h2#edition-example")).to_have_attribute("tabindex", "-1")
                            expect(edition.locator("h3")).to_have_count(3)
                            expect(edition.locator("li[id]")).to_have_count(3)
                            enterprise = edition.locator("#edition-enterprise")
                            iot = edition.locator("#edition-iot")
                            unknown = edition.locator("#edition-unknown")
                            expect(enterprise.locator("h3")).to_contain_text("EnterpriseS")
                            expect(iot.locator("h3")).to_contain_text("IoTEnterpriseS")
                            expect(enterprise).to_contain_text("Windows 10 Enterprise LTSC 2021")
                            expect(iot).to_contain_text("Windows 10 IoT Enterprise LTSC 2021")
                            for record in (enterprise, iot):
                                expect(record).to_contain_text("19044")
                            end, extended, eligible, limited, verify, privacy = EDITION_COPY[code]
                            expect(enterprise).to_contain_text(end)
                            expect(enterprise).to_contain_text(eligible)
                            expect(enterprise).to_contain_text(limited)
                            expect(iot).to_contain_text(extended)
                            expect(unknown).to_contain_text("Windows 10")
                            expect(unknown).to_contain_text(verify)
                            self.assertNotIn("2027", unknown.inner_text())
                            self.assertNotIn("2032", unknown.inner_text())
                            expect(edition.locator("#edition-evidence")).to_contain_text(privacy)
                            expect(edition.locator("button, form, input, select, textarea")).to_have_count(0)
                            sources = edition.locator("a")
                            expect(sources).to_have_count(4)
                            for idx, source_url in enumerate(EDITION_SOURCES):
                                source = sources.nth(idx)
                                expect(source).to_have_attribute("href", source_url)
                                expect(source).to_have_attribute("hreflang", "en")
                            # Navigate the public-style fragment using the real browser;
                            # verify native focus followed by keyboard traversal.
                            expect(page.locator("h2#edition-example")).to_be_visible()
                            fragment_url = url + "#edition-example"
                            page.goto(fragment_url)
                            expect(page).to_have_url(fragment_url)
                            heading = page.locator("h2#edition-example")
                            page.wait_for_function(
                                'document.activeElement === document.querySelector("h2#edition-example")',
                                timeout=5000,
                            )
                            expect(heading).to_be_focused()
                            for idx in range(4):
                                page.keyboard.press("Tab")
                                expect(sources.nth(idx)).to_be_focused()
                            page.goto(url)
                            expect(page).to_have_url(url)
                            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                            limit = page.locator("#sample-limits").inner_text()
                            self.assertNotEqual(previous, limit)
                            previous = limit
                            button = page.locator("#show-sample")
                            expect(button).to_be_visible()
                            before = page.locator("tbody").inner_text()
                            button.press("Enter")
                            expect(button).to_be_focused()
                            expect(page.locator("#sample-status")).to_have_text(button.get_attribute("data-status"))
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))
                            next_code = list(LANGUAGES)[(list(LANGUAGES).index(code) + 1) % len(LANGUAGES)]
                            page.locator(f'nav a[hreflang="{LANGUAGES[next_code]}"]').press("Enter")
                            expect(page).to_have_url(DESTINATIONS[next_code])
                            expect(page.locator("html")).to_have_attribute("lang", LANGUAGES[next_code])
                            page.locator(f'nav a[hreflang="{lang}"]').press("Enter")
                            expect(page).to_have_url(url)
                            rma = page.locator('section[aria-labelledby="related"] a.rma-example')
                            expect(rma).to_have_count(1)
                            expect(rma).to_have_attribute("hreflang", lang)
                            rma_url = ORIGIN + RMA_PATHS[code] + "#rma-example"
                            expect(rma).to_have_attribute("href", rma_url)
                            expect(page.locator('section[aria-labelledby="related"] a')).to_have_count(6)
                            related = page.locator('section[aria-labelledby="related"] a:not(.warranty-evidence)')
                            expect(related).to_have_count(5)
                            warranty = page.locator('section[aria-labelledby="related"] a.warranty-evidence')
                            expect(warranty).to_have_count(1)
                            warranty_url = ORIGIN + WARRANTY_PATHS[code] + "#warranty-example"
                            expect(warranty).to_have_attribute("href", warranty_url)
                            expect(warranty).to_have_attribute("lang", lang)
                            expect(warranty).to_have_attribute("hreflang", lang)
                            expect(warranty).to_have_attribute("aria-describedby", "warranty-evidence-note")
                            expect(warranty).to_have_text(WARRANTY_COPY[code][0])
                            expect(page.locator("#warranty-evidence-note")).to_have_text(WARRANTY_COPY[code][1])
                            self.assertEqual(urlsplit(warranty_url).query, "")
                            related.nth(1).press("Tab")
                            expect(warranty).to_be_focused()
                            warranty.press("Enter")
                            expect(page).to_have_url(warranty_url)
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", ORIGIN + WARRANTY_PATHS[code])
                            # Scope: Chromium. Verified on all five live Warranty Lens destinations
                            # via the RMA link: the H2 has tabindex="-1" and receives native fragment
                            # focus before the next Tab. Observe activeElement only; never set focus.
                            heading = page.locator("h2#warranty-example")
                            expect(heading).to_have_attribute("tabindex", "-1")
                            page.wait_for_function(
                                'document.activeElement === document.querySelector("h2#warranty-example")',
                                timeout=5000,
                            )
                            self.assertEqual(page.evaluate(
                                '[document.activeElement.tagName, document.activeElement.id]'
                            ), ["H2", "warranty-example"])
                            page.keyboard.press("Tab")
                            following = page.locator("#rma-example-link")
                            expect(following).to_be_focused()
                            expect(following).to_have_attribute("href", rma_url)
                            expect(page).to_have_url(warranty_url)
                            page.go_back()
                            expect(page).to_have_url(url)
                            self.assertEqual(page.locator("tbody").inner_text(), before)
                            self.assertTrue(page.evaluate("localStorage.length === 0 && sessionStorage.length === 0"))

                            staffing = related.nth(2)
                            staffing_url = ORIGIN + STAFFING_PAGES[code]
                            expect(staffing).to_have_attribute("href", STAFFING_LEGACY if code == "en" else staffing_url)
                            self.assertEqual(staffing.get_attribute("hreflang"), None if code == "en" else lang)
                            related.nth(1).press("Tab")
                            expect(warranty).to_be_focused()
                            page.keyboard.press("Tab")
                            expect(staffing).to_be_focused()
                            # English's original external redirect is checked live, not replayed offline.
                            if code != "en":
                                staffing.press("Enter")
                                expect(page).to_have_url(staffing_url)
                                expect(page.locator("html")).to_have_attribute("lang", lang)
                                page.go_back()
                                expect(page).to_have_url(url)
                            related.nth(3).press("Tab")
                            expect(rma).to_be_focused()
                            rma.press("Enter")
                            expect(page).to_have_url(rma_url)
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("h2#rma-example")).to_be_focused()
                            page.go_back()
                            expect(page).to_have_url(url)
                            directory = ORIGIN + f"/zion-app-network/directory-{code}.html"
                            back = page.locator("a.directory-return")
                            expect(back).to_have_attribute("href", directory)
                            back.press("Enter")
                            expect(page).to_have_url(directory)
                            expect(page.locator("html")).to_have_attribute("lang", lang)


if __name__ == "__main__":
    unittest.main(verbosity=2)
