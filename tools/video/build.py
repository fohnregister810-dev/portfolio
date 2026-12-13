"""Пересобрать видео портфолио в стиле сайта «Малахит».

Голос берётся из текущего ролика (assets/video/<name>.mp4), картинка собирается заново
из скриншотов assets/screens/** и вставок tools/video/broll/*.mp4 по конфигу
tools/video/configs/<name>.json (тайминги сегментов, подписи, точка и сила приближения).

Запуск из корня репозитория:
    pip install playwright opencv-python-headless numpy && python -m playwright install chromium
    python tools/video/build.py takt-demo        # один ролик
    python tools/video/build.py all              # все пять
После сборки обновить постер:  ffmpeg -ss 5 -i assets/video/<name>.mp4 -frames:v 1 -c:v libwebp -quality 86 -y assets/video/<name>-poster.webp
(для promo брать кадр -ss 4).

Важно: тайминги сегментов привязаны к озвучке. Меняя порядок или длительность кадров,
проверяйте, что подпись совпадает с тем, что звучит.
"""
import functools, glob, html, http.server, json, os, shutil, subprocess, sys, threading
import numpy as np, cv2
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BUILD = os.path.join(ROOT, "tools", "video", "_build")
PORT = 8767

W, H = 1920, 1080


BASE_CSS = """
<link rel="stylesheet" href="/tools/pdf/base.css">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
body{font-family:var(--sans);color:var(--ink);-webkit-font-smoothing:antialiased;position:relative}
.serif{font-family:var(--serif);font-weight:500;letter-spacing:-.01em}
</style>"""

