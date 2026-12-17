"""htmlgen.py - builds a single, self-contained HTML page from a portfolio dictionary."""

import html

from data import DEFAULT_ACCENT
from utils import is_valid_color, is_valid_email, is_valid_url

CSS = """
:root { --bg:#f6f8fb; --text:#16212c; --muted:#5b6b7b; --card:#ffffff; --line:#d9e1ea; --accent:ACCENT_COLOR; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0f1720; --text:#e8eef5; --muted:#9fb0c1; --card:#17212c; --line:#2a3745; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--text);
  font-family:"Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif; line-height:1.6; }
main { max-width:720px; margin:0 auto; padding:48px 20px 64px; }
header { border-left:6px solid var(--accent); padding-left:18px; margin-bottom:40px; }
h1 { margin:0; font-size:2.2rem; line-height:1.2; }
.role { margin:4px 0 12px; font-size:1.15rem; color:var(--accent); font-weight:600; }
.meta { color:var(--muted); font-size:.95rem; margin:8px 0 0; }
h2 { font-size:1.25rem; margin:40px 0 12px; }
.skill { margin-bottom:12px; }
.skill-row { display:flex; justify-content:space-between; font-size:.95rem; }
.bar { height:8px; background:var(--line); border-radius:4px; overflow:hidden; margin-top:4px; }
.bar span { display:block; height:100%; background:var(--accent); }
.card { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:16px 18px; margin-bottom:14px; }
.card h3 { margin:0 0 2px; font-size:1.05rem; }
.tags { color:var(--muted); font-size:.9rem; margin:0; }
a { color:var(--accent); }
a:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
footer { margin-top:56px; color:var(--muted); font-size:.85rem; }
"""


def esc(text):
    """Escape text so it can never be treated as HTML code."""
    return html.escape(text, quote=True)


def paragraphs(text):
    """Blank line = new paragraph, single new line = line break."""
    parts = []
    for block in text.split("\n\n"):
        block = block.strip()
        if block != "":
            parts.append("<p>" + esc(block).replace("\n", "<br>") + "</p>")
    return "".join(parts)


def build_html(p):
    accent = p["accent"] if is_valid_color(p["accent"]) else DEFAULT_ACCENT
    parts = []

    # Header
    parts.append("<header>")
    parts.append(f"<h1>{esc(p['name'])}</h1>")
    if p["title"]:
        parts.append(f"<p class=\"role\">{esc(p['title'])}</p>")
    if p["intro"]:
        parts.append(f"<p>{esc(p['intro'])}</p>")
    meta = []
    if p["location"]:
        meta.append(esc(p["location"]))
    if p["email"]:
        if is_valid_email(p["email"]):
            meta.append(f"<a href=\"mailto:{esc(p['email'])}\">{esc(p['email'])}</a>")
        else:
            meta.append(esc(p["email"]))
    if meta:
        parts.append("<p class=\"meta\">" + " &nbsp;|&nbsp; ".join(meta) + "</p>")
    parts.append("</header>")

    # About
    if p["about"]:
        parts.append("<section><h2>About</h2>" + paragraphs(p["about"]) + "</section>")

    # Skills
    if p["skills"]:
        parts.append("<section><h2>Skills</h2>")
        for skill in p["skills"]:
            level = max(0, min(100, int(skill["level"])))
            parts.append(
                "<div class=\"skill\"><div class=\"skill-row\">"
                f"<span>{esc(skill['name'])}</span><span>{level}%</span></div>"
                f"<div class=\"bar\"><span style=\"width:{level}%\"></span></div></div>"
            )
        parts.append("</section>")

    # Projects
    if p["projects"]:
        parts.append("<section><h2>Projects</h2>")
        for project in p["projects"]:
            parts.append("<article class=\"card\">")
            parts.append(f"<h3>{esc(project['title'])}</h3>")
            parts.append(f"<p class=\"tags\">{esc(project['category'])}</p>")
            parts.append(f"<p>{esc(project['description'])}</p>")
            if project["tools"]:
                parts.append("<p class=\"tags\">Tools: " + esc(", ".join(project["tools"])) + "</p>")
            if project["link"] and is_valid_url(project["link"]):
                parts.append(f"<p><a href=\"{esc(project['link'])}\">View project</a></p>")
            parts.append("</article>")
        parts.append("</section>")

    # Links
    if p["links"]:
        parts.append("<section><h2>Links</h2><ul>")
        for link in p["links"]:
            if is_valid_url(link["url"]):
                parts.append(f"<li><a href=\"{esc(link['url'])}\">{esc(link['label'])}</a></li>")
        parts.append("</ul></section>")

    parts.append("<footer>Made with Portfolio Maker</footer>")

    body = "\n".join(parts)
    page = (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{esc(p['name'])} - Portfolio</title>\n"
        "<style>" + CSS.replace("ACCENT_COLOR", accent) + "</style>\n</head>\n"
        "<body>\n<main>\n" + body + "\n</main>\n</body>\n</html>\n"
    )
    return page