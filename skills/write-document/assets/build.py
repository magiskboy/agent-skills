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
PLOTLY_JS = VENDOR / "plotly.min.js"

# Bảng màu mặc định cho chart (đồng bộ accent navy của tài liệu).
_CHART_COLORWAY = ["#1f3a5f", "#4a7fb0", "#9a6b00", "#2f6f3e", "#9b2c2c", "#777777"]

# Script điều phối: chạy Mermaid + Plotly (nếu có), đặt dataset.renderReady='1'
# khi mọi thứ render xong để render_pdf chờ đúng thời điểm.
_RENDER_INIT = """<script>
(function () {
  var jobs = [];
  if (window.mermaid && document.querySelector('.mermaid')) {
    mermaid.initialize({ startOnLoad: false, theme: 'neutral', securityLevel: 'strict' });
    try { jobs.push(Promise.resolve(mermaid.run({ querySelector: '.mermaid' }))); }
    catch (e) {}
  }
  if (window.Plotly) {
    var DEF = %s;
    document.querySelectorAll('.doc-chart').forEach(function (el) {
      try {
        var spec = JSON.parse(document.getElementById(el.id + '-spec').textContent);
        var layout = Object.assign({
          font: { family: 'system-ui, Segoe UI, Arial, sans-serif', size: 12, color: '#1a1a1a' },
          margin: { t: 24, r: 16, b: 40, l: 56 }, autosize: true, height: 360,
          colorway: DEF, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)'
        }, spec.layout || {});
        jobs.push(Plotly.newPlot(el, spec.data, layout, { displayModeBar: false, responsive: true }));
      } catch (e) {}
    });
  }
  function done() { document.documentElement.dataset.renderReady = '1'; }
  Promise.allSettled(jobs).then(done, done);
})();
</script>""" % json.dumps(_CHART_COLORWAY)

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
    "chart": _comps.chart,
    "file-tree": _comps.filetree,
    "tree": _comps.filetree,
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
    for i, b in enumerate(doc["blocks"]):
        if b.get("type") == "toc":
            max_level = b.get("max_level", 3)
            b.setdefault("entries", [e for e in entries if e["level"] <= max_level])
        if b.get("type") == "chart":
            b.setdefault("id", f"chart-{i}")
            spec = json.dumps(
                {"data": b.get("data", []), "layout": b.get("layout", {})},
                ensure_ascii=False,
            ).replace("</", "<\\/")
            b["_spec"] = Markup(spec)
    doc["meta"]["_has_diagram"] = any(b.get("type") == "diagram" for b in doc["blocks"])
    doc["meta"]["_has_chart"] = any(b.get("type") == "chart" for b in doc["blocks"])


def render_block(b: dict) -> str:
    fn = DISPATCH.get(b.get("type"))
    if fn is None:
        raise SystemExit(f"Block type không hỗ trợ: {b.get('type')!r}")
    return str(fn(b))


def _lib_tag(name: str, src: Path, out: Path, inline: bool) -> str:
    """<script> cho một thư viện vendored. inline=nhúng, else copy kèm output."""
    if not src.exists():
        print(
            f"  Cảnh báo: không thấy assets/vendor/{name} — component liên quan "
            "sẽ không render (hoặc hiện source).",
            file=sys.stderr,
        )
        return ""
    if inline:
        return f"<script>{src.read_text(encoding='utf-8')}</script>"
    shutil.copyfile(src, out / name)
    return f'<script src="{name}"></script>'


def assets_block(doc: dict, out: Path, inline: bool) -> Markup:
    """Khối <script> nạp Mermaid/Plotly (nếu tài liệu dùng) + điều phối render.

    inline=True: nhúng thẳng thư viện vào HTML (1 file self-contained).
    inline=False: copy file .js vào thư mục out và tham chiếu tương đối.
    """
    meta = doc["meta"]
    libs = []
    if meta.get("_has_diagram"):
        libs.append(_lib_tag("mermaid.min.js", MERMAID_JS, out, inline))
    if meta.get("_has_chart"):
        libs.append(_lib_tag("plotly.min.js", PLOTLY_JS, out, inline))
    libs = [t for t in libs if t]
    if not libs:
        return Markup("")
    return Markup("\n".join(libs) + "\n" + _RENDER_INIT)


def render_html(doc: dict, assets: Markup) -> str:
    body = Markup("\n".join(render_block(b) for b in doc["blocks"]))
    css = Markup((STYLES / "theme.css").read_text(encoding="utf-8"))
    tpl = env.get_template("templates/base.html.j2")
    return tpl.render(meta=doc["meta"], body=body, css=css, assets_block=assets)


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
                    "() => (!document.querySelector('.mermaid') && "
                    "!document.querySelector('.doc-chart')) || "
                    "document.documentElement.dataset.renderReady === '1'",
                    timeout=12000,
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
        "--inline-assets",
        action="store_true",
        help="Nhúng thư viện (Mermaid/Plotly) vào HTML để ra 1 file "
        "self-contained, thay vì copy .js kèm. Chỉ áp dụng khi tài liệu dùng "
        "diagram/chart.",
    )
    args = ap.parse_args()

    doc = json.loads(Path(args.content).read_text(encoding="utf-8"))
    validate(doc)
    preprocess(doc)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    assets = assets_block(doc, out, inline=args.inline_assets)
    html_path = out / "document.html"
    html_path.write_text(render_html(doc, assets), encoding="utf-8")
    print(f"✓ HTML: {html_path}")

    want_pdf = args.pdf or not args.html
    if want_pdf:
        pdf_path = out / "document.pdf"
        if render_pdf(html_path, pdf_path):
            print(f"✓ PDF:  {pdf_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