def page(pg, body, path, transparent=True):
    pg.set_content(f"<!doctype html><html lang=ru><head><meta charset=utf-8>{BASE_CSS}</head><body>{body}</body></html>",
                   wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(150)
    pg.screenshot(path=path, omit_background=transparent)

def esc(s): return html.escape(s)


def render_layers(cfg, out, base_url):
    CX, CY, CW, CH = cfg["card"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(base_url + "/tools/video/blank.html")
        # background: paper + left column static + card frame
        pad = 10
        bg = f"""
    <div style="position:absolute;inset:0;background:var(--paper)"></div>
    <div style="position:absolute;left:72px;top:72px;display:flex;align-items:center;gap:16px">
      <div class="serif" style="width:52px;height:52px;border-radius:6px;background:var(--accent);color:#fff;display:grid;place-items:center;font-weight:600;font-size:30px">Д</div>
      <div><div style="font-weight:600;font-size:26px;line-height:1.15">{esc(cfg['product'])}</div>
      <div style="font-size:18px;color:var(--muted);margin-top:2px">{esc(cfg['product_sub'])}</div></div>
    </div>
    <div style="position:absolute;left:72px;bottom:72px;width:{CX-72-56}px;font-size:17px;line-height:1.45;color:var(--muted)">
      <div style="display:flex;align-items:center;gap:10px;color:var(--ink-2);font-weight:500;margin-bottom:6px">
        <span style="width:9px;height:9px;border-radius:50%;background:var(--accent)"></span>Тестовые данные</div>
      fohnregister810-dev.github.io/portfolio
    </div>
    <div style="position:absolute;left:{CX-pad}px;top:{CY-pad}px;width:{CW+2*pad}px;height:{CH+2*pad}px;background:#fff;border:1px solid var(--rule);border-radius:10px;box-shadow:0 2px 0 rgba(20,24,26,.04),0 40px 80px -40px rgba(20,24,26,.45)"></div>
    """
        page(pg, bg, f"{out}/bg.png", transparent=False)
        shot_idx = [i for i, s in enumerate(cfg["segments"]) if s.get("type", "shot") == "shot"]
        for i, s in enumerate(cfg["segments"]):
            if s.get("type") == "video":
                ov = f"""
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,20,17,0) 45%,rgba(10,20,17,.78) 100%)"></div>
    <div style="position:absolute;left:96px;bottom:110px;width:1300px;color:#fff">
      <div class="serif" style="font-size:78px;line-height:1.04;margin-bottom:20px">{esc(s['title'])}</div>
      <div style="font-size:30px;line-height:1.4;color:#dfe7e2">{esc(s['sub'])}</div>
    </div>
    <div style="position:absolute;right:96px;bottom:118px;font-size:20px;color:#dfe7e2;display:flex;align-items:center;gap:10px">
      <span style="width:9px;height:9px;border-radius:50%;background:#7fbf9f"></span>Дмитрий, портфолио</div>"""
                page(pg, ov, f"{out}/cap_{i}.png")
                continue
            k = shot_idx.index(i); n = len(shot_idx)
            cap = f"""
    <div style="position:absolute;left:72px;top:{CY+CH//2-150}px;width:{CX-72-56}px">
      <div style="font-size:19px;font-weight:500;color:var(--accent);margin-bottom:18px">{k+1} из {n}</div>
      <div class="serif" style="font-size:50px;line-height:1.06;margin-bottom:20px">{esc(s['title'])}</div>
      <div style="font-size:23px;line-height:1.42;color:var(--ink-2)">{esc(s['sub'])}</div>
    </div>"""
            page(pg, cap, f"{out}/cap_{i}.png")
        end = f"""
    <div style="position:absolute;inset:0;background:var(--paper)"></div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:14px;background:var(--accent)"></div>
    <div style="position:absolute;left:220px;top:250px;width:1480px">
      <div style="display:flex;align-items:center;gap:22px;margin-bottom:56px">
        <div class="serif" style="width:84px;height:84px;border-radius:8px;background:var(--accent);color:#fff;display:grid;place-items:center;font-weight:600;font-size:50px">Д</div>
        <div><div style="font-weight:600;font-size:38px;line-height:1.1">Дмитрий</div>
        <div style="font-size:25px;color:var(--muted);margin-top:4px">производство и автоматизация учёта</div></div>
      </div>
      <div class="serif" style="font-size:66px;line-height:1.08;max-width:1300px;margin-bottom:56px">{esc(cfg['end_title'])}</div>
      <div style="display:grid;grid-template-columns:260px 1fr;gap:14px 24px;font-size:27px;line-height:1.35">
        <div style="color:var(--muted)">Портфолио</div><div style="font-weight:500">fohnregister810-dev.github.io/portfolio</div>
        <div style="color:var(--muted)">Резюме</div><div style="font-weight:500">hh.ru, Хабр Карьера</div>
        <div style="color:var(--muted)">Данные</div><div>Все данные в ролике тестовые</div>
      </div>
    </div>"""
        page(pg, end, f"{out}/end.png", transparent=False)
        b.close()
    
    

def compose(cfg, out_dir, audio, out_file):
    FPS = 30
    W, H = 1920, 1080
    CX, CY, CW, CH = cfg["card"]
    dur = cfg["duration"]
    segs = cfg["segments"]
    end_start = cfg["end_start"]
    XF = 0.6      # screenshot crossfade
    CF = 0.28     # caption fade out / fade in (sequential, no overlap)
    
    def rgba(p):
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        return im
    
    bg = cv2.imread(f"{out_dir}/bg.png")[:, :, :3]
    end = cv2.imread(f"{out_dir}/end.png")[:, :, :3]
    
    def over(base, layer):
        a = layer[:, :, 3:4].astype(np.float32) / 255.0
        return (layer[:, :, :3].astype(np.float32) * a + base.astype(np.float32) * (1 - a)).astype(np.uint8)
    
    bg_caps = [over(bg, rgba(f"{out_dir}/cap_{i}.png")) if s.get("type", "shot") == "shot" else None for i, s in enumerate(segs)]
    
    def load_shot(path):
        im = cv2.imread(path)  # BGR
        m = im.mean(axis=(1, 2)); h = im.shape[0]; k = 0
        while k < h // 8 and m[h - 1 - k] < 110:
            k += 1
        strip, im = im[h - k:], im[:h - k]
        h, w = im.shape[:2]
        sh = int(round(strip.shape[0] * CW / strip.shape[1]))
        strip = cv2.resize(strip, (CW, sh), interpolation=cv2.INTER_AREA)
        ca = CW / (CH - sh)
        if abs(w / h - ca) > 0.01:
            if w / h > ca:
                nh = int(round(w / ca)); pad = nh - h
                im = cv2.copyMakeBorder(im, 0, pad, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
            else:
                nw = int(round(h * ca)); pad = nw - w
                im = cv2.copyMakeBorder(im, 0, 0, pad // 2, pad - pad // 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        return im, strip
    
    shots = [load_shot(s["image"]) if s.get("type", "shot") == "shot" else None for s in segs]
    caps_rgba = [rgba(f"{out_dir}/cap_{i}.png") for i in range(len(segs))]
    
    def ease(x):
        x = min(max(x, 0.0), 1.0)
        return x * x * (3 - 2 * x)
    
    def view(i, t):
        s = segs[i]
        im, strip = shots[i]
        AH = CH - strip.shape[0]
        h, w = im.shape[:2]
        t0, t1 = s["start"], s["end"]
        k = ease((t - t0) / max(t1 - t0, 0.1))
        z0, z1 = s.get("z", [1.0, 1.12])
        fx, fy = s.get("focus", [0.5, 0.5])
        z = z0 + (z1 - z0) * k
        cw, ch = w / z, h / z
        cx = w / 2 + (fx * w - w / 2) * k
        cy = h / 2 + (fy * h - h / 2) * k
        x0 = min(max(cx - cw / 2, 0), w - cw)
        y0 = min(max(cy - ch / 2, 0), h - ch)
        sc = CW / cw
        M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
        interp = cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC
        top = cv2.warpAffine(im, M, (CW, AH), flags=interp, borderMode=cv2.BORDER_REPLICATE)
        return np.vstack([top, strip])
    
    def seg_at(t):
        for i, s in enumerate(segs):
            if t < s["end"]:
                return i
        return len(segs) - 1
    
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", audio,
        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
        "-movflags", "+faststart", out_file], stdin=subprocess.PIPE)
    
    nframes = int(round(dur * FPS))
    END_XF = 0.7
    
    def is_vid(i): return segs[i].get("type") == "video"
    
    def vid_frame(i, t):
        s = segs[i]
        k = (t - s["start"]) / max(s["end"] - s["start"], 0.1)
        n = int(round(1 + k * (s["nframes"] - 1)))
        n = max(1, min(n, s["nframes"]))
        return cv2.imread(f'{s["frames"]}/v_{n:05d}.jpg')
    
    def cap_alpha(i, t):
        a = 1.0
        if i + 1 < len(segs) and t > segs[i]["end"] - CF: a = min(a, (segs[i]["end"] - t) / CF)
        if i > 0 and t < segs[i]["start"] + CF: a = min(a, (t - segs[i]["start"]) / CF)
        return max(0.0, min(1.0, a))
    
    def full(i, t, with_cap=True):
        if is_vid(i):
            fr = vid_frame(i, t)
            if with_cap:
                a = cap_alpha(i, t)
                if a > 0:
                    ov = over(fr, caps_rgba[i])
                    fr = ov if a >= 1 else cv2.addWeighted(ov, a, fr, 1 - a, 0)
            return fr
        a = cap_alpha(i, t) if with_cap else 0
        base = bg_caps[i] if a >= 1 else cv2.addWeighted(bg_caps[i], a, bg, 1 - a, 0)
        fr = base.copy()
        fr[CY:CY + CH, CX:CX + CW] = view(i, t)
        return fr
    
    for f in range(nframes):
        t = f / FPS
        if t >= end_start + END_XF:
            frame = end
        else:
            i = seg_at(t)
            nb = i + 1 < len(segs) and t > segs[i]["end"] - XF / 2
            pb = i > 0 and t < segs[i]["start"] + XF / 2
            j = i + 1 if nb else (i - 1 if pb else None)
            if j is None:
                frame = full(i, t)
            else:
                lo, hi = (i, j) if j > i else (j, i)
                bnd = segs[lo]["end"]
                a = ease((t - (bnd - XF / 2)) / XF)
                if not is_vid(lo) and not is_vid(hi):
                    # card crossfade, caption sequential
                    frame = full(i, t)
                    v = cv2.addWeighted(view(lo, t), 1 - a, view(hi, t), a, 0)
                    frame[CY:CY + CH, CX:CX + CW] = v
                else:
                    frame = cv2.addWeighted(full(lo, t), 1 - a, full(hi, t), a, 0)
            if t >= end_start:
                a = ease((t - end_start) / END_XF)
                frame = cv2.addWeighted(frame, 1 - a, end, a, 0)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    print("готово:", out_file, ff.returncode)
    


def build(name, base_url):
    cfg = json.load(open(os.path.join(ROOT, "tools/video/configs", name + ".json"), encoding="utf-8"))
    out = os.path.join(BUILD, name); os.makedirs(out, exist_ok=True)
    for s in cfg["segments"]:
        if "image" in s: s["image"] = os.path.join(ROOT, s["image"])
    for i, s in enumerate(cfg["segments"]):
        if s.get("type") == "video":
            d = os.path.join(out, f"clip_{i}"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, s["clip"]), "-q:v", "3", f"{d}/v_%05d.jpg"], check=True)
            s["frames"] = d; s["nframes"] = len(glob.glob(f"{d}/v_*.jpg"))
    target = os.path.join(ROOT, cfg["output"])
    audio = os.path.join(out, "voice.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", target, "-vn", "-c:a", "copy", audio], check=True)
    render_layers(cfg, out, base_url)
    tmp = os.path.join(out, "out.mp4")
    compose(cfg, out, audio, tmp)
    shutil.move(tmp, target)


if __name__ == "__main__":
    names = sys.argv[1:] or ["all"]
    if names == ["all"]:
        names = ["promo", "takt-demo", "zayavki-demo", "uchet-demo", "evm-demo"]
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    for n in names:
        build(n, f"http://127.0.0.1:{PORT}")
    httpd.shutdown()
