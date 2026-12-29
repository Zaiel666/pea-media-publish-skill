# -*- coding: utf-8 -*-
"""
将 文章终稿.md 转换为带「豌豆绿主题 + 4 标题一键切换 + 一键复制正文」的离线 HTML 网页版。
"""
import argparse
import html
import pathlib
import re


def inline_md(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+?)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+?)\]\((https?://[^\)]+?)\)", r'<a href="\2" target="_blank">\1</a>', text)
    text = re.sub(r"(?<![\"'>])(https?://[^\s<]+)", r'<a href="\1" target="_blank">\1</a>', text)
    return text


def md_to_body_html(md_text: str) -> tuple[str, str]:
    lines = md_text.splitlines()
    title = "文章标题"
    out = []
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    for raw in lines:
        s = raw.strip()
        if not s:
            close_lists()
            continue
        if s.startswith("# ") and title == "文章标题":
            title = s[2:].strip()
            continue
        if s == "---":
            close_lists()
            out.append("<hr />")
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^\)]+)\)$", s)
        if m_img:
            close_lists()
            alt, src = html.escape(m_img.group(1)), html.escape(m_img.group(2))
            out.append(f'<img src="{src}" alt="{alt}" />')
            continue
        if s.startswith("## "):
            close_lists()
            out.append(f"<h2>{inline_md(s[3:].strip())}</h2>")
            continue
        if s.startswith("### "):
            close_lists()
            out.append(f"<h2>{inline_md(s[4:].strip())}</h2>")
            continue
        if s.startswith("> "):
            close_lists()
            out.append(f"<blockquote><p>{inline_md(s[2:].strip())}</p></blockquote>")
            continue
        if s.startswith("- ") or s.startswith("* "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(s[2:].strip())}</li>")
            continue
        m_ol = re.match(r"^\d+\.\s+(.+)$", s)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1).strip())}</li>")
            continue
        close_lists()
        out.append(f"<p>{inline_md(s)}</p>")

    close_lists()
    return title, "\n      ".join(out)


def main():
    ap = argparse.ArgumentParser(description="Build interactive Pea-green HTML from 文章终稿.md")
    ap.add_argument("--md", required=True, help="Path to 文章终稿.md")
    ap.add_argument("--out", required=True, help="Path to output HTML")
    ap.add_argument("--alt", action="append", default=[], help="Alternative titles (repeatable, up to 3)")
    args = ap.parse_args()

    md_raw = pathlib.Path(args.md).read_text(encoding="utf-8")
    # 剔除文末备选标题附注块（若存在）
    md_main = re.split(r"\r?\n---\r?\n\r?\n>\s*\*\*附：", md_raw)[0]
    main_title, body_html = md_to_body_html(md_main)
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
  <title>{html.escape(main_title)} - 豌豆绿主题版</title>
  <style>
    body {{ margin:0; padding:28px 16px 60px; background:#f3f7f4; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; }}
    .toolbar {{ max-width:720px; margin:0 auto 18px; display:flex; flex-direction:column; gap:12px; padding:16px 18px; background:#fff; border:1px solid #d5ead9; border-radius:12px; box-shadow:0 4px 16px rgba(31,78,41,0.06); }}
    .toolbar-row {{ display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
    .toolbar-title {{ font-size:14px; font-weight:700; color:#1f4e29; }}
    .btn-group {{ display:flex; gap:8px; flex-wrap:wrap; }}
    .copy-btn {{ background:#2e8b47; color:#fff; border:none; border-radius:8px; padding:8px 14px; font-size:13.5px; font-weight:700; cursor:pointer; }}
    .copy-btn.secondary {{ background:#f2faf3; color:#1f4e29; border:1px solid #52b768; }}
    .title-picker {{ display:flex; flex-direction:column; gap:6px; padding-top:8px; border-top:1px dashed #cde6d2; }}
    .picker-label {{ font-size:12.5px; color:#266b35; font-weight:700; }}
    .title-opt {{ text-align:left; background:#f7fbf8; border:1px solid #cde6d2; color:#2c2c2c; border-radius:8px; padding:8px 12px; font-size:13.5px; cursor:pointer; }}
    .title-opt.active {{ background:#e6f6e9; border-color:#2e8b47; color:#1f4e29; font-weight:700; }}
    .sheet {{ max-width:720px; margin:0 auto; background:#fff; border-radius:12px; box-shadow:0 8px 30px rgba(31,78,41,0.08); padding:24px 26px; }}
    #output {{ background:#fff; padding:20px; border-radius:8px; font-size:15.5px; line-height:1.82; color:#24292f; letter-spacing:0.4px; }}
    #output h1 {{ font-size:22px; line-height:1.45; font-weight:800; color:#1b4324; margin:0 0 18px; padding-bottom:12px; border-bottom:1.5px solid #e2f2e5; }}
    #output h2 {{ display:block; text-align:left; font-size:17px; font-weight:700; color:#1b4324; border-left:3.5px solid #3fa358; background:#f5fbf6; padding:7px 14px; margin:30px 0 16px; border-radius:0 6px 6px 0; }}
    #output p {{ margin:15px 0; }}
    #output strong {{ color:#1f6b33; font-weight:700; }}
    #output blockquote {{ border-left:3px solid #82cf92; background:#f8fcf9; color:#57606a; padding:10px 14px; margin:18px 0; border-radius:4px; font-size:14.5px; }}
    #output blockquote > p {{ color:#57606a; font-size:14.5px; margin:0; }}
    #output li {{ margin:8px 0; }}
    #output hr {{ border:none; border-top:1px solid #e6efe8; margin:28px 0; }}
    #output img {{ display:block; max-width:100%; height:auto; margin:18px auto; border-radius:8px; border:1px solid #e6efe8; box-shadow:0 4px 14px rgba(0,0,0,0.05); }}
    #output code {{ background:#f2faf3; color:#1f4e29; padding:2px 6px; border-radius:4px; font-size:14px; }}
    #output a {{ color:#266b35; word-break:break-all; }}
  </style>
</head>
<body>
  <div class="toolbar">
    <div class="toolbar-row">
      <div class="toolbar-title">豌豆绿专属主题版（选好标题 → 一键复制进公众号 / 平台）</div>
      <div class="btn-group">
        <button class="copy-btn secondary" id="copy-title-btn" onclick="copyCurrentTitle()">复制当前标题</button>
        <button class="copy-btn" id="copy-body-btn" onclick="copyArticle()">一键复制带样式正文</button>
      </div>
    </div>
    <div class="title-picker">
      <div class="picker-label">点击切换文章标题：</div>
      {title_buttons}
    </div>
  </div>
  <div class="sheet">
    <article id="output">
      <h1 id="article-h1">{html.escape(main_title)}</h1>
      {body_html}
    </article>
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
      btn.textContent = "已复制，去公众号粘贴即可 ✓";
      setTimeout(() => btn.textContent = "一键复制带样式正文", 2500);
    }}
  </script>
</body>
</html>"""

    pathlib.Path(args.out).write_text(html_doc, encoding="utf-8")
    print(f"Generated HTML: {args.out}")


if __name__ == "__main__":
    main()
