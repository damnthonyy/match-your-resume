import anthropic

from lib.models import GapAnalysisReport, JobRequirements
from lib.prompts import (
    EXTRACTION_SYSTEM_PROMPT,
    EXTRACTION_USER_TEMPLATE,
    GAP_ANALYSIS_SYSTEM_PROMPT,
    GAP_ANALYSIS_USER_TEMPLATE,
)


def extract_job_requirements(
    job_text: str, model: str = "claude-sonnet-5", verbose: bool = False
) -> JobRequirements:
    client = anthropic.Anthropic()
    response = client.messages.parse(
        model=model,
        max_tokens=16000,
        output_config={"effort": "medium"},
        system=EXTRACTION_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": EXTRACTION_USER_TEMPLATE.format(job_text=job_text),
            }
        ],
        output_format=JobRequirements,
    )
    if verbose:
        print(f"[extract_job_requirements] usage: {response.usage}")
    return response.parsed_output


def analyze_gap(
    resume_text: str,
    job_requirements: JobRequirements,
    model: str = "claude-sonnet-5",
    verbose: bool = False,
) -> GapAnalysisReport:
    client = anthropic.Anthropic()
    response = client.messages.parse(
        model=model,
        max_tokens=16000,
        output_config={"effort": "high"},
        system=GAP_ANALYSIS_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": GAP_ANALYSIS_USER_TEMPLATE.format(
                    resume_text=resume_text,
                    job_requirements_json=job_requirements.model_dump_json(indent=2),
                ),
            }
        ],
        output_format=GapAnalysisReport,
    )
    if verbose:
        print(f"[analyze_gap] usage: {response.usage}")
    return response.parsed_output
