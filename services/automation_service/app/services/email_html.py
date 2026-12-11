"""Convert briefing Markdown/plain text into email-safe HTML."""

from __future__ import annotations

import html
import re


def markdown_to_email_html(text: str) -> str:
    """
    Render a small Markdown subset to HTML for Gmail.

    Supports headings, bold, italic, links, and unordered lists.
    """
    escaped_lines = []
    in_list = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            if in_list:
                escaped_lines.append("</ul>")
                in_list = False
            escaped_lines.append("")
            continue

        bullet = re.match(r"^[-*]\s+(.*)$", line)
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if bullet:
            if not in_list:
                escaped_lines.append("<ul>")
                in_list = True
            escaped_lines.append(f"<li>{_inline(bullet.group(1))}</li>")
            continue

        if in_list:
            escaped_lines.append("</ul>")
            in_list = False

        if heading:
            level = min(len(heading.group(1)) + 1, 4)
            escaped_lines.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            continue

        escaped_lines.append(f"<p>{_inline(line)}</p>")

    if in_list:
        escaped_lines.append("</ul>")

    body = "\n".join(escaped_lines)
    return (
        "<!DOCTYPE html><html><body style=\"font-family:Helvetica,Arial,sans-serif;"
        "font-size:14px;line-height:1.5;color:#1c2418;\">"
        f"{body}"
        "</body></html>"
    )


def _inline(text: str) -> str:
    value = html.escape(text)
    value = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"(?<!\*)\*(.+?)\*(?!\*)", r"<em>\1</em>", value)
    return value
