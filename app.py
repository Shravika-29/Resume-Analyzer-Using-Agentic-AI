"""
app.py
------
Streamlit user interface for the Agentic AI Resume Analyzer & Job Matching System.

Run with:   streamlit run app.py

Workflow:
    1. Upload resume PDF + job description PDF
    2. Extract the text from both PDFs
    3. Run the 3 agents through LangGraph (Resume Analyzer -> Job Matching -> Skill Gap)
    4. Show the results
    5. Let the user download the final PDF report
"""

import streamlit as st

from resume_parser import extract_text_from_pdf, PDFExtractionError
from graph_workflow import run_workflow, AGENT_STEPS
from report_generator import generate_pdf_report
from utils.helper_functions import (
    get_google_api_key,
    get_model_name,
    has_api_key,
    clamp_score,
    escape_markdown,
    MissingAPIKeyError,
)


# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Agentic AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
)


# ---------------------------------------------------------------------------
# Running the analysis
# ---------------------------------------------------------------------------
def run_analysis(resume_file, jd_file):
    """Extract text, run the LangGraph workflow and build the PDF report."""

    # Fail early if there is no API key
    get_google_api_key()

    # Steps 1-2: extract text from both PDFs
    with st.spinner("Extracting text from the PDF files..."):
        resume_text = extract_text_from_pdf(resume_file, label="resume")
        job_description = extract_text_from_pdf(jd_file, label="job description")

    # Steps 3-6: run the three agents
    step_names = [node for node, _ in AGENT_STEPS]
    step_labels = {node: label for node, label in AGENT_STEPS}
    total_steps = len(AGENT_STEPS)

    progress_bar = st.progress(0.0, text=f"Running {AGENT_STEPS[0][1]}...")

    def on_agent_finished(node_name):
        finished = step_names.index(node_name) + 1
        if finished < total_steps:
            next_label = step_labels[step_names[finished]]
            progress_bar.progress(
                finished / total_steps, text=f"Running {next_label}..."
            )
        else:
            progress_bar.progress(1.0, text="All agents completed.")

    with st.spinner("The agents are working. This can take a minute..."):
        final_result = run_workflow(
            resume_text,
            job_description,
            progress_callback=on_agent_finished,
        )

    # Step 7: build the downloadable PDF report
    with st.spinner("Generating the PDF report..."):
        pdf_bytes = generate_pdf_report(
            final_result["resume_profile"],
            final_result["job_match_result"],
            final_result["skill_gap_result"],
        )

    progress_bar.empty()

    return {
        "resume_profile": final_result["resume_profile"],
        "job_match": final_result["job_match_result"],
        "skill_gap": final_result["skill_gap_result"],
        "pdf_bytes": pdf_bytes,
    }


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def show_bullets(items, empty_text="Nothing found in the resume."):
    """Show a list of strings as bullet points."""
    if not items:
        st.caption(empty_text)
        return
    for item in items:
        st.markdown(f"- {escape_markdown(item)}")


def render_candidate_section(profile):
    st.header("1. Candidate Information")
    st.subheader(profile.name)

    col_left, col_right = st.columns(2)

    with col_left:
        with st.expander("🎓 Education", expanded=True):
            show_bullets(profile.education)
        with st.expander("💼 Experience / Internships", expanded=True):
            show_bullets(profile.experience)

    with col_right:
        with st.expander("🏆 Certifications", expanded=True):
            show_bullets(profile.certifications)
        with st.expander("🚀 Projects", expanded=True):
            show_bullets(profile.projects)

    with st.expander("🛠️ Technical Skills", expanded=True):
        if profile.skills:
            st.markdown(escape_markdown(", ".join(profile.skills)))
        else:
            st.caption("No skills found in the resume.")


