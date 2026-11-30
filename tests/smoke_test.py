#!/usr/bin/env python3
"""Static smoke test for the bhanuprasad portfolio site.

Stdlib only. Reads the site files as text and checks structure, references,
and basic hygiene. It never executes the site's JavaScript and needs no
network access.

Run from the repo root:

    python3 tests/smoke_test.py

Exit code 0 = all checks passed, 1 = one or more checks failed.
"""

import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
        print(f"PASS: {name}")
    else:
        FAILURES.append(name)
        print(f"FAIL: {name} {detail}")


def balanced(text, pairs, label):
    """Text-level balance check for (), {}, [] outside strings/comments."""
    stack = []
    closers = set(pairs.values())
    i = 0
    in_single = in_double = in_template = in_line_comment = in_block_comment = False
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
        elif in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 1
        elif in_single:
            if ch == "\\":
                i += 1
            elif ch == "'":
                in_single = False
        elif in_double:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_double = False
        elif in_template:
            if ch == "\\":
                i += 1
            elif ch == "`":
                in_template = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
            elif ch == "/" and nxt == "*":
                in_block_comment = True
            elif ch == "'":
                in_single = True
            elif ch == '"':
                in_double = True
            elif ch == "`":
                in_template = True
            elif ch in pairs:
                stack.append(ch)
            elif ch in closers:
                if not stack or pairs[stack[-1]] != ch:
                    check(f"{label}: balanced delimiters", False,
                          f"mismatch at offset {i}")
                    return
                stack.pop()
        i += 1
    check(f"{label}: balanced delimiters", not stack,
          f"{len(stack)} unclosed delimiter(s)" if stack else "")


class SiteParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.ids = set()
        self.duplicate_ids = set()
        self.links = []
        self.images = []
        self.inline_handlers = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag not in self.VOID:
            self.stack.append((tag, self.getpos()))
        if "id" in d:
            if d["id"] in self.ids:
                self.duplicate_ids.add(d["id"])
            self.ids.add(d["id"])
        if tag == "a" and "href" in d:
            self.links.append(d["href"])
        if tag == "link" and d.get("rel") == "stylesheet" and "href" in d:
            self.links.append(d["href"])
        if tag == "script" and "src" in d:
            self.links.append(d["src"])
        if tag == "img":
            self.images.append(d)
        for attr in d:
            if attr.startswith("on"):
                self.inline_handlers.append((tag, attr, self.getpos()))

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.errors.append(f"stray </{tag}> at {self.getpos()}")
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        # Search for a match up the stack; report the unclosed tags above it.
        names = [t for t, _ in self.stack]
        if tag in names:
            while self.stack and self.stack[-1][0] != tag:
                bad, pos = self.stack.pop()
                self.errors.append(f"<{bad}> opened at {pos} never closed")
            self.stack.pop()
        else:
            self.errors.append(f"stray </{tag}> at {self.getpos()}")

    def close(self):
        super().close()
        for tag, pos in self.stack:
            self.errors.append(f"<{tag}> opened at {pos} never closed")


def main():
    html_path = os.path.join(ROOT, "index.html")
    css_path = os.path.join(ROOT, "styles.css")
    js_path = os.path.join(ROOT, "portfolio.js")
    readme_path = os.path.join(ROOT, "README.md")

    for path, label in ((html_path, "index.html"), (css_path, "styles.css"),
                        (js_path, "portfolio.js"), (readme_path, "README.md")):
        check(f"exists: {label}", os.path.isfile(path))
    # The old hashed stylesheet must be gone once styles.css exists.
    check("removed: 5ed328609a0569a7.css",
          not os.path.exists(os.path.join(ROOT, "5ed328609a0569a7.css")))

    if not os.path.isfile(html_path):
        print(f"\n{len(PASSES)} passed, {len(FAILURES)} failed")
        return 1

    with open(html_path, encoding="utf-8") as f:
        html = f.read()
    parser = SiteParser()
    parser.feed(html)
    parser.close()

    check("HTML: no mismatched/unclosed tags", not parser.errors,
          "; ".join(parser.errors[:3]))
    check("HTML: no duplicate ids", not parser.duplicate_ids,
          f"duplicates: {sorted(parser.duplicate_ids)}")
    check("HTML: no inline event handlers (on*)", not parser.inline_handlers,
          f"{parser.inline_handlers[:3]}")

    # Every same-page anchor must resolve to a real id.
    anchors = [h[1:] for h in parser.links if h.startswith("#") and len(h) > 1]
    missing = [a for a in anchors if a not in parser.ids]
    check("HTML: all #anchors resolve", not missing, f"missing: {missing}")

    # Every local file reference must exist on disk.
    local_refs = [h for h in parser.links
                  if h and not urlparse(h).scheme and not h.startswith("#")
                  and not h.startswith("mailto:") and not h.startswith("tel:")]
    missing_files = [r for r in local_refs
                     if not os.path.isfile(os.path.join(ROOT, r))]
    check("HTML: all local file references exist", not missing_files,
          f"missing: {missing_files}")

    # Images must carry a non-empty alt text; external links must be https.
    bad_alt = [img.get("src", "?") for img in parser.images
               if not (img.get("alt") or "").strip()]
    check("HTML: every <img> has non-empty alt", not bad_alt, f"{bad_alt}")
    external = [h for h in parser.links
                if urlparse(h).scheme
                and urlparse(h).scheme not in ("mailto", "tel")]
    insecure = [h for h in external if urlparse(h).scheme != "https"]
    check("HTML: all external links use https", not insecure, f"{insecure}")

    # Contact form fields carry autocomplete + maxlength bounds.
    check("HTML: form inputs have autocomplete",
          'autocomplete="name"' in html and 'autocomplete="email"' in html)
    check("HTML: message textarea is length-bounded",
          re.search(r'<textarea[^>]*maxlength="2000"', html) is not None)
    check("HTML: skip link targets #main",
          'class="skip-link" href="#main"' in html
          and 'id="main"' in html)

    if os.path.isfile(js_path):
        with open(js_path, encoding="utf-8") as f:
            js = f.read()
        balanced(js, {"(": ")", "{": "}", "[": "]"}, "portfolio.js")
        check("JS: no inline-handler fallback left in HTML",
              "onerror" not in html)
        check("JS: photo error fallback handled in script",
              'querySelector(".profile-photo")' in js
              and 'addEventListener("error"' in js)

    if os.path.isfile(css_path):
        with open(css_path, encoding="utf-8") as f:
            css = f.read()
        check("CSS: balanced braces",
              css.count("{") == css.count("}"),
              f"open={css.count('{')} close={css.count('}')}")
        check("CSS: skip-link styles present", ".skip-link" in css)
        check("CSS: focus-visible styles present", ":focus-visible" in css)
        check("CSS: photo frame matches real 2:3 photo",
              "aspect-ratio: 2 / 3" in css)

    print(f"\n{len(PASSES)} passed, {len(FAILURES)} failed")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
