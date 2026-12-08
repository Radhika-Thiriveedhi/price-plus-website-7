"""Static JS/CSS integrity and security contract tests."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app", "static"))


def test_js_files_avoid_innerhtml_and_document_write():
    js_dir = os.path.join(ROOT, "js")
    names = os.listdir(js_dir)
    assert "charts.js" in names and "main.js" in names
    for fn in names:
        if not fn.endswith(".js"):
            continue
        content = open(os.path.join(js_dir, fn), encoding="utf-8").read()
        assert "innerHTML =" not in content, f"Unsafe innerHTML assignment in {fn}"
        assert "document.write(" not in content


def test_css_files_contain_accessibility_and_print_rules():
    style = open(os.path.join(ROOT, "css", "style.css"), encoding="utf-8").read()
    resp = open(os.path.join(ROOT, "css", "responsive.css"), encoding="utf-8").read()
    assert ":focus-visible" in style
    assert "prefers-reduced-motion" in style
    assert "@media print" in resp
