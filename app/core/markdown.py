from __future__ import annotations

import re
from bs4 import BeautifulSoup
import html2text


def title_from_html(html: str, fallback: str = "Untitled") -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    if soup.title and soup.title.string:
        return " ".join(soup.title.string.split())
    for tag in ("h1", "h2", "h3"):
        found = soup.find(tag)
        if found and found.get_text(strip=True):
            return " ".join(found.get_text(" ", strip=True).split())
    return fallback


def html_to_markdown(html: str) -> str:
    converter = html2text.HTML2Text()
    converter.ignore_images = False
    converter.ignore_links = False
    converter.body_width = 0
    converter.protect_links = True
    return converter.handle(html or "").strip() + "\n"


def markdown_to_telegraph_html(markdown: str) -> str:
    # Minimal safe fallback. Full production implementation should use a Markdown parser + sanitizer.
    lines = []
    in_code = False
    for raw in (markdown or "").splitlines():
        line = raw.rstrip()
        if line.startswith("```"):
            if not in_code:
                lines.append("<pre><code>")
                in_code = True
            else:
                lines.append("</code></pre>")
                in_code = False
            continue
        escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if in_code:
            lines.append(escaped)
        elif line.startswith("### "):
            lines.append(f"<h4>{escaped[4:]}</h4>")
        elif line.startswith("## ") or line.startswith("# "):
            lines.append(f"<h3>{escaped.lstrip('# ').strip()}</h3>")
        elif not line:
            lines.append("<br>")
        else:
            img = re.match(r"!\[(.*?)\]\((https://[^)]+)\)", line)
            if img:
                lines.append(f'<img src="{img.group(2)}" alt="{img.group(1)}">')
            else:
                lines.append(f"<p>{escaped}</p>")
    if in_code:
        lines.append("</code></pre>")
    return "\n".join(lines)


def word_count(text: str) -> int:
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text or ""))
    words = len(re.findall(r"\b\w+\b", text or ""))
    return cjk + words


def reading_time_min(text: str) -> int:
    return max(1, round(word_count(text) / 400))
