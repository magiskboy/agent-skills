#!/usr/bin/env python3
"""Merge content.json với component templates → document.html (và PDF).

Cách dùng:
    python build.py content.json -o out/            # HTML + PDF (mặc định)
    python build.py content.json -o out/ --html     # chỉ HTML
    python build.py content.json -o out/ --pdf       # HTML + PDF

Dependency bắt buộc: jinja2. Tùy chọn: jsonschema (validate input).
PDF: thử python-playwright → node render_pdf.js (Playwright) → fallback
in-từ-browser. Không có trình duyệt thì vẫn ra HTML, kèm hướng dẫn.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

ASSETS = Path(__file__).resolve().parent
TEMPLATES = ASSETS / "templates"
STYLES = ASSETS / "styles"
VENDOR = ASSETS / "vendor"
MERMAID_JS = VENDOR / "mermaid.min.js"

# Script khởi tạo Mermaid (UMD global `mermaid`), đặt flag khi render xong để
# render_pdf chờ đúng thời điểm.
_MERMAID_INIT = """<script>
mermaid.initialize({ startOnLoad: false, theme: 'neutral', securityLevel: 'strict' });
(function () {
  function done() { document.documentElement.dataset.mermaidReady = '1'; }
  try {
    var p = mermaid.run({ querySelector: '.mermaid' });
    if (p && p.then) { p.then(done, done); } else { done(); }
  } catch (e) { done(); }
})();
</script>"""

# --- inline markdown -------------------------------------------------------

_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
_CODE = re.compile(r"`([^`]+)`")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


def md_inline(text: object) -> Markup:
    """Escape HTML rồi áp dụng markdown inline tối giản. Trả về Markup an toàn."""
    if text is None:
        return Markup("")
    s = html.escape(str(text))
    s = _CODE.sub(r"<code>\1</code>", s)
    s = _BOLD.sub(r"<strong>\1</strong>", s)
    s = _ITALIC.sub(r"<em>\1</em>", s)
    s = _LINK.sub(r'<a href="\2">\1</a>', s)
    return Markup(s)


# --- jinja env -------------------------------------------------------------

env = Environment(
    loader=FileSystemLoader(str(ASSETS)),
    autoescape=True,
    trim_blocks=False,
    lstrip_blocks=False,
)
env.filters["md"] = md_inline

_comps = env.get_template("templates/components.html.j2").module
DISPATCH = {
    "heading": _comps.heading,
    "paragraph": _comps.paragraph,
    "list": _comps.list,
    "table": _comps.table,
    "figure": _comps.figure,
    "image": _comps.figure,
    "callout": _comps.callout,
    "code": _comps.code,
    "blockquote": _comps.blockquote,
    "divider": _comps.divider,
    "page_break": _comps.page_break,
    "toc": _comps.toc,
    "metadata": _comps.metadata,
    "stats": _comps.stats,
    "steps": _comps.steps,
    "checklist": _comps.checklist,
    "definitions": _comps.definitions,
    "diagram": _comps.diagram,
}


# --- pipeline --------------------------------------------------------------

def validate(doc: dict) -> None:
    """Validate theo schema.json nếu có jsonschema; không có thì bỏ qua."""
    try:
        import jsonschema
    except ImportError:
        print("  (jsonschema chưa cài — bỏ qua validate)", file=sys.stderr)
        return
    schema = json.loads((ASSETS / "schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(doc, schema)


def preprocess(doc: dict) -> None:
    """Gán id cho heading, thu thập mục lục, điền entries cho block toc."""
    entries = []
    for i, b in enumerate(doc["blocks"]):
        if b.get("type") == "heading":
            b.setdefault("id", f"sec-{i}")
            entries.append({"level": b.get("level", 1), "text": b["text"], "id": b["id"]})
    for b in doc["blocks"]:
        if b.get("type") == "toc":
            max_level = b.get("max_level", 3)
            b.setdefault("entries", [e for e in entries if e["level"] <= max_level])
    doc["meta"]["_has_diagram"] = any(b.get("type") == "diagram" for b in doc["blocks"])


def render_block(b: dict) -> str:
    fn = DISPATCH.get(b.get("type"))
    if fn is None:
        raise SystemExit(f"Block type không hỗ trợ: {b.get('type')!r}")
    return str(fn(b))


def mermaid_block(doc: dict, out: Path, inline: bool) -> Markup:
    """Tạo khối <script> Mermaid. Rỗng nếu không có diagram.

    inline=True: nhúng thẳng mermaid.min.js vào HTML (1 file self-contained).
    inline=False: copy mermaid.min.js vào thư mục out và tham chiếu tương đối.
    """
    if not doc["meta"].get("_has_diagram"):
        return Markup("")
    if not MERMAID_JS.exists():
        print(
            "  Cảnh báo: không thấy assets/vendor/mermaid.min.js — diagram sẽ "
            "hiện source thay vì sơ đồ.",
            file=sys.stderr,
        )
        return Markup("")
    if inline:
        js = MERMAID_JS.read_text(encoding="utf-8")
        return Markup(f"<script>{js}</script>\n{_MERMAID_INIT}")
    shutil.copyfile(MERMAID_JS, out / "mermaid.min.js")
    return Markup(f'<script src="mermaid.min.js"></script>\n{_MERMAID_INIT}')


def render_html(doc: dict, mermaid: Markup) -> str:
    body = Markup("\n".join(render_block(b) for b in doc["blocks"]))
    css = Markup((STYLES / "theme.css").read_text(encoding="utf-8"))
    tpl = env.get_template("templates/base.html.j2")
    return tpl.render(meta=doc["meta"], body=body, css=css, mermaid_block=mermaid)


def render_pdf(html_path: Path, pdf_path: Path) -> bool:
    """Thử python-playwright, rồi node render_pdf.js. True nếu tạo được PDF."""
    url = html_path.resolve().as_uri()
    margin = {"top": "22mm", "bottom": "18mm", "left": "18mm", "right": "18mm"}

    # 1) python-playwright
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            page = browser.new_page()
            page.goto(url, wait_until="networkidle")
            try:
                page.wait_for_function(
                    "() => !document.querySelector('.mermaid') || "
                    "document.documentElement.dataset.mermaidReady === '1'",
                    timeout=8000,
                )
            except Exception:
                pass
            page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                margin=margin,
                display_header_footer=True,
                header_template="<span></span>",
                footer_template=(
                    '<div style="width:100%;text-align:center;font-size:8px;color:#888;">'
                    '<span class="pageNumber"></span> / <span class="totalPages"></span></div>'
                ),
            )
            browser.close()
        return True
    except ImportError:
        pass
    except Exception as exc:  # pragma: no cover
        print(f"  python-playwright lỗi: {exc}", file=sys.stderr)

    # 2) node render_pdf.js
    node_script = ASSETS / "render_pdf.js"
    if node_script.exists():
        try:
            subprocess.run(
                ["node", str(node_script), str(html_path.resolve()), str(pdf_path)],
                check=True,
            )
            return True
        except FileNotFoundError:
            print("  node không có trong PATH.", file=sys.stderr)
        except subprocess.CalledProcessError as exc:
            print(f"  render_pdf.js lỗi: {exc}", file=sys.stderr)

    # 3) fallback
    print(
        "  Không render được PDF tự động. Mở document.html trong trình duyệt "
        "rồi In → Lưu thành PDF (lề: none, bật background graphics).",
        file=sys.stderr,
    )
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge content.json → HTML/PDF.")
    ap.add_argument("content", help="Đường dẫn content.json")
    ap.add_argument("-o", "--out", default="out", help="Thư mục xuất (mặc định: out/)")
    ap.add_argument("--html", action="store_true", help="Chỉ xuất HTML")
    ap.add_argument("--pdf", action="store_true", help="Xuất HTML + PDF")
    ap.add_argument(
        "--inline-mermaid",
        action="store_true",
        help="Nhúng mermaid.min.js vào HTML (1 file self-contained) thay vì "
        "copy kèm. Chỉ ảnh hưởng khi tài liệu có diagram.",
    )
    args = ap.parse_args()

    doc = json.loads(Path(args.content).read_text(encoding="utf-8"))
    validate(doc)
    preprocess(doc)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    mermaid = mermaid_block(doc, out, inline=args.inline_mermaid)
    html_path = out / "document.html"
    html_path.write_text(render_html(doc, mermaid), encoding="utf-8")
    print(f"✓ HTML: {html_path}")

    want_pdf = args.pdf or not args.html
    if want_pdf:
        pdf_path = out / "document.pdf"
        if render_pdf(html_path, pdf_path):
            print(f"✓ PDF:  {pdf_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
