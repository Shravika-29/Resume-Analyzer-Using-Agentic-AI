"""
models.py
---------
All Pydantic output schemas used by the three agents.

These are copied unchanged from the notebook:
    - Step 5.1  -> ResumeProfile          (Agent 1 output)
    - Step 8.1  -> SkillMatch, JobMatchResult   (Agent 2 output)
    - Step 9.1  -> SkillRecommendation, SkillGapResult  (Agent 3 output)
"""

from typing import List

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Agent 1: Resume Analyzer output
# ---------------------------------------------------------------------------
class ResumeProfile(BaseModel):

    name: str = Field(
        description="Candidate's name"
    )

    education: List[str] = Field(
        default_factory=list,
        description="Educational qualifications"
    )

    skills: List[str] = Field(
        default_factory=list,
        description="Technical skills"
    )

    projects: List[str] = Field(
        default_factory=list,
        description="Projects completed by the candidate"
    )

    experience: List[str] = Field(
        default_factory=list,
        description="Work experience or internships"
    )

    certifications: List[str] = Field(
        default_factory=list,
        description="Certifications completed"
    )


# ---------------------------------------------------------------------------
# Agent 2: Job Matching output
# ---------------------------------------------------------------------------
class SkillMatch(BaseModel):

    skill: str = Field(
        description="Skill identified in the job description"
    )

    evidence: str = Field(
        description="Evidence from the candidate's resume"
    )


class JobMatchResult(BaseModel):

    company: str = Field(
        description="Company name"
    )

    role: str = Field(
        description="Job role"
    )

    match_score: float = Field(
        description="Resume matching percentage from 0 to 100"
    )

    matched_skills: List[SkillMatch] = Field(
        default_factory=list
    )

    related_skills: List[SkillMatch] = Field(
        default_factory=list
    )

    missing_skills: List[str] = Field(
        default_factory=list
    )


# ---------------------------------------------------------------------------
# Agent 3: Skill Gap Analyzer output
# ---------------------------------------------------------------------------
class SkillRecommendation(BaseModel):

    skill: str = Field(
        description="Missing skill to learn"
    )

    importance: str = Field(
        description="Why this skill is important for the job"
    )

    topics_to_learn: List[str] = Field(
        default_factory=list,
        description="Important topics to study"
    )

    practical_tasks: List[str] = Field(
        default_factory=list,
        description="Practical exercises to improve this skill"
    )


class SkillGapResult(BaseModel):

    missing_skills: List[SkillRecommendation] = Field(
        default_factory=list
    )
