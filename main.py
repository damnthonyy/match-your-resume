import argparse
import sys

from dotenv import load_dotenv

load_dotenv()

from lib.claude_api import analyze_gap, extract_job_requirements
from lib.extract_text import extract_text
from lib.report import build_markdown_report, write_report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse le gap entre un CV et une fiche de poste pour optimiser le passage des filtres ATS/LLM."
    )
    parser.add_argument("--resume", "-r", required=True, help="Chemin vers le CV (.pdf, .docx, .txt)")
    parser.add_argument("--job", "-j", required=True, help="Chemin vers le fichier texte de la fiche de poste")
    parser.add_argument("--output", "-o", help="Chemin du rapport markdown en sortie")
    parser.add_argument("--model", default="claude-sonnet-5", help="Modèle Claude à utiliser")
    parser.add_argument("--verbose", "-v", action="store_true", help="Affiche le JSON intermédiaire et l'usage de tokens")
    args = parser.parse_args()

    print(f"Extraction du texte du CV depuis {args.resume}...")
    resume_text = extract_text(args.resume)
    if args.verbose:
        print(f"[cv] {len(resume_text)} caractères extraits")

    print(f"Lecture de la fiche de poste depuis {args.job}...")
    job_text = extract_text(args.job)

    print("Extraction des exigences de l'offre via Claude...")
    job_requirements = extract_job_requirements(job_text, model=args.model, verbose=args.verbose)
    if args.verbose:
        print(job_requirements.model_dump_json(indent=2))

    print("Analyse du gap CV / offre via Claude...")
    gap_analysis = analyze_gap(resume_text, job_requirements, model=args.model, verbose=args.verbose)
    if args.verbose:
        print(gap_analysis.model_dump_json(indent=2))

    report_content = build_markdown_report(job_requirements, gap_analysis, model=args.model)
    report_path = write_report(report_content, args.output)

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
    print(f"\nRapport écrit dans : {report_path}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)
