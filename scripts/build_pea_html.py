# -*- coding: utf-8 -*-
"""
豌豆绿 2.0 网页版生成器（单色呼吸感排版 + 行内样式，直接复制到微信公众号不丢格式）
特性：
- 16px 正文 / 2 倍行高 / 1.2px 字距 / 2em 呼吸感段距 / 两端对齐
- 章节标题与步骤标题采用单色豌豆绿实心胶囊（跨行自动保持圆角 padding）
- 行内重点采用纯豌豆绿 #2E8B47 半粗体，无杂乱荧光底色
- 引用块与围栏代码块（提示词/命令）渲染为虚线浅绿底 + 限高滚动卡片，紧跟图片时自动 8px 紧密配对
- 正文配图采用扁平 1.5px #BFE0C8 细框 + 8px 圆角 + 零阴影
- 顶部带 4 标题一键切换、复制当前标题、一键复制带样式正文按钮
"""
import argparse
import html
import pathlib
import re

STYLE_P = (
    "margin:2em 0;font-size:16px;line-height:2;letter-spacing:1.2px;"
    "color:#3A3A3A;text-align:justify;text-align-last:left;word-break:break-word;"
)
STYLE_H2 = (
    "margin:44px 0 18px 0;padding:0;font-size:19px;font-weight:700;"
    "line-height:1.9;letter-spacing:1px;text-align:left;"
)
STYLE_H2_SPAN = (
    "display:inline;background-color:#2E8B47;color:#FFFFFF;border-radius:4px;"
    "padding:0.12em 0.44em;-webkit-box-decoration-break:clone;box-decoration-break:clone;"
)
STYLE_H3 = (
    "margin:30px 0 14px 0;padding:0;font-size:17px;font-weight:700;"
    "line-height:1.85;letter-spacing:0.8px;text-align:left;"
)
STYLE_H3_SPAN = (
    "display:inline;background-color:#3FA358;color:#FFFFFF;border-radius:4px;"
    "padding:0.1em 0.4em;-webkit-box-decoration-break:clone;box-decoration-break:clone;"
)
STYLE_STRONG = "color:#2E8B47;font-weight:600;"
STYLE_CODE_INLINE = (
    "background-color:#F2FAF3;color:#1F6B33;padding:2px 6px;border-radius:4px;"
    "font-size:14px;font-family:Consolas,monospace;letter-spacing:0;"
)
STYLE_LINK = "color:#2E8B47;text-decoration:underline;word-break:break-all;"
STYLE_CARD = (
    "background-color:#F8FCF9;border:1.5px dashed #B5DFC0;border-radius:8px;"
    "padding:12px 16px;font-size:13px;font-weight:400;line-height:1.8;letter-spacing:0.2px;"
    "color:#5C6660;white-space:pre-wrap;word-break:break-word;overflow-wrap:anywhere;"
    "max-height:230px;overflow-y:auto;box-shadow:none;"
)
STYLE_IMG_HERO = (
    "display:block;max-width:100%;height:auto;border:none;border-radius:8px;"
    "box-shadow:none;margin:0 auto 40px auto;"
)
STYLE_IMG_BODY = (
    "display:block;max-width:100%;height:auto;border:1.5px solid #BFE0C8;border-radius:8px;"
    "box-shadow:none;margin:34px auto 40px auto;"
)
STYLE_IMG_PAIRED = (
    "display:block;max-width:100%;height:auto;border:1.5px solid #BFE0C8;border-radius:8px;"
    "box-shadow:none;margin:34px auto 0 auto;"
)
STYLE_LIST = "margin:1.4em 0;padding-left:1.5em;color:#3A3A3A;"
STYLE_LI = "margin:10px 0;font-size:16px;line-height:1.95;letter-spacing:1px;color:#3A3A3A;"


