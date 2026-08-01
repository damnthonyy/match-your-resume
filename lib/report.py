from datetime import datetime
from pathlib import Path

from lib.models import GapAnalysisReport, JobRequirements

STATUS_ICON = {"present": "✅ Présent", "weak": "⚠️ Faible", "missing": "❌ Manquant"}


def build_markdown_report(
    job_requirements: JobRequirements, gap_analysis: GapAnalysisReport, model: str
) -> str:
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    company = job_requirements.company or "—"

    lines = [
        f"# Rapport de matching CV / Offre — {job_requirements.job_title} @ {company}",
        "",
        f"*Généré le {date} avec {model}*",
        "",
        f"## Score global de correspondance : {gap_analysis.match_score}/100",
        "",
        gap_analysis.score_explanation,
        "",
        "## Mots-clés et compétences",
        "",
        "| Mot-clé | Catégorie | Importance | Statut | Preuve dans le CV |",
        "|---|---|---|---|---|",
    ]

    for kw in gap_analysis.keywords:
        evidence = kw.evidence_in_resume or "—"
        lines.append(
            f"| {kw.term} | {kw.category} | {kw.importance} | "
            f"{STATUS_ICON.get(kw.status, kw.status)} | {evidence} |"
        )

    missing_required = [
        kw
        for kw in gap_analysis.keywords
        if kw.status == "missing" and kw.importance == "required"
    ]
    weak_or_missing_priority = [
        kw
        for kw in gap_analysis.keywords
        if kw.status in ("missing", "weak") and kw.importance in ("required", "preferred")
    ]

    lines += ["", "### Priorités (exigences required/preferred manquantes ou faibles)"]
    if weak_or_missing_priority:
        for kw in weak_or_missing_priority:
            suggestion = kw.suggestion or "aucune trace dans le CV actuel"
            lines.append(f"- **{kw.term}** ({kw.importance}) — {suggestion}")
    else:
        lines.append("- Aucune — toutes les exigences required/preferred sont couvertes.")

    lines += ["", "## Suggestions de reformulation par section", ""]
    for s in gap_analysis.section_suggestions:
        lines.append(f"### {s.section}")
        if s.current_text:
            lines.append(f"**Texte actuel du CV :** {s.current_text}")
        lines.append(f"**Suggestion :** {s.suggested_rewrite}")
        lines.append(f"**Pourquoi :** {s.rationale}")
        lines.append("")

    lines += ["## Recommandations générales", ""]
    for rec in gap_analysis.overall_recommendations:
        lines.append(f"- {rec}")

    lines += ["", "## Note d'honnêteté", "", f"> {gap_analysis.honesty_note}"]

    return "\n".join(lines)


def write_report(content: str, output_path: str | None = None) -> Path:
    if output_path:
        path = Path(output_path)
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path("reports") / f"report_{timestamp}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path
