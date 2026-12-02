"""
agents.py
---------
The Gemini model setup and the three agents from the notebook:

    Agent 1: resume_analyzer_agent(resume_text)
    Agent 2: job_matching_agent(resume_profile, job_description)
    Agent 3: skill_gap_agent(job_match_result)

The prompts and function signatures are unchanged from the notebook.

The only structural change: in the notebook the model was created once at the
top of the file using a Colab secret. Here it is created the first time it is
needed (and then reused), so that the API key is read safely at run time from
the environment / .env / Streamlit secrets instead of being hardcoded.
"""

from functools import lru_cache

from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)

from models import ResumeProfile, JobMatchResult, SkillGapResult
from utils.helper_functions import (
    get_google_api_key,
    get_model_name,
    get_embedding_model_name,
)


# ---------------------------------------------------------------------------
# Notebook Step 3: Initialize Gemini
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def get_llm():
    """Create the Gemini chat model (same settings as the notebook)."""
    return ChatGoogleGenerativeAI(
        model=get_model_name(),
        temperature=0,
        google_api_key=get_google_api_key()
    )


@lru_cache(maxsize=1)
def get_embeddings():
    """Create the Gemini embeddings model.

    The notebook created this object but none of the three agents use it,
    so it is kept here for completeness and is not called by the workflow.
    """
    return GoogleGenerativeAIEmbeddings(
        model=get_embedding_model_name(),
        google_api_key=get_google_api_key()
    )


# ---------------------------------------------------------------------------
# Notebook Steps 7.1 / 8.2 / 9.2: connect Gemini with the Pydantic schemas
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def get_resume_analyzer():
    return get_llm().with_structured_output(
        ResumeProfile,
        method="json_schema"
    )


@lru_cache(maxsize=1)
def get_job_matcher():
    return get_llm().with_structured_output(
        JobMatchResult,
        method="json_schema"
    )


@lru_cache(maxsize=1)
def get_skill_gap_analyzer():
    return get_llm().with_structured_output(
        SkillGapResult,
        method="json_schema"
    )


# ---------------------------------------------------------------------------
# Agent 1: Resume Analyzer Agent  (notebook Step 7.2)
# ---------------------------------------------------------------------------
def resume_analyzer_agent(resume_text):

    prompt = f"""
    You are a professional Resume Analyzer Agent.

    Carefully analyze the given resume.

    Extract the following information:

    1. Candidate name
    2. Education
    3. Technical skills
    4. Projects
    5. Work experience and internships
    6. Certifications

    Important instructions:
    - Extract only information available in the resume.
    - Do not invent any information.
    - Do not assume skills that are not mentioned.
    - If any information is missing, return an empty list.

    Resume Content:
    {resume_text}
    """

    result = get_resume_analyzer().invoke(prompt)

    return result


# ---------------------------------------------------------------------------
# Agent 2: Job Matching Agent  (notebook Step 8.3)
# ---------------------------------------------------------------------------
def job_matching_agent(resume_profile, job_description):

    prompt = f"""
    You are an accurate and strict Job Matching Agent.

    Compare the candidate's resume with the job description.

    CANDIDATE RESUME:
    {resume_profile.model_dump()}

    JOB DESCRIPTION:
    {job_description}

    Instructions:

    1. Extract all distinct technical skills explicitly
       required in the job description.

    2. Classify each required skill into exactly one category.

    MATCHED SKILLS:
    - Candidate explicitly mentions the skill.
    - Accept equivalent names and technologies.
    - Provide exact resume evidence.

    RELATED SKILLS:
    - Candidate has genuinely relevant knowledge.
    - Provide supporting resume evidence.
    - Do not assume knowledge based on similar names.

    MISSING SKILLS:
    - Required skills without sufficient resume evidence.

    IMPORTANT RULES:
    - Gemini API or Groq API does not automatically prove
      REST API development experience.
    - Project titles alone do not prove technical skills.
    - Do not invent experience or skills.
    - Do not count related skills as matched.
    - Avoid duplicate skills.
    - Consider actual job requirements only.

    3. Calculate match_score using:

    (Number of matched required skills /
    Total distinct required skills) * 100

    4. If no required skills are found, return 0.

    Return the results in the specified structure.
    """

    result = get_job_matcher().invoke(prompt)

    return result


# ---------------------------------------------------------------------------
# Agent 3: Skill Gap Analyzer Agent  (notebook Step 9.3)
# ---------------------------------------------------------------------------
def skill_gap_agent(job_match_result):

    prompt = f"""
    You are a professional Skill Gap Analysis Agent.

    Analyze the candidate's job matching results.

    JOB MATCHING RESULTS:
    {job_match_result.model_dump()}

    Your responsibilities:

    1. Identify all missing skills.
    2. Explain why each missing skill is important
       for the target job.
    3. Suggest important topics to learn.
    4. Recommend practical exercises or projects.
    5. Give beginner-friendly learning suggestions.

    Important instructions:

    - Focus only on missing skills.
    - Do not recommend skills already matched.
    - Do not assume the candidate knows something
      without resume evidence.
    - Keep explanations simple and practical.
    - Avoid unnecessary recommendations.
    - Do not invent job requirements.

    Return the results in the specified structure.
    """

    result = get_skill_gap_analyzer().invoke(prompt)

    return result
