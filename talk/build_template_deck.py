"""Fill the official ICAC 2026 template with the talk content.

The template lives in ``assets/icac-2026-template.pptx``. Figures are built by
``make_deck.py`` and placed into the template's content areas.
"""

from __future__ import annotations

import copy
import shutil
import subprocess
from pathlib import Path

import qrcode
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from make_deck import fig_level, fig_skill_f1

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "assets" / "icac-2026-template.pptx"
FIGURES = HERE / "assets" / "figures"
OUT = HERE / "deck"
PAPER_ID = "564"
DECK = OUT / f"ICAC2026_{PAPER_ID}.pptx"
GITHUB_URL = "https://github.com/prdai/sfia-structured-skill-extraction"

NAVY = RGBColor(0x15, 0x2E, 0x50)
BODY = RGBColor(0x58, 0x67, 0x7A)


def set_text(shape, lines: list[str], size: float, color=BODY, space: int = 8) -> None:
    frame = shape.text_frame
    frame.clear()
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.space_after = Pt(space)
        for run in paragraph.runs:
            run.font.size = Pt(size)
            run.font.name = "Times New Roman"
            run.font.color.rgb = color


def drop(shape) -> None:
    shape._element.getparent().remove(shape._element)


def add_pic(slide, path: Path, x: float, y: float, width: float):
    with Image.open(path) as image:
        height = width * image.height / image.width
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(width), height=Inches(height))


def cite(slide, text: str) -> None:
    box = slide.shapes.add_textbox(Inches(10.2), Inches(5.72), Inches(2.0), Inches(0.25))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = False
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = PP_ALIGN.RIGHT
    for run in paragraph.runs:
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
        run.font.color.rgb = NAVY
        run.font.bold = True


def duplicate(deck, index: int):
    source = deck.slides[index]
    clone = deck.slides.add_slide(source.slide_layout)
    for shape in list(clone.shapes):
        drop(shape)
    rids = {}
    for rid, rel in source.part.rels.items():
        if "image" in rel.reltype:
            rids[rid] = clone.part.relate_to(rel.target_part, rel.reltype)
    for shape in source.shapes:
        element = copy.deepcopy(shape._element)
        for node in element.iter():
            for key, value in list(node.attrib.items()):
                if key.endswith("}embed") and value in rids:
                    node.set(key, rids[value])
        clone.shapes._spTree.append(element)
    return clone


def write(frame, parts: list[tuple[str, str]], size: float, space: int) -> None:
    """Write paragraphs made of (bold lead, rest) pairs."""
    frame.clear()
    for index, (lead, rest) in enumerate(parts):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(space)
        for text, bold, color in ((lead, True, NAVY), (rest, False, BODY)):
            if not text:
                continue
            run = paragraph.add_run()
            run.text = text
            run.font.size = Pt(size)
            run.font.name = "Times New Roman"
            run.font.bold = bold
            run.font.color.rgb = color


def stat(slide, x: float, y: float, figure: str, label: str) -> None:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(2.25), Inches(1.3))
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()
    number = frame.paragraphs[0]
    run = number.add_run()
    run.text = figure
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.name = "Times New Roman"
    run.font.color.rgb = RGBColor(0x94, 0x6F, 0x2E)
    caption = frame.add_paragraph()
    run = caption.add_run()
    run.text = label
    run.font.size = Pt(13)
    run.font.name = "Times New Roman"
    run.font.color.rgb = BODY


