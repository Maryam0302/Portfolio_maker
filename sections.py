"""sections.py - the pages of the Portfolio Maker."""

import streamlit as st

from data import CATEGORIES, new_portfolio
from htmlgen import build_html
from utils import (
    load_example,
    portfolio_to_text,
    safe_filename,
    split_tools,
    text_to_portfolio,
    validate_basics,
    validate_link,
    validate_project,
    validate_skill,
)


def get_portfolio():
    """Every visitor gets their own portfolio, stored in their own session."""
    if "portfolio" not in st.session_state:
        st.session_state["portfolio"] = new_portfolio()
    return st.session_state["portfolio"]


# ---------- Home ----------
def show_home():
    st.title("Portfolio Maker")
    st.write("Create a clean personal portfolio page in a few minutes. No coding needed.")

    st.subheader("How it works")
    st.write("1. Open **Build** in the sidebar and enter your details, skills, projects and links.")
    st.write("2. Open **Preview** to see your portfolio.")
    st.write("3. Open **Download** to get your portfolio as a web page you can open or host anywhere.")

    st.info(
        "Your details stay in your current session only and are not saved on the server. "
        "Download your portfolio and a backup file before you close the tab."
    )


# ---------- Build ----------
def show_items_with_remove(items, prefix, describe):
    """Show every item in a list with a Remove button next to it."""
    for index, item in enumerate(items):
        col1, col2 = st.columns([5, 1])
        col1.write(describe(item))
        if col2.button("Remove", key=f"{prefix}_{index}"):
            items.pop(index)
            st.rerun()


def describe_skill(skill):
    return f"**{skill['name']}** - {skill['level']}%"


def describe_project(project):
    return f"**{project['title']}** ({project['category']})"


def describe_link(link):
    return f"**{link['label']}** - {link['url']}"


def basics_tab(p):
    with st.form("basics_form"):
        name = st.text_input("Full name", value=p["name"], max_chars=60)
        title = st.text_input("Headline, for example: Python student", value=p["title"], max_chars=80)
        intro = st.text_area("Short intro (one or two sentences)", value=p["intro"], max_chars=300)
        about = st.text_area("About you", value=p["about"], max_chars=1500)
        email = st.text_input("Email (optional)", value=p["email"], max_chars=80)
        location = st.text_input("Location (optional)", value=p["location"], max_chars=60)
        accent = st.color_picker("Accent colour of your downloaded page", value=p["accent"])
        saved = st.form_submit_button("Save basics")

    if saved:
        errors = validate_basics(name, email)
        if errors:
            for error in errors:
                st.error(error)
        else:
            p["name"] = name.strip()
            p["title"] = title.strip()
            p["intro"] = intro.strip()
            p["about"] = about.strip()
            p["email"] = email.strip()
            p["location"] = location.strip()
            p["accent"] = accent
            st.success("Basics saved.")


def skills_tab(p):
    with st.form("skill_form", clear_on_submit=True):
        name = st.text_input("Skill name", max_chars=40)
        level = st.slider("Level", 0, 100, 50)
        added = st.form_submit_button("Add skill")

    if added:
        errors = validate_skill(name, p["skills"])
        if errors:
            for error in errors:
                st.error(error)
        else:
            p["skills"].append({"name": name.strip(), "level": level})

    if len(p["skills"]) == 0:
        st.info("No skills yet. Add your first skill above.")
    show_items_with_remove(p["skills"], "remove_skill", describe_skill)


def projects_tab(p):
    with st.form("project_form", clear_on_submit=True):
        title = st.text_input("Project title", max_chars=80)
        description = st.text_area("What does it do?", max_chars=500)
        tools = st.text_input("Tools used, separated by commas", max_chars=120)
        category = st.selectbox("Category", CATEGORIES)
        link = st.text_input("Project link (optional)", max_chars=200)
        added = st.form_submit_button("Add project")

    if added:
        errors = validate_project(title, description, link, p["projects"])
        if errors:
            for error in errors:
                st.error(error)
        else:
            p["projects"].append(
                {
                    "title": title.strip(),
                    "description": description.strip(),
                    "tools": split_tools(tools),
                    "category": category,
                    "link": link.strip(),
                }
            )

    if len(p["projects"]) == 0:
        st.info("No projects yet. Add your first project above.")
    show_items_with_remove(p["projects"], "remove_project", describe_project)


