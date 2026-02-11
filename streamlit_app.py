"""Streamlit UI for Telegram Placement Bot."""

from __future__ import annotations

import asyncio
import json
import re
import threading
from pathlib import Path

import streamlit as st
from PyPDF2 import PdfReader
import spacy

from placement_bot import PlacementBot

# Load NLP model (cached)
@st.cache_resource
def load_nlp_model():
    return spacy.load("en_core_web_sm")

CONFIG_FILE = Path("user_config.json")
APPLICATIONS_LOG = Path("applications_log.json")


def create_default_config() -> dict:
    return {
        "personal_info": {
            "full_name": "",
            "email": "",
            "phone": "",
            "college": "",
            "department": "",
            "graduation_year": "",
            "roll_number": "",
        },
        "academic_info": {
            "cgpa": 0.0,
            "tenth_percentage": 0.0,
            "twelfth_percentage": 0.0,
            "active_backlogs": 0,
            "skills": [],
        },
        "preferences": {
            "min_ctc": 0,
            "preferred_roles": [],
            "preferred_locations": [],
            "auto_apply_no_criteria": False,
        },
        "resume_path": "",
        "notification_chat_id": None,
    }


def load_config() -> dict:
    if CONFIG_FILE.exists():
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    config = create_default_config()
    save_config(config)
    return config


def save_config(config: dict) -> None:
    with CONFIG_FILE.open("w", encoding="utf-8") as file:
        json.dump(config, file, indent=4)


def parse_list_input(value: str) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in re.split(r"[\n,]", value) if item.strip()]


def list_to_text(values: list[str]) -> str:
    return ", ".join(values or [])


def parse_groups(value: str) -> list:
    groups = []
    for item in parse_list_input(value):
        if item.lstrip("-").isdigit():
            groups.append(int(item))
        else:
            groups.append(item)
    return groups


def build_bot_for_parsing(config: dict) -> PlacementBot:
    bot = PlacementBot.__new__(PlacementBot)
    bot.user_config = config
    return bot


def extract_text_from_pdf(pdf_file) -> str:
    """Extract text from uploaded PDF."""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        st.error(f"Error extracting PDF: {e}")
        return ""


def extract_resume_details(text: str) -> dict:
    """Extract name, email, phone, and skills from resume text."""
    nlp = load_nlp_model()
    doc = nlp(text)

    # Extract name (first PERSON entity)
    name = ""
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text
            break

    # Extract email
    email_matches = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    email = email_matches[0] if email_matches else ""

    # Extract phone (10 digits)
    phone_matches = re.findall(r"\b\d{10}\b", text)
    phone = phone_matches[0] if phone_matches else ""

    # Extract skills
    skills_list = [
        "Python", "Java", "C++", "C#", "JavaScript", "TypeScript",
        "React", "Node.js", "SQL", "MongoDB", "AWS", "Azure",
        "Git", "Docker", "Kubernetes", "HTML", "CSS", "Django",
        "Flask", "Spring", "Machine Learning", "Data Science"
    ]
    skills = [s for s in skills_list if s.lower() in text.lower()]
    Collage =["RV College of Engineering (RVCE)",
"BMS College of Engineering (BMSCE)",
"Ramaiah Institute of Technology (MSRIT)",  
"PES University (PESIT)",
"Bangalore Institute of Technology (BIT)",
"Dayananda Sagar College of Engineering (DSCE)",
"New Horizon College of Engineering (NHCE)",
"Nitte Meenakshi Institute of Technology (NMIT)",
"RNS Institute of Technology (RNSIT)",
"IIIT Bangalore (for B.Tech)",
"University Visvesvaraya College of Engineering (UVCE) "]
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "college": Collage,
        "department": department
    }


class BotRunner:
    def __init__(self, api_id: int, api_hash: str, phone_number: str, groups: list, config: dict) -> None:
        self.api_id = api_id
        self.api_hash = api_hash
        self.phone_number = phone_number
        self.groups = groups
        self.bot = PlacementBot(api_id, api_hash, phone_number)
        self.bot.user_config = config
        self.bot.save_user_config()
        self.loop: asyncio.AbstractEventLoop | None = None
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        if self.thread and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self) -> None:
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.bot.start(self.groups))

    def stop(self) -> None:
        if self.loop and self.bot:
            asyncio.run_coroutine_threadsafe(self.bot.client.disconnect(), self.loop)


