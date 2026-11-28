from pathlib import Path
import csv

from docx import Document
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dataset"
DATA.mkdir(exist_ok=True)

TOPICS = [
    ("astronomy", "stars and galaxies", "Astronomy studies stars, galaxies, planets, and cosmic evolution."),
    ("biology", "genetics and cells", "Biology explains cells, genetics, organisms, and biological systems."),
    ("chemistry", "atoms and reactions", "Chemistry examines chemical reactions, atoms, molecules, chemical bonds, and reactions."),
    ("computer science", "algorithms and software", "Computer science covers algorithms, programming, networks, and intelligent software."),
    ("economics", "markets and policy", "Economics studies markets, incentives, trade, inflation, and public policy."),
    ("geography", "climate and regions", "Geography explores regions, landscapes, climate, population, and maps."),
    ("history", "civilizations and events", "History studies civilizations, archives, conflicts, and historical change."),
    ("literature", "novels and poetry", "Literature analyzes novels, poetry, authors, language, and literary criticism."),
    ("mathematics", "proofs and models", "Mathematics uses numbers, proofs, geometry, statistics, and abstract structures."),
    ("physics", "motion and energy", "Physics investigates motion, forces, energy, matter, and fundamental particles."),
]

STORIES = [
    "A researcher presents a clear explanation using practical examples and careful evidence.",
    "Students compare historical records and modern measurements to verify the conclusion.",
    "The experiment records repeated observations before selecting a reliable method.",
    "A project team publishes a report describing benefits, risks, and remaining limitations.",
    "Experts discuss how new tools can improve study efficiency while preserving accuracy.",
]


def make_text(i: int, topic: str, subject: str, summary: str) -> str:
    story = STORIES[i % len(STORIES)]
    extra = (
        "A useful {subject} study explains why {topic} matters, "
        "what evidence supports the result, and how analysts can apply the findings."
    ).format(subject=subject, topic=topic)
    return f"{subject.title()} Document {i}\n\n{summary} {extra} {story}\n"


def create_txt():
    for i in range(1, 11):
        topic, subject, summary = TOPICS[(i - 1) % len(TOPICS)]
        (DATA / f"doc_{i:02d}_{topic.replace(' ', '_')}.txt").write_text(
            make_text(i, topic, subject, summary), encoding="utf-8"
        )


def create_csv():
    for i in range(11, 21):
        topic, subject, summary = TOPICS[(i - 1) % len(TOPICS)]
        path = DATA / f"doc_{i:02d}_{topic.replace(' ', '_')}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["document_id", "topic", "subject", "summary", "note"])
            writer.writerow([i, topic, subject, summary, STORIES[i % len(STORIES)]])


def create_docx():
    for i in range(21, 31):
        topic, subject, summary = TOPICS[(i - 1) % len(TOPICS)]
        doc = Document()
        doc.add_heading(f"{subject.title()} Document {i}", 0)
        doc.add_paragraph(make_text(i, topic, subject, summary))
        doc.save(DATA / f"doc_{i:02d}_{topic.replace(' ', '_')}.docx")


def create_pdf():
    for i in range(31, 41):
        topic, subject, summary = TOPICS[(i - 1) % len(TOPICS)]
        path = DATA / f"doc_{i:02d}_{topic.replace(' ', '_')}.pdf"
        c = canvas.Canvas(str(path), pagesize=letter)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(72, 750, f"{subject.title()} Document {i}")
        c.setFont("Helvetica", 11)
        y = 720
        text = make_text(i, topic, subject, summary)
        for line in text.splitlines():
            c.drawString(72, y, line[:110])
            y -= 18
        c.save()


def create_xlsx():
    for i in range(41, 51):
        topic, subject, summary = TOPICS[(i - 1) % len(TOPICS)]
        wb = Workbook()
        ws = wb.active
        ws.title = "Document"
        ws.append(["document_id", "topic", "subject", "summary", "note"])
        ws.append([i, topic, subject, summary, STORIES[i % len(STORIES)]])
        wb.save(DATA / f"doc_{i:02d}_{topic.replace(' ', '_')}.xlsx")


if __name__ == "__main__":
    create_txt()
    create_csv()
    create_docx()
    create_pdf()
    create_xlsx()
    print(f"Created {len(list(DATA.iterdir()))} documents in {DATA}")