def render_matching_section(job_match):
    st.header("2. Job Matching Result")

    score = clamp_score(job_match.match_score)

    col_company, col_role, col_score = st.columns(3)
    col_company.metric("Company", job_match.company or "-")
    col_role.metric("Role", job_match.role or "-")
    col_score.metric("Match Score", f"{score:.0f}%")

    st.progress(score / 100)

    col_matched, col_related, col_missing = st.columns(3)
    col_matched.metric("Matched Skills", len(job_match.matched_skills))
    col_related.metric("Related Skills", len(job_match.related_skills))
    col_missing.metric("Missing Skills", len(job_match.missing_skills))

    tab_matched, tab_related, tab_missing = st.tabs(
        ["✅ Matched Skills", "🔄 Related Skills", "❌ Missing Skills"]
    )

    with tab_matched:
        if job_match.matched_skills:
            st.dataframe(
                [
                    {"Skill": item.skill, "Evidence from resume": item.evidence}
                    for item in job_match.matched_skills
                ],
                hide_index=True,
            )
        else:
            st.caption("No matched skills.")

    with tab_related:
        if job_match.related_skills:
            st.dataframe(
                [
                    {"Skill": item.skill, "Supporting evidence": item.evidence}
                    for item in job_match.related_skills
                ],
                hide_index=True,
            )
        else:
            st.caption("No related skills.")

    with tab_missing:
        show_bullets(job_match.missing_skills, empty_text="No missing skills. 🎉")


def render_skill_gap_section(skill_gap):
    st.header("3. Skill Gap Recommendations")

    if not skill_gap.missing_skills:
        st.success("No skill gaps found for this job.")
        return

    for item in skill_gap.missing_skills:
        with st.expander(f"📌 {item.skill}"):
            st.markdown("**Why it matters**")
            st.write(item.importance)

            col_topics, col_tasks = st.columns(2)
            with col_topics:
                st.markdown("**Topics to learn**")
                show_bullets(item.topics_to_learn, empty_text="-")
            with col_tasks:
                st.markdown("**Practical tasks**")
                show_bullets(item.practical_tasks, empty_text="-")


def render_download_section(pdf_bytes):
    st.header("4. Download Report")
    st.download_button(
        label="📥 Download Final PDF Report",
        data=pdf_bytes,
        file_name="Job_Assistant_Report.pdf",
        mime="application/pdf",
        type="primary",
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("About")
    st.write(
        "Three AI agents, coordinated by LangGraph, analyze your resume "
        "against a job description."
    )
    for number, (_, label) in enumerate(AGENT_STEPS, start=1):
        st.markdown(f"**{number}.** {label}")

    st.divider()
    st.caption(f"Model: `{get_model_name()}`")
    if has_api_key():
        st.success("API key found")
    else:
        st.error("API key missing")
        st.caption(
            "Local: add GOOGLE_API_KEY to your `.env` file. "
            "Streamlit Cloud: add it under App settings -> Secrets."
        )


# ---------------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------------
st.title("📄 Agentic AI Resume Analyzer & Job Matching System")
st.write(
    "Upload your resume and a job description (both as PDF). The system will "
    "extract your profile, calculate how well you match the job, and suggest "
    "what to learn to close the skill gaps."
)

upload_left, upload_right = st.columns(2)

with upload_left:
    resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"], key="resume_pdf")

with upload_right:
    jd_file = st.file_uploader(
        "Upload Job Description (PDF)", type=["pdf"], key="jd_pdf"
    )

if st.button("🔍 Analyze Resume", type="primary"):

    if resume_file is None or jd_file is None:
        st.warning("Please upload both the resume PDF and the job description PDF.")
    else:
        # Clear any previous results before starting a new analysis
        st.session_state.pop("results", None)

        try:
            st.session_state["results"] = run_analysis(resume_file, jd_file)
        except MissingAPIKeyError as error:
            st.error(str(error))
        except PDFExtractionError as error:
            st.error(str(error))
        except ValueError as error:
            st.error(f"Invalid input: {error}")
        except Exception as error:
            st.error(
                "Something went wrong while running the agents. Please check "
                "your API key, internet connection and model name, then try again."
            )
            with st.expander("Technical details"):
                st.code(f"{type(error).__name__}: {error}")

# Results are kept in session_state so they stay visible when the user clicks
# the download button (Streamlit re-runs the script on every click).
results = st.session_state.get("results")

if results:
    st.divider()
    render_candidate_section(results["resume_profile"])
    st.divider()
    render_matching_section(results["job_match"])
    st.divider()
    render_skill_gap_section(results["skill_gap"])
    st.divider()
    render_download_section(results["pdf_bytes"])
