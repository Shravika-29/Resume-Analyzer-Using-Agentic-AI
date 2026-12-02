"""
graph_workflow.py
-----------------
The LangGraph workflow that connects the three agents.

Everything below is the notebook's Step 10 (state, nodes, edges, compile).
The execution order is unchanged:

    START -> resume_analyzer -> job_matcher -> skill_gap_analyzer -> END

`run_workflow()` is a small wrapper that the Streamlit app calls. It runs the
graph with `stream_mode="updates"` so the app can show progress after each
agent finishes. The graph itself is exactly the same as in the notebook.
"""

from functools import lru_cache
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from agents import (
    resume_analyzer_agent,
    job_matching_agent,
    skill_gap_agent,
)


# ---------------------------------------------------------------------------
# Notebook Step 10.3: State structure
# ---------------------------------------------------------------------------
class JobAssistantState(TypedDict):

    # Input data
    resume_text: str
    job_description: str

    # Agent 1 output
    resume_profile: Any

    # Agent 2 output
    job_match_result: Any

    # Agent 3 output
    skill_gap_result: Any


# ---------------------------------------------------------------------------
# Notebook Step 10.4: Agent nodes
# ---------------------------------------------------------------------------
def resume_node(state: JobAssistantState):

    print("Running Resume Analyzer Agent...")

    resume_profile = resume_analyzer_agent(
        state["resume_text"]
    )

    return {
        "resume_profile": resume_profile
    }


def job_matching_node(state: JobAssistantState):

    print("Running Job Matching Agent...")

    job_match_result = job_matching_agent(
        state["resume_profile"],
        state["job_description"]
    )

    return {
        "job_match_result": job_match_result
    }


def skill_gap_node(state: JobAssistantState):

    print("Running Skill Gap Analyzer Agent...")

    skill_gap_result = skill_gap_agent(
        state["job_match_result"]
    )

    return {
        "skill_gap_result": skill_gap_result
    }


# Execution order + display names (the Streamlit app uses these for progress).
AGENT_STEPS = [
    ("resume_analyzer", "Resume Analyzer Agent"),
    ("job_matcher", "Job Matching Agent"),
    ("skill_gap_analyzer", "Skill Gap Analyzer Agent"),
]


# ---------------------------------------------------------------------------
# Notebook Step 10.5: Build the LangGraph workflow
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def build_graph():

    workflow = StateGraph(JobAssistantState)

    # Add three agent nodes
    workflow.add_node("resume_analyzer", resume_node)

    workflow.add_node("job_matcher", job_matching_node)

    workflow.add_node("skill_gap_analyzer", skill_gap_node)

    # Define execution order
    workflow.add_edge(START, "resume_analyzer")

    workflow.add_edge("resume_analyzer", "job_matcher")

    workflow.add_edge("job_matcher", "skill_gap_analyzer")

    workflow.add_edge("skill_gap_analyzer", END)

    # Compile the workflow
    return workflow.compile()


# ---------------------------------------------------------------------------
# Notebook Step 10.6: Execute the complete workflow
# ---------------------------------------------------------------------------
def run_workflow(resume_text, job_description, progress_callback=None):
    """Run the three agents through LangGraph and return the final state.

    Parameters
    ----------
    resume_text : str
        Text extracted from the resume PDF.
    job_description : str
        Text extracted from the job description PDF.
    progress_callback : callable, optional
        Called as progress_callback(node_name) after each agent finishes.

    Returns
    -------
    dict with the keys: resume_text, job_description, resume_profile,
    job_match_result, skill_gap_result  (same as `final_result` in the notebook)
    """
    if not resume_text or not resume_text.strip():
        raise ValueError("The resume text is empty.")
    if not job_description or not job_description.strip():
        raise ValueError("The job description text is empty.")

    graph = build_graph()

    initial_state = {
        "resume_text": resume_text,
        "job_description": job_description
    }

    final_result = dict(initial_state)

    # stream_mode="updates" yields {node_name: {state keys it returned}}
    for update in graph.stream(initial_state, stream_mode="updates"):
        for node_name, node_output in update.items():
            if node_output:
                final_result.update(node_output)
            if progress_callback:
                progress_callback(node_name)

    # Safety check: make sure all three agents produced a result
    for key in ("resume_profile", "job_match_result", "skill_gap_result"):
        if final_result.get(key) is None:
            raise RuntimeError(
                f"The workflow finished but '{key}' is missing. "
                "One of the agents did not return a result."
            )

    return final_result
