# -*- coding: utf-8 -*-
"""Собрать PDF-портфолио и OG-обложку через локальный Chrome headless.

Запуск из корня репозитория:
    python tools/pdf/build.py

Нужны: установленный Chrome и запущенный локальный сервер:
    python -m http.server 8765 --directory .
Скрипт сам поднимает сервер на 8766, если порт свободен.
"""
import functools
import http.server
import os
import shutil
import subprocess
import tempfile
import threading
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PORT = 8766
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    shutil.which("chrome"),
    shutil.which("chromium"),
    shutil.which("google-chrome"),
]


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    chrome = next((p for p in CHROME_CANDIDATES if p and os.path.exists(p)), None)
    if not chrome:
        raise SystemExit("Chrome/Edge не найден. Укажите путь в CHROME_CANDIDATES.")

    httpd = serve()
    base = f"http://127.0.0.1:{PORT}/tools/pdf"
    pdf = os.path.join(ROOT, "assets", "portfolio-dmitry.pdf")
    og = os.path.join(ROOT, "assets", "og-cover.png")
    profile = tempfile.mkdtemp(prefix="portfolio-chrome-")

    def run(*args):
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                        f"--user-data-dir={profile}", *args], check=True)

    try:
        run("--no-pdf-header-footer", "--virtual-time-budget=6000",
            f"--print-to-pdf={pdf}", f"{base}/portfolio-pdf.html")
        run("--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630",
            "--virtual-time-budget=6000", f"--screenshot={og}", f"{base}/og-cover.html")
    finally:
        httpd.shutdown()
        shutil.rmtree(profile, ignore_errors=True)

    print("готово:", pdf, og)


if __name__ == "__main__":
    main()