st.set_page_config(page_title="Placement Bot", layout="wide")

st.title("Telegram Placement Bot")

if "config" not in st.session_state:
    st.session_state.config = load_config()

if "bot_runner" not in st.session_state:
    st.session_state.bot_runner = None

config = st.session_state.config

st.sidebar.header("Bot Controls")
api_id_input = st.sidebar.text_input("API ID", value=st.session_state.get("api_id", ""))
api_hash_input = st.sidebar.text_input("API Hash", value=st.session_state.get("api_hash", ""))
phone_input = st.sidebar.text_input("Phone Number", value=st.session_state.get("phone", ""))
groups_input = st.sidebar.text_area(
    "Groups to monitor (comma or newline separated)",
    value=st.session_state.get("groups", ""),
    height=120,
)

col_start, col_stop = st.sidebar.columns(2)
start_clicked = col_start.button("Start Bot")
stop_clicked = col_stop.button("Stop Bot")

st.sidebar.divider()
runner = st.session_state.bot_runner
status = "Running" if runner and runner.thread and runner.thread.is_alive() else "Stopped"
st.sidebar.write(f"Status: {status}")

if start_clicked:
    st.session_state.api_id = api_id_input
    st.session_state.api_hash = api_hash_input
    st.session_state.phone = phone_input
    st.session_state.groups = groups_input

    if not api_id_input or not api_hash_input or not phone_input:
        st.sidebar.error("API ID, API Hash, and Phone Number are required.")
    else:
        try:
            api_id_value = int(api_id_input)
        except ValueError:
            st.sidebar.error("API ID must be a number.")
        else:
            groups = parse_groups(groups_input)
            if not groups:
                st.sidebar.error("Add at least one group username or ID.")
            else:
                runner = BotRunner(api_id_value, api_hash_input, phone_input, groups, config)
                runner.start()
                st.session_state.bot_runner = runner
                st.sidebar.success("Bot started. Keep this page open.")

if stop_clicked and runner:
    runner.stop()
    st.sidebar.info("Stop signal sent. It may take a moment to disconnect.")

profile_tab, preferences_tab, parser_tab, resume_tab, logs_tab = st.tabs(
    ["Profile", "Preferences", "Test Parser", "Resume Auto-Fill", "Applications Log"]
)

with profile_tab:
    st.subheader("Personal & Academic Info")
    with st.form("profile_form"):
        personal = config.get("personal_info", {})
        academic = config.get("academic_info", {})

        full_name = st.text_input("Full Name", value=personal.get("full_name", ""))
        email = st.text_input("Email", value=personal.get("email", ""))
        phone = st.text_input("Phone", value=personal.get("phone", ""))
        college = st.text_input("College", value=personal.get("college", ""))
        department = st.text_input("Department", value=personal.get("department", ""))
        graduation_year = st.text_input("Graduation Year", value=personal.get("graduation_year", ""))
        roll_number = st.text_input("Roll Number", value=personal.get("roll_number", ""))

        cgpa = st.number_input("CGPA", value=float(academic.get("cgpa", 0.0)), step=0.1, min_value=0.0)
        tenth_percentage = st.number_input(
            "10th Percentage", value=float(academic.get("tenth_percentage", 0.0)), step=0.1, min_value=0.0
        )
        twelfth_percentage = st.number_input(
            "12th Percentage", value=float(academic.get("twelfth_percentage", 0.0)), step=0.1, min_value=0.0
        )
        active_backlogs = st.number_input(
            "Active Backlogs", value=int(academic.get("active_backlogs", 0)), step=1, min_value=0
        )
        skills_text = st.text_area("Skills (comma separated)", value=list_to_text(academic.get("skills", [])))

        resume_path = st.text_input("Resume Path", value=config.get("resume_path", ""))

        submitted = st.form_submit_button("Save Profile")

    if submitted:
        config["personal_info"] = {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "college": college,
            "department": department,
            "graduation_year": graduation_year,
            "USN.NO": Usn_No
        }
        config["academic_info"] = {
            "cgpa": cgpa,
            "tenth_percentage": tenth_percentage,
            "twelfth_percentage": twelfth_percentage,
            "active_backlogs": int(active_backlogs),
            "skills": parse_list_input(skills_text),
        }
        config["resume_path"] = resume_path
        save_config(config)
        st.success("Profile saved to user_config.json")

