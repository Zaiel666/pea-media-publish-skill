# -*- coding: utf-8 -*-
"""
豌豆IP 全平台封面自动生成工具（Skill 通用版）
支持 4 种自适应版式：
  - right      : 左文右图（人物在右、左侧留白）
  - left       : 左图右文（人物在左、右侧留白）
  - top-center : 上文下图（人物居中沉底、上方居中放标题）
  - behind     : 杂志穿插风（背景 -> 居中超大标题 -> 透明前景豌豆IP）

一次输出 6 种主流比例 × 2 套风格（纯图无字 + 豌豆绿海报）= 12 张封面图：
  2.35:1 (1410x600)、16:9 (1280x720)、4:3 (1200x900)、
  3:4 (1200x1600)、9:16 (1080x1920)、1:1 (1080x1080)
"""
import argparse
import base64
import io
import os
import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def resolve_chrome_path() -> str | None:
    for p in CHROME_CANDIDATES:
        if p and pathlib.Path(p).exists():
            return p
    return None

SPECS = [
    ("01_公众号头条_2.35比1", "2.35:1", 1410, 600, "landscape"),
    ("02_通用横版_16比9",     "16:9",   1280, 720, "landscape"),
    ("03_横版卡片_4比3",      "4:3",    1200, 900, "landscape"),
    ("04_小红书小绿书_3比4",   "3:4",    1200, 1600, "portrait"),
    ("05_抖音视频号竖屏_9比16","9:16",   1080, 1920, "portrait"),
    ("06_公众号次条方图_1比1", "1:1",    1080, 1080, "portrait"),
]


