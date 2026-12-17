"""data.py - shared constants and the empty portfolio template."""

# Tuple: these values never change
CATEGORIES = ("Game", "Web App", "Utility", "Data", "School work", "Other")

DEFAULT_ACCENT = "#1F5C99"

# Limits keep the pages and downloaded files small
MAX_SKILLS = 20
MAX_PROJECTS = 12
MAX_LINKS = 8
MAX_TEXT = 1500


def new_portfolio():
    """Return a fresh, empty portfolio (a dictionary)."""
    return {
        "name": "",
        "title": "",
        "intro": "",
        "about": "",
        "email": "",
        "location": "",
        "accent": DEFAULT_ACCENT,
        "skills": [],    # list of dictionaries: {"name": ..., "level": 0-100}
        "projects": [],  # list of dictionaries: title, description, tools, category, link
        "links": [],     # list of dictionaries: {"label": ..., "url": ...}
    }