with preferences_tab:
    st.subheader("Preferences")
    with st.form("preferences_form"):
        preferences = config.get("preferences", {})
        min_ctc = st.number_input(
            "Minimum CTC (LPA)", value=float(preferences.get("min_ctc", 0)), step=0.5, min_value=0.0
        )
        roles_text = st.text_area(
            "Preferred Roles (comma separated)",
            value=list_to_text(preferences.get("preferred_roles", [])),
        )
        locations_text = st.text_area(
            "Preferred Locations (comma separated)",
            value=list_to_text(preferences.get("preferred_locations", [])),
        )
        auto_apply = st.checkbox(
            "Auto-apply when no criteria is found",
            value=bool(preferences.get("auto_apply_no_criteria", False)),
        )

        submitted_preferences = st.form_submit_button("Save Preferences")

    if submitted_preferences:
        config["preferences"] = {
            "min_ctc": min_ctc,
            "preferred_roles": parse_list_input(roles_text),
            "preferred_locations": parse_list_input(locations_text),
            "auto_apply_no_criteria": auto_apply,
        }
        save_config(config)
        st.success("Preferences saved to user_config.json")

with parser_tab:
    st.subheader("Test Job Parser")
    sample_text = st.text_area("Paste a placement message", height=220)
    parse_clicked = st.button("Parse Message")

    if parse_clicked:
        if not sample_text.strip():
            st.warning("Paste a message to parse.")
        else:
            bot = build_bot_for_parsing(config)
            job_info = bot.parse_job_posting(sample_text)
            match_details = bot.check_eligibility(job_info)
            st.markdown("**Parsed Job Info**")
            st.json(job_info)
            st.markdown("**Eligibility Check**")
            st.json(match_details)

with resume_tab:
    st.subheader("Resume Auto-Fill")
    st.write("Upload a PDF resume to auto-extract your details.")
    
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf")
    
    if uploaded_file:
        st.info("Processing resume...")
        
        # Extract text from PDF
        pdf_text = extract_text_from_pdf(uploaded_file)
        
        if pdf_text:
            # Extract details
            details = extract_resume_details(pdf_text)
            
            st.success("Resume processed successfully!")
            
            # Display extracted details
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Name:** " + (details["name"] or "Not found"))
                st.write("**Email:** " + (details["email"] or "Not found"))
                st.write("**college:** " + (details["college"] or "Not found"))
                st.write("**Department:** " + (details["department"] or "Not found"))
                st.write("**Graduation Year:** " + (details["graduation_year"] or "Not found")) 
                st.write("**USN.NO:** " + (details["USN.NO"] or "Not found"))
                st.write("**CGPA:** " + (str(details["cgpa"]) if details["cgpa"] else "Not found"))
            with col2:
                st.write("**Phone:** " + (details["phone"] or "Not found"))
                st.write("**Skills:** " + (", ".join(details["skills"]) or "Not found"))
            
            # Option to update profile
            if st.button("Update Profile with Extracted Details"):
                config["personal_info"]["full_name"] = details["name"]
                config["personal_info"]["email"] = details["email"]
                config["personal_info"]["phone"] = details["phone"]
                config["academic_info"]["skills"] = details["skills"]
                save_config(config)
                st.success("Profile updated with resume data!")
                st.rerun()

with logs_tab:
    st.subheader("Applications Log")
    if APPLICATIONS_LOG.exists():
        with APPLICATIONS_LOG.open("r", encoding="utf-8") as file:
            try:
                entries = json.load(file)
            except json.JSONDecodeError:
                entries = []
        if entries:
            st.dataframe(entries, use_container_width=True)
        else:
            st.info("No applications logged yet.")
    else:
        st.info("applications_log.json will appear after the first application.")
