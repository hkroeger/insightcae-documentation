#!/usr/bin/env python3
"""Assemble the pages listed in the mkdocs.yml nav into one Markdown file
for the pandoc PDF build.

The nav is the single source of page order (see hooks/toc.py for the web
site). The headings of each page are shifted by the page's depth in the nav
so that the PDF gets a proper chapter hierarchy. Sections without an
overview page get a heading from their nav title. Links between pages
become document-internal links (or plain text), image paths become absolute.

Usage: assemble_manual.py mkdocs.yml output.md [--deps deps.txt]
"""

import argparse
import os
import re
import sys

import yaml


class _Loader(yaml.SafeLoader):
    pass


# mkdocs.yml may contain tags like !!python/name:...; they are irrelevant here
_Loader.add_multi_constructor("", lambda loader, suffix, node: None)

FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})(\s+.*)$")
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]*)\)")
NAV_TOC_MARKER = "<!-- nav-toc -->"


def walk(items, depth):
    """Yield (kind, depth, title, path) in nav order."""
    for item in items:
        if isinstance(item, str):
            yield ("page", depth, None, item)
            continue
        ((title, value),) = item.items()
        if isinstance(value, str):
            yield ("page", depth, title, value)
            continue
        children = list(value)
        first = children[0] if children else None
        if isinstance(first, str) and os.path.basename(first) == "index.md":
            # overview page carries the section heading
            yield ("page", depth, title, first)
            children = children[1:]
        else:
            yield ("section", depth, title, None)
        yield from walk(children, depth + 1)


def convert_page(text, page, depth, docs_dir):
    page_dir = os.path.dirname(os.path.join(docs_dir, page))

    def link(m):
        bang, label, target = m.groups()
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            return m.group(0)
        path, _, anchor = target.partition("#")
        if bang:
            return f"![{label}]({os.path.normpath(os.path.join(page_dir, path))})"
        if path.endswith(".md"):
            return f"[{label}](#{anchor})" if anchor else label
        return m.group(0)

    out = []
    in_fence = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence:
            if line.strip() == NAV_TOC_MARKER:
                continue
            m = HEADING.match(line)
            if m:
                line = "#" * min(6, len(m.group(1)) + depth) + m.group(2)
            line = LINK.sub(link, line)
        out.append(line)
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mkdocs_yml")
    ap.add_argument("output")
    ap.add_argument("--deps", help="write the list of source files to this file")
    args = ap.parse_args()

    with open(args.mkdocs_yml, encoding="utf-8") as f:
        cfg = yaml.load(f, Loader=_Loader)
    base = os.path.dirname(os.path.abspath(args.mkdocs_yml))
    docs_dir = os.path.join(base, cfg.get("docs_dir", "docs"))

    parts = []
    sources = []
    for kind, depth, title, page in walk(cfg["nav"], 0):
        if kind == "section":
            parts.append("#" * min(6, depth + 1) + f" {title}\n")
            continue
        if page == "index.md":
            continue  # start page: intro + generated ToC, pandoc has --toc
        path = os.path.join(docs_dir, page)
        sources.append(path)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if not HEADING.match(text.lstrip().split("\n", 1)[0] if text.strip() else ""):
            text = f"# {title or os.path.basename(page)}\n\n" + text
        parts.append(convert_page(text, page, depth, docs_dir))

    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    if args.deps:
        with open(args.deps, "w", encoding="utf-8") as f:
            f.write("\n".join(sources) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