def inline_md(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="{STYLE_STRONG}">\1</strong>', text)
    text = re.sub(r"`([^`]+?)`", rf'<code style="{STYLE_CODE_INLINE}">\1</code>', text)
    text = re.sub(
        r"\[([^\]]+?)\]\((https?://[^\)]+?)\)",
        rf'<a href="\2" target="_blank" style="{STYLE_LINK}">\1</a>',
        text,
    )
    text = re.sub(
        r"(?<![\"'>])(https?://[^\s<]+)",
        rf'<a href="\1" target="_blank" style="{STYLE_LINK}">\1</a>',
        text,
    )
    return text


def md_to_blocks(md_text: str) -> tuple[str, list[dict]]:
    lines = md_text.splitlines()
    title = "文章标题"
    blocks: list[dict] = []
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        s = raw.strip()
        if not s:
            i += 1
            continue
        if s.startswith("# ") and title == "文章标题":
            title = s[2:].strip()
            i += 1
            continue
        if s == "---":
            blocks.append({"type": "spacer"})
            i += 1
            continue
        if s.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            if i < n:
                i += 1
            blocks.append({"type": "prompt", "text": "\n".join(buf).strip()})
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^\)]+)\)$", s)
        if m_img:
            blocks.append({"type": "img", "alt": m_img.group(1), "src": m_img.group(2)})
            i += 1
            continue
        if s.startswith("## "):
            blocks.append({"type": "h2", "text": s[3:].strip()})
            i += 1
            continue
        if s.startswith("### "):
            blocks.append({"type": "h3", "text": s[4:].strip()})
            i += 1
            continue
        if s.startswith("> "):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            blocks.append({"type": "quote", "text": "\n".join(q_lines)})
            continue
        if s.startswith("- ") or s.startswith("* "):
            items = []
            while i < n and (lines[i].strip().startswith("- ") or lines[i].strip().startswith("* ")):
                items.append(lines[i].strip()[2:].strip())
                i += 1
            blocks.append({"type": "ul", "items": items})
            continue
        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            blocks.append({"type": "ol", "items": items})
            continue
        blocks.append({"type": "p", "text": s})
        i += 1

    return title, blocks


def render_blocks(blocks: list[dict]) -> str:
    out = []
    img_count = 0
    total = len(blocks)

    for idx, blk in enumerate(blocks):
        t = blk["type"]
        nxt = blocks[idx + 1]["type"] if idx + 1 < total else None
        prev = blocks[idx - 1]["type"] if idx > 0 else None

        if t == "spacer":
            # 去掉生硬水平分割线，仅保留柔和留白
            out.append('<section style="height:8px;margin:8px 0;"></section>')
        elif t == "h2":
            out.append(f'<h2 style="{STYLE_H2}"><span style="{STYLE_H2_SPAN}">{inline_md(blk["text"])}</span></h2>')
        elif t == "h3":
            out.append(f'<h3 style="{STYLE_H3}"><span style="{STYLE_H3_SPAN}">{inline_md(blk["text"])}</span></h3>')
        elif t == "img":
            alt, src = html.escape(blk["alt"]), html.escape(blk["src"])
            if img_count == 0:
                st = STYLE_IMG_HERO
            elif nxt in ("prompt", "quote", "img"):
                st = STYLE_IMG_PAIRED
            else:
                st = STYLE_IMG_BODY
            img_count += 1
            out.append(f'<img src="{src}" alt="{alt}" style="{st}" />')
        elif t == "prompt":
            margin = "margin:8px 0 32px 0;" if prev == "img" else "margin:24px 0 32px 0;"
            out.append(
                f'<section style="width:100%;{margin}">'
                f'<section style="{STYLE_CARD}">{html.escape(blk["text"])}</section></section>'
            )
        elif t == "quote":
            margin = "margin:8px 0 32px 0;" if prev == "img" else "margin:24px 0 32px 0;"
            body = "<br/>".join(inline_md(line) for line in blk["text"].splitlines())
            out.append(
                f'<section style="width:100%;{margin}">'
                f'<section style="{STYLE_CARD}">{body}</section></section>'
            )
        elif t == "ul":
            lis = "".join(f'<li style="{STYLE_LI}">{inline_md(it)}</li>' for it in blk["items"])
            out.append(f'<ul style="{STYLE_LIST}">{lis}</ul>')
        elif t == "ol":
            lis = "".join(f'<li style="{STYLE_LI}">{inline_md(it)}</li>' for it in blk["items"])
            out.append(f'<ol style="{STYLE_LIST}">{lis}</ol>')
        elif t == "p":
            out.append(f'<p style="{STYLE_P}">{inline_md(blk["text"])}</p>')

    return "\n      ".join(out)


