"""Собрать PDF-портфолио и обложку для ссылок (Open Graph).

Запуск из корня репозитория:
    pip install playwright && python -m playwright install chromium
    python tools/pdf/build.py

Результат: assets/portfolio-dmitry.pdf (A4, 6 стр.) и assets/og-cover.png (1200x630).
Тексты правятся в tools/pdf/portfolio-pdf.html и tools/pdf/og-cover.html.
"""
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8766


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    httpd = serve()
    base = f"http://127.0.0.1:{PORT}/tools/pdf"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(f"{base}/portfolio-pdf.html")
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        over = pg.evaluate("[...document.querySelectorAll('.page')].map(s=>s.scrollHeight-s.clientHeight)")
        if any(o > 10 for o in over):
            print("ВНИМАНИЕ: текст не помещается на страницах (px):", over)
        pg.pdf(path=os.path.join(ROOT, "assets/portfolio-dmitry.pdf"), format="A4",
               print_background=True, prefer_css_page_size=True)
        og = b.new_page(viewport={"width": 1200, "height": 630})
        og.goto(f"{base}/og-cover.html")
        og.wait_for_load_state("networkidle")
        og.evaluate("document.fonts.ready")
        og.wait_for_timeout(300)
        og.screenshot(path=os.path.join(ROOT, "assets/og-cover.png"))
        b.close()
    httpd.shutdown()
    print("готово: assets/portfolio-dmitry.pdf, assets/og-cover.png")


if __name__ == "__main__":
    main()
