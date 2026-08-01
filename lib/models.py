from typing import Literal, Optional

from pydantic import BaseModel, Field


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


class ResumeBullet(BaseModel):
    original_text: str
    adapted_text: str
    keywords_reinforced: list[str] = Field(default_factory=list)


class ResumeBlock(BaseModel):
    block_type: Literal["header", "experience", "skills", "education", "projects", "other"]
    section_name: str
    # Recopiés VERBATIM depuis le CV d'origine pour les blocs experience/education/projects —
    # jamais reformulés par le LLM.
    company: Optional[str] = None
    title: Optional[str] = None
    dates: Optional[str] = None
    location: Optional[str] = None
    # Blocs à bullet points (experience, projects)
    bullets: list[ResumeBullet] = Field(default_factory=list)
    # Blocs simples (header, skills, education, other)
    original_text: Optional[str] = None
    adapted_text: Optional[str] = None


class TailoredResume(BaseModel):
    blocks: list[ResumeBlock]
    changes_summary: list[str]
    keywords_never_added: list[str]
    honesty_note: str