def to_data_uri(path: pathlib.Path, mime: str = "image/jpeg") -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def extract_fg_data_uri(src_path: pathlib.Path) -> str:
    """为 behind（字在人物后）模式准备透明前景 PNG：优先 rembg，无则用浅底柔边抠图。"""
    try:
        from rembg import remove  # type: ignore
        out_bytes = remove(src_path.read_bytes())
        return "data:image/png;base64," + base64.b64encode(out_bytes).decode("ascii")
    except Exception:
        im = Image.open(src_path).convert("RGBA")
        px = im.load()
        w, h = im.size
        # 采样四角平均浅底色
        corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
        bg_r = sum(c[0] for c in corners) / 4
        bg_g = sum(c[1] for c in corners) / 4
        bg_b = sum(c[2] for c in corners) / 4
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                dist = ((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2) ** 0.5
                if dist < 24:
                    px[x, y] = (r, g, b, 0)
                elif dist < 44:
                    alpha = int((dist - 24) / 20 * 255)
                    px[x, y] = (r, g, b, alpha)
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_html(
    w: int, h: int, orientation: str, ratio_label: str,
    img_uri: str, fg_uri: str, layout: str, with_text: bool,
    badge: str, t1: str, t2: str, sub: str
) -> str:
    mask_css = ""
    fg_html = ""
    grad = "none"
    text_box_css = ""
    h1_size, sub_size, badge_size = 46, 22, 18

    if not with_text:
        bg_size = "cover"
        if layout == "left":
            bg_pos = "left center" if orientation == "landscape" else "center 65%"
        elif layout == "right":
            bg_pos = "right center" if orientation == "landscape" else "center 65%"
        else:
            bg_pos = "center center" if orientation == "landscape" else "center 65%"
    elif layout == "behind":
        # 杂志三层穿插风：背景 -> 居中大字 -> 透明前景豌豆IP
        bg_size = "cover"
        bg_pos = "center center"
        grad = "radial-gradient(circle at 50% 42%, rgba(242,250,243,0.94) 0%, rgba(220,235,214,0.88) 70%, rgba(205,228,198,0.95) 100%)"
        if orientation == "landscape":
            text_box_css = "left:50%; top:18%; transform:translateX(-50%); width:90%; text-align:center; align-items:center;"
            h1_size = 60 if ratio_label == "2.35:1" else 56
            sub_size, badge_size = 24, 19
            fg_css = "height:82%; width:auto; bottom:0; left:50%; transform:translateX(-50%);"
        else:
            text_box_css = "left:50%; top:12%; transform:translateX(-50%); width:92%; text-align:center; align-items:center;"
            h1_size = 68 if ratio_label != "1:1" else 56
            sub_size, badge_size = 26, 20
            fg_css = "height:66%; width:auto; bottom:0; left:50%; transform:translateX(-50%);"
        fg_html = f'<img class="fg-ip" src="{fg_uri}" style="{fg_css}" />'
    elif orientation == "landscape":
        if ratio_label in ("2.35:1", "16:9") and layout in ("right", "left"):
            is_right = (layout == "right")
            side_x = "left: 3.5%;" if is_right else "right: 3.5%;"
            bg_pos = "right center" if is_right else "left center"
            bg_size = "auto 110%" if ratio_label == "2.35:1" else "cover"
            g_dir = "90deg" if is_right else "270deg"
            grad = f"linear-gradient({g_dir}, rgba(229,238,223,0.98) 0%, rgba(229,238,223,0.90) 42%, rgba(229,238,223,0.0) 62%)"
            text_box_css = f"{side_x} top:50%; transform:translateY(-50%); width:46.5%; text-align:center; align-items:center;"
            h1_size = 44 if ratio_label == "2.35:1" else 42
            sub_size = 22 if ratio_label == "2.35:1" else 20
            badge_size = 18
        else:
            # 4:3 或 top-center 横版：文字顶部居中，底图沉底
            text_box_css = "left:50%; top:5%; transform:translateX(-50%); width:92%; text-align:center; align-items:center;"
            h1_size, sub_size, badge_size = 48, 22, 18
            bg_size = "100% auto"
            bg_pos = "center bottom"
            grad = "linear-gradient(180deg, rgba(229,238,223,1) 0%, rgba(229,238,223,0.97) 28%, rgba(229,238,223,0.0) 44%)"
    else:
        # 竖版 3:4 / 9:16 / 1:1：统一上方居中排版，人物稳居下方
        if ratio_label == "9:16":
            text_box_css = "left:50%; top:10%; transform:translateX(-50%); width:88%; text-align:center; align-items:center;"
            h1_size, sub_size, badge_size = 64, 28, 22
            bg_size, bg_pos = "100% auto", "center bottom"
            grad = "linear-gradient(180deg, rgba(229,238,223,1) 0%, rgba(229,238,223,0.96) 32%, rgba(229,238,223,0.0) 52%)"
        elif ratio_label == "3:4":
            text_box_css = "left:50%; top:6.5%; transform:translateX(-50%); width:90%; text-align:center; align-items:center;"
            h1_size, sub_size, badge_size = 64, 28, 22
            bg_size, bg_pos = "cover", "center bottom"
            grad = "linear-gradient(180deg, rgba(229,238,223,0.96) 0%, rgba(229,238,223,0.84) 24%, rgba(229,238,223,0.0) 42%)"
        else:
            text_box_css = "left:50%; top:4.5%; transform:translateX(-50%); width:92%; text-align:center; align-items:center;"
            h1_size, sub_size, badge_size = 50, 22, 18
            bg_size, bg_pos = "62% auto", "center bottom"
            mask_css = "-webkit-mask-image: linear-gradient(90deg, transparent 15%, #000 28%, #000 72%, transparent 85%), linear-gradient(180deg, transparent 22%, #000 42%, #000 100%); -webkit-mask-composite: source-in;"
            grad = "linear-gradient(180deg, rgba(229,238,223,1) 0%, rgba(229,238,223,0.96) 28%, rgba(229,238,223,0.0) 42%)"

    text_html = ""
    if with_text:
        bg_layer = '<div class="bg-soft"></div>' if layout == "behind" else '<div class="bg-photo"></div>'
        text_html = f"""
        <div class="overlay-grad"></div>
        <div class="text-box">
          <div class="badge">{badge}</div>
          <h1 class="title">
            <span>{t1}</span>
            <span class="accent">{t2}</span>
          </h1>
          <div class="sub">{sub}</div>
        </div>
        {fg_html}
        """
    else:
        bg_layer = '<div class="bg-photo"></div>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px; height: {h}px; overflow: hidden;
    background: #e5eedf;
    font-family: "Microsoft YaHei", "PingFang SC", -apple-system, sans-serif;
  }}
  .canvas {{ position: relative; width: {w}px; height: {h}px; background: linear-gradient(180deg, #e5eedf 0%, #dce4d2 100%); }}
  .bg-photo {{
    position: absolute; inset: 0;
    background-image: url("{img_uri}");
    background-repeat: no-repeat;
    background-size: {bg_size};
    background-position: {bg_pos};
    {mask_css}
  }}
  .bg-soft {{
    position: absolute; inset: 0;
    background-image: url("{img_uri}");
    background-size: cover; background-position: center;
    filter: blur(18px) brightness(1.06); opacity: 0.35;
  }}
  .overlay-grad {{ position: absolute; inset: 0; background: {grad}; z-index: 1; pointer-events: none; }}
  .text-box {{ position: absolute; display: flex; flex-direction: column; gap: 14px; z-index: 2; {text_box_css} }}
  .fg-ip {{ position: absolute; z-index: 3; pointer-events: none; filter: drop-shadow(0 14px 28px rgba(31,78,41,0.18)); }}
  .badge {{
    display: inline-block; padding: 8px 22px; border-radius: 999px;
    background: #f2faf3; border: 2px solid #52b768; color: #1f4e29;
    font-size: {badge_size}px; font-weight: 800; letter-spacing: 0.6px;
    box-shadow: 0 6px 18px rgba(31, 78, 41, 0.12);
  }}
  .title {{
    display: flex; flex-direction: column; gap: 8px;
    font-size: {h1_size}px; line-height: 1.22; font-weight: 900; color: #1a3f22;
    text-shadow: 0 3px 14px rgba(255, 255, 255, 0.85); letter-spacing: 1px;
  }}
  .title .accent {{
    display: inline-block; align-self: center;
    background: linear-gradient(135deg, #1f6b33 0%, #3aa353 100%);
    color: #ffffff; padding: 6px 24px 9px; border-radius: 14px;
    text-shadow: none; box-shadow: 0 10px 26px rgba(31, 78, 41, 0.24);
  }}
  .sub {{
    display: inline-block; padding: 8px 20px; border-radius: 10px;
    background: rgba(255, 255, 255, 0.88); border: 1.5px solid #cde6d2;
    color: #266b35; font-size: {sub_size}px; font-weight: 700; letter-spacing: 0.5px;
    box-shadow: 0 4px 12px rgba(31, 78, 41, 0.08);
  }}
</style>
</head>
<body>
  <div class="canvas">
    {bg_layer}
    {text_html}
  </div>
</body>
</html>"""


def main():
    ap = argparse.ArgumentParser(description="Generate 12 multi-platform Pea-green covers.")
    ap.add_argument("--land", required=True, help="Path to 16:9 landscape Pea base image")
    ap.add_argument("--port", required=True, help="Path to 3:4 portrait Pea base image")
    ap.add_argument("--fg", default="", help="Optional transparent PNG foreground for layout=behind")
    ap.add_argument("--layout", choices=["right", "left", "top-center", "behind"], default="right")
    ap.add_argument("--badge", required=True)
    ap.add_argument("--t1", required=True)
    ap.add_argument("--t2", required=True)
    ap.add_argument("--sub", required=True)
    ap.add_argument("--out", required=True, help="Output folder for 12 covers")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    land_uri = to_data_uri(pathlib.Path(args.land))
    port_uri = to_data_uri(pathlib.Path(args.port))

    fg_land_uri = fg_port_uri = ""
    if args.layout == "behind":
        if args.fg:
            fg_land_uri = fg_port_uri = to_data_uri(pathlib.Path(args.fg), "image/png")
        else:
            fg_land_uri = extract_fg_data_uri(pathlib.Path(args.land))
            fg_port_uri = extract_fg_data_uri(pathlib.Path(args.port))

    with sync_playwright() as p:
        exe = resolve_chrome_path()
        browser = p.chromium.launch(executable_path=exe, headless=True) if exe else p.chromium.launch(headless=True)
        for prefix, ratio_label, w, h, orientation in SPECS:
            img_uri = land_uri if orientation == "landscape" else port_uri
            fg_uri = fg_land_uri if orientation == "landscape" else fg_port_uri
            for with_text, group in [(False, "纯图无字"), (True, "豌豆绿海报")]:
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                html = build_html(
                    w, h, orientation, ratio_label, img_uri, fg_uri,
                    args.layout, with_text, args.badge, args.t1, args.t2, args.sub
                )
                page.set_content(html, wait_until="load")
                out_path = out_dir / f"{group}_{prefix}_{w}x{h}.jpg"
                page.screenshot(path=str(out_path), type="jpeg", quality=94)
                page.close()
                print(f"Generated: {out_path.name}")
        browser.close()


if __name__ == "__main__":
    main()