def main():
    ap = argparse.ArgumentParser(description="Build Pea-Green 2.0 interactive HTML from 文章终稿.md")
    ap.add_argument("--md", required=True, help="Path to 文章终稿.md")
    ap.add_argument("--out", required=True, help="Path to output HTML")
    ap.add_argument("--alt", action="append", default=[], help="Alternative titles (repeatable, up to 3)")
    args = ap.parse_args()

    md_raw = pathlib.Path(args.md).read_text(encoding="utf-8")
    md_main = re.split(r"\r?\n---\r?\n\r?\n>\s*\*\*附：", md_raw)[0]
    main_title, blocks = md_to_blocks(md_main)
    body_html = render_blocks(blocks)
    titles = [main_title] + [t for t in args.alt if t.strip() and t.strip() != main_title]

    title_buttons = "\n      ".join(
        f'<button class="title-opt{" active" if i == 0 else ""}" onclick="pickTitle(this)">{i + 1}. {html.escape(t)}</button>'
        for i, t in enumerate(titles)
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(main_title)} - 豌豆绿 2.0</title>
  <style>
    body {{ margin:0; padding:28px 16px 64px; background:#f4f7f5; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
    .toolbar {{ max-width:677px; margin:0 auto 20px; display:flex; flex-direction:column; gap:12px; padding:16px 18px; background:#fff; border:1px solid #d4e8da; border-radius:12px; }}
    .toolbar-row {{ display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .toolbar-title {{ font-size:14px; font-weight:700; color:#1f4e29; }}
    .btn-group {{ display:flex; gap:8px; flex-wrap:wrap; }}
    .copy-btn {{ background:#2e8b47; color:#fff; border:none; border-radius:8px; padding:8px 14px; font-size:13.5px; font-weight:700; cursor:pointer; }}
    .copy-btn.secondary {{ background:#f2faf3; color:#1f4e29; border:1px solid #52b768; }}
    .title-picker {{ display:flex; flex-direction:column; gap:6px; padding-top:8px; border-top:1px dashed #cde6d2; }}
    .picker-label {{ font-size:12.5px; color:#2e8b47; font-weight:700; }}
    .title-opt {{ text-align:left; background:#f8fcf9; border:1px solid #d4e8da; color:#3a3a3a; border-radius:8px; padding:8px 12px; font-size:13.5px; cursor:pointer; }}
    .title-opt.active {{ background:#ebf7ee; border-color:#2e8b47; color:#1f4e29; font-weight:700; }}
    .sheet {{ max-width:677px; margin:0 auto; background:#fff; border-radius:10px; border:1px solid #e6efe8; padding:26px 24px 36px; }}
  </style>
</head>
<body>
  <div class="toolbar">
    <div class="toolbar-row">
      <div class="toolbar-title">豌豆绿 2.0 呼吸感排版（行内样式，直接复制到公众号不丢格式）</div>
      <div class="btn-group">
        <button class="copy-btn secondary" id="copy-title-btn" onclick="copyCurrentTitle()">复制当前标题</button>
        <button class="copy-btn" id="copy-body-btn" onclick="copyArticle()">一键复制带样式正文</button>
      </div>
    </div>
    <div class="title-picker">
      <div class="picker-label">点击切换文章标题（仅用于公众号标题栏，正文复制自动跳过顶部主标题）：</div>
      {title_buttons}
    </div>
  </div>
  <div class="sheet">
    <h1 id="article-h1" style="font-size:22px;line-height:1.45;font-weight:700;color:#222;margin:0 0 28px 0;padding-bottom:14px;border-bottom:1px solid #e6efe8;">{html.escape(main_title)}</h1>
    <section id="output" style="font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:16px;line-height:2;letter-spacing:1.2px;color:#3A3A3A;">
      {body_html}
    </section>
  </div>
  <script>
    function pickTitle(btn) {{
      document.querySelectorAll(".title-opt").forEach(el => el.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("article-h1").textContent = btn.textContent.replace(/^\\d+\\.\\s*/, "");
    }}
    function copyCurrentTitle() {{
      navigator.clipboard.writeText(document.getElementById("article-h1").textContent).then(() => {{
        const btn = document.getElementById("copy-title-btn");
        btn.textContent = "已复制标题 ✓";
        setTimeout(() => btn.textContent = "复制当前标题", 2000);
      }});
    }}
    function copyArticle() {{
      const el = document.getElementById("output");
      const range = document.createRange();
      range.selectNodeContents(el);
      const sel = window.getSelection();
      sel.removeAllRanges(); sel.addRange(range);
      document.execCommand("copy");
      sel.removeAllRanges();
      const btn = document.getElementById("copy-body-btn");
      btn.textContent = "已复制正文，去公众号粘贴即可 ✓";
      setTimeout(() => btn.textContent = "一键复制带样式正文", 2500);
    }}
  </script>
</body>
</html>"""

    pathlib.Path(args.out).write_text(html_doc, encoding="utf-8")
    print(f"Generated Pea-Green 2.0 HTML: {args.out}")


if __name__ == "__main__":
    main()
