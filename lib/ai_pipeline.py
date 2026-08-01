import re

from lib.handler_ai import AIHandler
from lib.models import GapAnalysisReport, JobRequirements, TailoredResume
from lib.prompts import (
    EXTRACTION_SYSTEM_PROMPT,
    EXTRACTION_USER_TEMPLATE,
    GAP_ANALYSIS_SYSTEM_PROMPT,
    GAP_ANALYSIS_USER_TEMPLATE,
    TAILOR_RESUME_SYSTEM_PROMPT,
    TAILOR_RESUME_USER_TEMPLATE,
)


def extract_job_requirements(
    job_text: str, handler: AIHandler, verbose: bool = False
) -> JobRequirements:
    return handler.generate_structured(
        system=EXTRACTION_SYSTEM_PROMPT,
        user=EXTRACTION_USER_TEMPLATE.format(job_text=job_text),
        output_model=JobRequirements,
        effort="medium",
        verbose=verbose,
    )


def analyze_gap(
    resume_text: str,
    job_requirements: JobRequirements,
    handler: AIHandler,
    verbose: bool = False,
) -> GapAnalysisReport:
    return handler.generate_structured(
        system=GAP_ANALYSIS_SYSTEM_PROMPT,
        user=GAP_ANALYSIS_USER_TEMPLATE.format(
            resume_text=resume_text,
            job_requirements_json=job_requirements.model_dump_json(indent=2),
        ),
        output_model=GapAnalysisReport,
        effort="high",
        verbose=verbose,
    )


def tailor_resume(
    resume_text: str,
    job_requirements: JobRequirements,
    gap_analysis: GapAnalysisReport,
    handler: AIHandler,
    verbose: bool = False,
) -> TailoredResume:
    allowed_terms = [kw.term for kw in gap_analysis.keywords if kw.status in ("present", "weak")]
    forbidden_terms = [kw.term for kw in gap_analysis.keywords if kw.status == "missing"]
    allowed_str = ", ".join(allowed_terms) or "(aucun)"
    forbidden_str = ", ".join(forbidden_terms) or "(aucun)"

    return handler.generate_structured(
        system=TAILOR_RESUME_SYSTEM_PROMPT.format(
            allowed_keywords=allowed_str, forbidden_keywords=forbidden_str
        ),
        user=TAILOR_RESUME_USER_TEMPLATE.format(
            resume_text=resume_text,
            job_requirements_json=job_requirements.model_dump_json(indent=2),
            gap_analysis_json=gap_analysis.model_dump_json(indent=2),
            allowed_keywords=allowed_str,
            forbidden_keywords=forbidden_str,
        ),
        output_model=TailoredResume,
        effort="high",
        verbose=verbose,
    )


def find_forbidden_keyword_leaks(
    tailored: TailoredResume, gap_analysis: GapAnalysisReport
) -> list[tuple[str, str]]:
    """Garde-fou déterministe (2e ligne de défense, sans appel LLM) : vérifie qu'aucun
    mot-clé 'missing' n'apparaît dans le texte généré. Retourne (terme, localisation)."""
    forbidden = [kw.term for kw in gap_analysis.keywords if kw.status == "missing"]
    if not forbidden:
        return []
    leaks: list[tuple[str, str]] = []

    def _check(text: str | None, location: str) -> None:
        if not text:
            return
        for term in forbidden:
            pattern = r"\b" + re.escape(term) + r"\b"
            if re.search(pattern, text, re.IGNORECASE):
                leaks.append((term, location))

    for block in tailored.blocks:
        _check(block.adapted_text, f"{block.section_name} (bloc {block.block_type})")
        for i, bullet in enumerate(block.bullets):
            _check(bullet.adapted_text, f"{block.section_name} — bullet #{i + 1}")
    return leaks
