from pathlib import Path

from lib.models import TailoredResume


def build_tailored_resume_markdown(
    tailored: TailoredResume, leaked_keywords: list[str] | None = None
) -> str:
    lines: list[str] = []

    if leaked_keywords:
        lines += [
            "> ⚠️ **CONTRÔLE ANTI-HALLUCINATION** : les mots-clés suivants, marqués "
            "'missing' dans le rapport de gap, ont été détectés dans le texte ci-dessous — "
            "à vérifier et corriger manuellement avant tout usage :",
            "> " + ", ".join(leaked_keywords),
            "",
        ]

    for block in tailored.blocks:
        if block.block_type == "header":
            lines.append(block.adapted_text or block.original_text or "")
            lines.append("")
            continue

        lines.append(f"## {block.section_name}")
        if block.block_type in ("experience", "projects"):
            header_bits = [b for b in (block.title, block.company, block.dates, block.location) if b]
            if header_bits:
                lines.append(f"**{' — '.join(header_bits)}**")
            for bullet in block.bullets:
                lines.append(f"- {bullet.adapted_text}")
        else:
            lines.append(block.adapted_text or block.original_text or "")
        lines.append("")

    lines += ["## Résumé des changements", ""]
    lines += [f"- {c}" for c in tailored.changes_summary]
    lines += ["", f"> {tailored.honesty_note}"]

    return "\n".join(lines)


def build_tailored_resume_docx(tailored: TailoredResume, output_path: Path) -> None:
    from docx import Document

    doc = Document()

    for block in tailored.blocks:
        if block.block_type == "header":
            doc.add_paragraph(block.adapted_text or block.original_text or "")
            continue

        doc.add_heading(block.section_name, level=2)
        if block.block_type in ("experience", "projects"):
            header_bits = [b for b in (block.title, block.company, block.dates, block.location) if b]
            if header_bits:
                p = doc.add_paragraph()
                p.add_run(" — ".join(header_bits)).bold = True
            for bullet in block.bullets:
                doc.add_paragraph(bullet.adapted_text, style="List Bullet")
        else:
            doc.add_paragraph(block.adapted_text or block.original_text or "")

    doc.add_heading("Résumé des changements", level=2)
    for c in tailored.changes_summary:
        doc.add_paragraph(c, style="List Bullet")
    doc.add_paragraph(tailored.honesty_note)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
