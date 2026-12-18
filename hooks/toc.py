"""MkDocs hook: generate the table of contents on the start page.

The marker NAV_TOC_MARKER in docs/index.md is replaced by a nested list
built from the `nav` in mkdocs.yml: every section and page, and for each
page the links to its level-2 headings. So the ToC never needs manual
maintenance -- adding a page to the nav is enough.
"""

import re

from markdown.extensions.toc import slugify, unique

NAV_TOC_MARKER = "<!-- nav-toc -->"
SECTION_LEVEL = 2  # list the "##" headings of each page

_nav = None

_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_ATTR_ID = re.compile(r"\{[^}]*#([^\s}]+)[^}]*\}\s*$")
_ATTR = re.compile(r"\s*\{[^}]*\}\s*$")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def _heading_text(raw):
    """Plain text of a heading, roughly as the toc extension sees it."""
    text = _ATTR.sub("", raw)
    text = _LINK.sub(r"\1", text)
    return text.replace("`", "").replace("**", "").replace("*", "").strip()


def _sections(path):
    """(text, anchor) of the SECTION_LEVEL headings of a markdown file.

    Anchors are computed the same way as by the toc extension (all
    headings take part in the de-duplication, explicit {#id} wins).
    """
    used = set()
    result = []
    in_fence = False
    with open(path, encoding="utf-8") as f:
        for line in f:
            if _FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = _HEADING.match(line)
            if not m:
                continue
            raw = m.group(2)
            text = _heading_text(raw)
            explicit = _ATTR_ID.search(raw)
            if explicit:
                anchor = explicit.group(1)
                used.add(anchor)
            else:
                anchor = unique(slugify(text, "-"), used)
            if len(m.group(1)) == SECTION_LEVEL:
                result.append((text, anchor))
    return result


def _render(items, start_page, depth=0):
    lines = []
    indent = "    " * depth
    for item in items:
        if item.is_section:
            children = list(item.children)
            first = children[0] if children else None
            if first is not None and first.is_page and first.file is not None \
                    and first.file.name == "index":
                # section overview page (navigation.indexes): the section
                # title links to it, its headings follow directly
                uri = first.file.src_uri
                lines.append(f"{indent}- [**{item.title}**]({uri})")
                for text, anchor in _sections(first.file.abs_src_path):
                    lines.append(f"{indent}    - [{text}]({uri}#{anchor})")
                children = children[1:]
            else:
                lines.append(f"{indent}- **{item.title}**")
            lines.extend(_render(children, start_page, depth + 1))
        elif item.is_page:
            if item.file is None or item.file.src_uri == start_page.file.src_uri:
                continue
            uri = item.file.src_uri
            title = item.title or item.file.name  # untitled nav entry
            lines.append(f"{indent}- [{title}]({uri})")
            for text, anchor in _sections(item.file.abs_src_path):
                lines.append(f"{indent}    - [{text}]({uri}#{anchor})")
        elif item.is_link:
            lines.append(f"{indent}- [{item.title}]({item.url})")
    return lines


def on_nav(nav, config, files):
    global _nav
    _nav = nav
    return nav


def on_page_markdown(markdown, page, config, files):
    if NAV_TOC_MARKER not in markdown or _nav is None:
        return markdown
    toc = "\n".join(_render(_nav.items, page))
    return markdown.replace(NAV_TOC_MARKER, toc)
