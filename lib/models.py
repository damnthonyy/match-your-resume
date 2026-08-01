from typing import Literal, Optional

from pydantic import BaseModel


class RequirementItem(BaseModel):
    term: str
    category: Literal[
        "technical_skill",
        "soft_skill",
        "tool_or_technology",
        "certification",
        "language",
        "domain_knowledge",
        "education",
        "experience_years",
        "other",
    ]
    importance: Literal["required", "preferred", "nice_to_have"]
    source_snippet: str


class JobRequirements(BaseModel):
    job_title: str
    company: Optional[str] = None
    requirements: list[RequirementItem]
    summary: str


class KeywordStatus(BaseModel):
    term: str
    category: str
    importance: str
    status: Literal["present", "weak", "missing"]
    evidence_in_resume: Optional[str] = None
    suggestion: Optional[str] = None


class SectionSuggestion(BaseModel):
    section: str
    current_text: Optional[str] = None
    suggested_rewrite: str
    rationale: str


class GapAnalysisReport(BaseModel):
    match_score: int
    score_explanation: str
    keywords: list[KeywordStatus]
    section_suggestions: list[SectionSuggestion]
    overall_recommendations: list[str]
    honesty_note: str
