import argparse
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from lib.ai_pipeline import analyze_gap, extract_job_requirements, find_forbidden_keyword_leaks, tailor_resume
from lib.extract_text import extract_text
from lib.handler_ai import get_handler
from lib.report import build_markdown_report, write_report
from lib.resume_writer import build_tailored_resume_docx, build_tailored_resume_markdown


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse le gap entre un CV et une fiche de poste, et génère un CV adapté pour optimiser le passage des filtres ATS/LLM."
    )
    parser.add_argument("--resume", "-r", required=True, help="Chemin vers le CV (.pdf, .docx, .txt)")
    parser.add_argument("--job", "-j", required=True, help="Chemin vers le fichier texte de la fiche de poste")
    parser.add_argument("--output", "-o", help="Chemin du rapport de gap markdown en sortie")
    parser.add_argument(
        "--provider",
        default=None,
        choices=["anthropic", "openai"],
        help="Fournisseur LLM (défaut : anthropic, ou variable d'env AI_PROVIDER)",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Modèle à utiliser (défaut dépend du provider, ou variable d'env AI_MODEL)",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Affiche le JSON intermédiaire et l'usage de tokens")
    args = parser.parse_args()

    handler = get_handler(provider=args.provider, model=args.model)
    print(f"Fournisseur LLM : {type(handler).__name__} — modèle : {handler.model}")

    print(f"Extraction du texte du CV depuis {args.resume}...")
    resume_text = extract_text(args.resume)
    if args.verbose:
        print(f"[cv] {len(resume_text)} caractères extraits")

    print(f"Lecture de la fiche de poste depuis {args.job}...")
    job_text = extract_text(args.job)

    print("Extraction des exigences de l'offre via le LLM...")
    job_requirements = extract_job_requirements(job_text, handler=handler, verbose=args.verbose)
    if args.verbose:
        print(job_requirements.model_dump_json(indent=2))

    print("Analyse du gap CV / offre via le LLM...")
    gap_analysis = analyze_gap(resume_text, job_requirements, handler=handler, verbose=args.verbose)
    if args.verbose:
        print(gap_analysis.model_dump_json(indent=2))

    print("Génération du CV adapté via le LLM...")
    tailored = tailor_resume(resume_text, job_requirements, gap_analysis, handler=handler, verbose=args.verbose)
    if args.verbose:
        print(tailored.model_dump_json(indent=2))

    leaks = find_forbidden_keyword_leaks(tailored, gap_analysis)
    if leaks:
        print("\nATTENTION — mots-clés interdits détectés dans le CV généré :", file=sys.stderr)
        for term, location in leaks:
            print(f"  - {term!r} dans {location}", file=sys.stderr)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = Path("reports")

    report_content = build_markdown_report(job_requirements, gap_analysis, model=handler.model)
    report_path = write_report(report_content, args.output or str(reports_dir / f"report_{timestamp}.md"))

    tailored_md_content = build_tailored_resume_markdown(tailored, leaked_keywords=[t for t, _ in leaks])
    tailored_md_path = write_report(tailored_md_content, reports_dir / f"tailored_resume_{timestamp}.md")

    tailored_docx_path = reports_dir / f"tailored_resume_{timestamp}.docx"
    build_tailored_resume_docx(tailored, tailored_docx_path)

    print()
    print(f"Score de correspondance : {gap_analysis.match_score}/100")
    missing_required = [
        kw for kw in gap_analysis.keywords if kw.status == "missing" and kw.importance == "required"
    ]
    if missing_required:
        print("Top mots-clés 'required' manquants :")
        for kw in missing_required[:5]:
            print(f"  - {kw.term}")
    else:
        print("Aucune exigence 'required' manquante.")

    print(f"\nRapport de gap        : {report_path}")
    print(f"CV adapté (markdown)  : {tailored_md_path}")
    print(f"CV adapté (docx)      : {tailored_docx_path}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)
