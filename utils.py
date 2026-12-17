"""utils.py - validation, backup (JSON) and example-file handling."""

import json
import os

from data import (
    DEFAULT_ACCENT,
    MAX_LINKS,
    MAX_PROJECTS,
    MAX_SKILLS,
    MAX_TEXT,
    new_portfolio,
)

EXAMPLE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_portfolio.json")
TEXT_FIELDS = ("name", "title", "intro", "about", "email", "location")


# ---------- Validation ----------
def is_valid_email(email):
    email = email.strip()
    if " " in email or email.count("@") != 1:
        return False
    local_part, domain = email.split("@")
    if local_part == "":
        return False
    if "." not in domain or domain.startswith(".") or domain.endswith("."):
        return False
    return True


def is_valid_url(url):
    url = url.strip()
    if " " in url:
        return False
    if not (url.startswith("http://") or url.startswith("https://")):
        return False
    rest = url.split("://", 1)[1]
    return "." in rest and len(rest) > 3


def is_valid_color(color):
    """True for colours like #1F5C99."""
    if len(color) != 7 or not color.startswith("#"):
        return False
    for character in color[1:]:
        if character not in "0123456789abcdefABCDEF":
            return False
    return True


def validate_basics(name, email):
    """Return a list of error messages (empty list = OK)."""
    errors = []
    if len(name.strip()) < 2:
        errors.append("Enter your full name (at least 2 characters).")
    if email.strip() != "" and not is_valid_email(email):
        errors.append("Enter a valid email address, for example name@example.com, or leave it empty.")
    return errors


def validate_skill(name, skills):
    errors = []
    if len(skills) >= MAX_SKILLS:
        errors.append(f"You can add at most {MAX_SKILLS} skills.")
    if len(name.strip()) < 2:
        errors.append("Enter a skill name (at least 2 characters).")
    for skill in skills:
        if skill["name"].lower() == name.strip().lower():
            errors.append("That skill is already in your list.")
    return errors


def validate_project(title, description, link, projects):
    errors = []
    if len(projects) >= MAX_PROJECTS:
        errors.append(f"You can add at most {MAX_PROJECTS} projects.")
    if len(title.strip()) < 2:
        errors.append("Enter a project title (at least 2 characters).")
    if len(description.strip()) < 10:
        errors.append("Describe the project in at least 10 characters.")
    if link.strip() != "" and not is_valid_url(link):
        errors.append("The project link must start with http:// or https://, or be left empty.")
    return errors


def validate_link(label, url, links):
    errors = []
    if len(links) >= MAX_LINKS:
        errors.append(f"You can add at most {MAX_LINKS} links.")
    if len(label.strip()) < 2:
        errors.append("Enter a label, for example GitHub.")
    if not is_valid_url(url):
        errors.append("The link must start with http:// or https://, for example https://github.com/name.")
    return errors


def split_tools(text):
    """'Python, Streamlit, python' -> ['Python', 'Streamlit'] (no empty items, no duplicates)."""
    tools = []
    for part in text.split(","):
        part = part.strip()
        if part != "" and part not in tools:
            tools.append(part)
    return tools[:10]


def safe_filename(name):
    """Turn 'Ali Khan!' into 'ali_khan' for the downloaded file name."""
    result = ""
    for character in name.strip().lower():
        if character.isalnum():
            result += character
        else:
            result += "_"
    result = result.strip("_")
    return result if result != "" else "portfolio"


# ---------- Backup: portfolio <-> JSON text ----------
def portfolio_to_text(portfolio):
    return json.dumps(portfolio, indent=2)


def read_skills(raw):
    skills = []
    if not isinstance(raw, list):
        return skills
    for item in raw:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        level = item.get("level")
        if isinstance(name, str) and name.strip() != "" and isinstance(level, int):
            skills.append({"name": name.strip()[:40], "level": max(0, min(100, level))})
    return skills[:MAX_SKILLS]


def read_projects(raw):
    projects = []
    if not isinstance(raw, list):
        return projects
    for item in raw:
        if not isinstance(item, dict):
            continue
        title = item.get("title")
        description = item.get("description")
        if not (isinstance(title, str) and title.strip() != "" and isinstance(description, str)):
            continue
        tools = []
        if isinstance(item.get("tools"), list):
            for tool in item["tools"]:
                if isinstance(tool, str) and tool.strip() != "":
                    tools.append(tool.strip()[:40])
        link = item.get("link")
        if not (isinstance(link, str) and is_valid_url(link)):
            link = ""
        category = item.get("category")
        if not isinstance(category, str):
            category = "Other"
        projects.append(
            {
                "title": title.strip()[:80],
                "description": description.strip()[:500],
                "tools": tools[:10],
                "category": category[:30],
                "link": link.strip(),
            }
        )
    return projects[:MAX_PROJECTS]


def read_links(raw):
    links = []
    if not isinstance(raw, list):
        return links
    for item in raw:
        if not isinstance(item, dict):
            continue
        label = item.get("label")
        url = item.get("url")
        if isinstance(label, str) and label.strip() != "" and isinstance(url, str) and is_valid_url(url):
            links.append({"label": label.strip()[:30], "url": url.strip()})
    return links[:MAX_LINKS]


def text_to_portfolio(text):
    """Turn backup text into a portfolio. Return (portfolio, error). error is '' when OK."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None, "This file is not valid JSON. Use a backup file downloaded from this app."

    if not isinstance(data, dict):
        return None, "This file does not look like a portfolio backup."

    portfolio = new_portfolio()
    for key in TEXT_FIELDS:
        value = data.get(key, "")
        if isinstance(value, str):
            portfolio[key] = value.strip()[:MAX_TEXT]

    accent = data.get("accent", DEFAULT_ACCENT)
    if isinstance(accent, str) and is_valid_color(accent):
        portfolio["accent"] = accent

    portfolio["skills"] = read_skills(data.get("skills"))
    portfolio["projects"] = read_projects(data.get("projects"))
    portfolio["links"] = read_links(data.get("links"))
    return portfolio, ""


# ---------- File handling: the example portfolio ----------
def load_example():
    """Read sample_portfolio.json from disk. Return (portfolio, error)."""
    try:
        with open(EXAMPLE_FILE, "r", encoding="utf-8") as file:
            text = file.read()
    except FileNotFoundError:
        return None, "The example file sample_portfolio.json was not found."
    except OSError:
        return None, "The example file could not be read."
    return text_to_portfolio(text)