def links_tab(p):
    with st.form("link_form", clear_on_submit=True):
        label = st.text_input("Label, for example GitHub", max_chars=30)
        url = st.text_input("Link, for example https://github.com/your-name", max_chars=200)
        added = st.form_submit_button("Add link")

    if added:
        errors = validate_link(label, url, p["links"])
        if errors:
            for error in errors:
                st.error(error)
        else:
            p["links"].append({"label": label.strip(), "url": url.strip()})

    if len(p["links"]) == 0:
        st.info("No links yet. Add GitHub, LinkedIn or any page you like.")
    show_items_with_remove(p["links"], "remove_link", describe_link)


def show_builder():
    p = get_portfolio()
    st.header("Build your portfolio")

    col1, col2 = st.columns(2)
    if col1.button("Load example data"):
        example, error = load_example()
        if error:
            st.error(error)
        else:
            st.session_state["portfolio"] = example
            p = example
            st.success("Example loaded. Replace it with your own details.")
    if col2.button("Start over"):
        p = new_portfolio()
        st.session_state["portfolio"] = p
        st.success("Everything cleared.")

    basics, skills, projects, links = st.tabs(["Basics", "Skills", "Projects", "Links"])
    with basics:
        basics_tab(p)
    with skills:
        skills_tab(p)
    with projects:
        projects_tab(p)
    with links:
        links_tab(p)


# ---------- Preview ----------
def render_portfolio(p):
    st.title(p["name"])
    if p["title"]:
        st.subheader(p["title"])
    if p["intro"]:
        st.write(p["intro"])

    meta = []
    if p["location"]:
        meta.append(p["location"])
    if p["email"]:
        meta.append(p["email"])
    if meta:
        st.caption("  |  ".join(meta))

    if p["about"]:
        st.header("About")
        st.write(p["about"])

    if p["skills"]:
        st.header("Skills")
        for skill in p["skills"]:
            st.write(f"{skill['name']} - {skill['level']}%")
            st.progress(skill["level"] / 100)

    if p["projects"]:
        st.header("Projects")
        for project in p["projects"]:
            with st.container(border=True):
                st.subheader(project["title"])
                st.caption(project["category"])
                st.write(project["description"])
                if project["tools"]:
                    st.write("**Tools:** " + ", ".join(project["tools"]))
                if project["link"]:
                    st.markdown(f"[View project]({project['link']})")

    if p["links"]:
        st.header("Links")
        for link in p["links"]:
            st.markdown(f"- [{link['label']}]({link['url']})")


def show_preview():
    p = get_portfolio()
    if p["name"] == "":
        st.info("Add your name on the Build page first, then come back here.")
        return
    render_portfolio(p)


# ---------- Download ----------
def show_download():
    p = get_portfolio()
    st.header("Download")

    if p["name"] == "":
        st.info("Add your name on the Build page first.")
    else:
        st.write("Your portfolio as one web page. Open it in any browser, or upload it to a free host such as GitHub Pages.")
        st.download_button(
            "Download portfolio (.html)",
            data=build_html(p),
            file_name=safe_filename(p["name"]) + ".html",
            mime="text/html",
        )

    st.divider()
    st.subheader("Backup and restore")
    st.write("Download a backup to continue editing later. Upload it here next time.")
    st.download_button(
        "Download backup (.json)",
        data=portfolio_to_text(p),
        file_name="portfolio_backup.json",
        mime="application/json",
    )

    uploaded = st.file_uploader("Restore from a backup file", type=["json"])
    if uploaded is not None:
        try:
            text = uploaded.getvalue().decode("utf-8")
        except UnicodeDecodeError:
            st.error("This file could not be read as text. Upload a backup downloaded from this app.")
            return

        restored, error = text_to_portfolio(text)
        if error:
            st.error(error)
        elif st.button("Replace my current portfolio with this backup"):
            st.session_state["portfolio"] = restored
            st.success("Backup restored. Open Build or Preview to see it.")