def build() -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(TEMPLATE, DECK)
    deck = Presentation(DECK)
    architecture = duplicate(deck, 3)

    title = deck.slides[0]
    for shape in title.shapes:
        if shape.name == "Presentation title":
            shape.width = Inches(11.5)
            shape.text_frame.clear()
            for index, line in enumerate(
                (
                    "From Lexical Baselines to Agentic Retrieval-Augmented Generation:",
                    "Structured Skill and Responsibility-Level Extraction",
                    "with the SFIA Framework",
                )
            ):
                paragraph = shape.text_frame.paragraphs[0] if index == 0 else shape.text_frame.add_paragraph()
                paragraph.text = line
                for run in paragraph.runs:
                    run.font.size = Pt(24)
                    run.font.name = "Times New Roman"
                    run.font.bold = True
                    run.font.color.rgb = NAVY
        elif shape.name == "Presenter name":
            set_text(shape, ["Presenter Name: Ranuga Disansa"], 16, NAVY)
        elif shape.name == "Coauthors":
            set_text(shape, ["Co-Authors\u2019 Names: U. S. Samarasinghe, Lasith Gunawardena"], 15, NAVY)
        elif shape.name == "Affiliation":
            set_text(shape, ["Affiliation: Informatics Institute of Technology, Colombo, Sri Lanka", "Department of Information Technology, University of Sri Jayewardenepura, Colombo, Sri Lanka"], 14, NAVY, space=0)

    context = deck.slides[1]
    drop(next(s for s in context.shapes if s.name == "Content placeholder"))
    box = context.shapes.add_textbox(Inches(0.85), Inches(1.45), Inches(6.9), Inches(4.3))
    box.text_frame.word_wrap = True
    write(
        box.text_frame,
        [
            ("Hiring is automated. ", "ATS and AI screeners now read most CVs and job ads before a person does."),
            ("The problem. ", "Each tool tags skills its own way (Python, Py, Python3), often with no level, so profiles cannot be compared."),
            ("A shared standard. ", "SFIA, the Skills Framework for the Information Age, defines 147 skills at seven responsibility levels."),
            ("Purpose. ", "One consistent SFIA skill and level matcher that any ATS can plug in; we compare five on 30 expert-mapped roles."),
        ],
        20,
        12,
    )
    add_pic(context, FIGURES / "flat-tags.png", 8.0, 1.45, 4.6)
    stat(context, 8.05, 3.75, "97.8%", "of Fortune 500 firms screen with an ATS [9]")
    stat(context, 10.45, 3.75, "43%", "of organisations use AI in HR, up from 26% in 2024 [10]")
    cite(context, "[1]")

    novelty = deck.slides[2]
    set_text(
        next(s for s in novelty.shapes if s.name == "Content placeholder"),
        [
            "Gap: ESCO and O*NET are regional frameworks.",
            "Gap: prior matchers predict skills but not levels.",
            "Gap: no LLM extraction targets SFIA.",
            "Gap: multi-agent designs untested on fixed skill lists.",
            "Contribution: a validated SFIA 9 corpus of 669 records.",
            "Contribution: five matchers and a released harness.",
        ],
        22,
        space=14,
    )
    cite(novelty, "[2, 3]")

    methodology = deck.slides[3]
    drop(next(s for s in methodology.shapes if s.name == "Content placeholder"))
    add_pic(methodology, FIGURES / "corpus-pipeline-figma.png", 1.55, 1.55, 10.2)
    cite(methodology, "[4\u20138]")

    results = deck.slides[4]
    drop(next(s for s in results.shapes if s.name == "Content placeholder"))
    add_pic(results, fig_skill_f1(), 1.55, 1.55, 10.2)

    results_cont = deck.slides[5]
    drop(next(s for s in results_cont.shapes if s.name == "Content placeholder"))
    add_pic(results_cont, fig_level(), 1.3, 1.6, 10.8)

    conclusion = deck.slides[6]
    conclusion_body = next(s for s in conclusion.shapes if s.name == "Content placeholder")
    conclusion_body.width = Inches(8.7)
    write(
        conclusion_body.text_frame,
        [
            ("Skills: ", "dense retrieval finds skills best (F1 0.23)."),
            ("Levels: ", "the same method guesses levels worst (18% exact). The agentic matcher gets 53%."),
            ("Takeaway: ", "predict the level directly, not from text similarity."),
            ("Agents: ", "a second agent doubles cost (167 s to 327 s per role) with no F1 gain."),
            ("Ceiling: ", "gold roles use SFIA 7 names, so even a perfect SFIA 9 match tops out at 0.69 recall."),
            ("Open: ", "corpus, code and explorer are on GitHub."),
        ],
        19,
        9,
    )
    cite(conclusion, "[1, 2]")
    qr_path = FIGURES / "qr-github.png"
    qrcode.make(GITHUB_URL).convert("RGB").save(qr_path)
    add_pic(conclusion, qr_path, 9.95, 1.85, 2.0)
    caption = conclusion.shapes.add_textbox(Inches(9.75), Inches(3.95), Inches(2.4), Inches(0.3))
    caption.text_frame.clear()
    paragraph = caption.text_frame.paragraphs[0]
    paragraph.text = "GitHub"
    paragraph.alignment = PP_ALIGN.CENTER
    for run in paragraph.runs:
        run.font.size = Pt(14)
        run.font.name = "Times New Roman"
        run.font.color.rgb = NAVY
        run.font.bold = True

    references = deck.slides[7]
    references_body = next(s for s in references.shapes if s.name == "Content placeholder")
    references_body.top = Inches(1.4)
    references_body.height = Inches(4.7)
    set_text(
        references_body,
        [
            "[1] SFIA Foundation. (2024). Skills Framework for the Information Age (SFIA 9). https://sfia-online.org/en/sfia-9",
            "[2] European Commission. (2024). European Skills, Competences, Qualifications and Occupations (ESCO). https://esco.ec.europa.eu",
            "[3] National Center for O*NET Development. (2024). O*NET OnLine. U.S. Department of Labor. https://www.onetonline.org",
            "[4] European Committee for Standardization. (2018). European ICT professionals role profiles - Part 1: 30 ICT profiles (CWA 16458-1:2018). CEN.",
            "[5] Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. Foundations and Trends in Information Retrieval, 3(4), 333-389. https://doi.org/10.1561/1500000019",
            "[6] Qwen Team. (2025). Qwen3 Embedding: Advancing text embedding and reranking through foundation models (arXiv:2506.05176). arXiv. https://arxiv.org/abs/2506.05176",
            "[7] Grattafiori, A., et al. (2024). The Llama 3 herd of models (arXiv:2407.21783). arXiv. https://arxiv.org/abs/2407.21783",
            "[8] CrewAI. (2025). CrewAI documentation. https://docs.crewai.com",
            "[9] Jobscan. (2025). Fortune 500 use applicant tracking systems. https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/",
            "[10] SHRM. (2025). 2025 talent trends: AI in HR. https://www.shrm.org/topics-tools/research/2025-talent-trends/ai-in-hr",
        ],
        15,
        space=3,
    )

    for shape in list(architecture.shapes):
        if shape.name == "Slide title":
            set_text(shape, ["Architecture and stack"], 32, NAVY)
            for run in shape.text_frame.paragraphs[0].runs:
                run.font.bold = True
        elif shape.name == "Content placeholder":
            drop(shape)
    add_pic(architecture, FIGURES / "architecture-stack.png", 1.55, 1.4, 10.2)
    slide_ids = deck.slides._sldIdLst
    architecture_id = list(slide_ids)[-1]
    slide_ids.remove(architecture_id)
    slide_ids.insert(4, architecture_id)
    for index in range(4, 9):
        for shape in deck.slides[index].shapes:
            if shape.name == "Slide number":
                frame = shape.text_frame
                frame.clear()
                paragraph = frame.paragraphs[0]
                paragraph.text = str(index + 1)
                paragraph.alignment = PP_ALIGN.CENTER
                for run in paragraph.runs:
                    run.font.size = Pt(15)
                    run.font.name = "Times New Roman"
                    run.font.color.rgb = RGBColor(0x94, 0x6F, 0x2E)

    deck.save(DECK)
    return DECK


def export_pdf(deck_path: Path) -> None:
    if shutil.which("libreoffice") is None:
        print("libreoffice not found; PPTX written without a PDF")
        return
    subprocess.run(
        ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT), str(deck_path)],
        check=True,
        capture_output=True,
    )


def main() -> None:
    deck_path = build()
    export_pdf(deck_path)
    print(f"wrote {deck_path}")


if __name__ == "__main__":
    main()
