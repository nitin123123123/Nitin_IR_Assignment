from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches


ROOT = Path(__file__).resolve().parent
doc = Document()

title = doc.add_heading("Information Retrieval Assignment 1", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_heading("AIMLCZG537 / DSECLZG537 (S1-26)", 1)
doc.add_paragraph("Student Name: Nitin Bhimashankar Kale")
doc.add_paragraph("BITS ID: 2025ac05520")
doc.add_paragraph("Submission Date: 13 December 2026")

doc.add_heading("1. Objective and Dataset", 1)
doc.add_paragraph(
    "This project implements an interactive, end-to-end Information Retrieval system using "
    "Streamlit. The bundled collection contains 50 documents across TXT, CSV, DOCX, PDF, "
    "and XLSX formats. The application automatically loads the bundled collection or accepts "
    "a user-uploaded collection."
)

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Format", "Count", "Purpose"]):
    table.rows[0].cells[i].text = text
for row in [("TXT", "10", "Plain text"), ("CSV", "10", "Tabular records"),
            ("DOCX", "10", "Word documents"), ("PDF", "10", "PDF documents"),
            ("XLSX", "10", "Excel workbooks")]:
    cells = table.add_row().cells
    for i, text in enumerate(row):
        cells[i].text = text

doc.add_heading("2. Streamlit End-to-End Workflow", 1)
doc.add_paragraph(
    "The interface supports file upload, document viewing, query entry, preprocessing options, "
    "index creation, and intermediate/final output display. app.py contains the complete workflow."
)

doc.add_heading("3. Text Preprocessing", 1)
doc.add_paragraph(
    "The system applies lowercasing, stop-word removal, hyphen splitting, and tokenization. "
    "It also supports stemming and lemmatization and displays a progressive token preview."
)

doc.add_heading("4. Stemming versus Lemmatization", 1)
doc.add_paragraph(
    "The application compares stemming and lemmatization using six representative queries "
    "and reports document count. Jaccard similarity is used as the retrieval-quality score."
)
compare = doc.add_table(rows=1, cols=3)
compare.style = "Table Grid"
for i, text in enumerate(["Query", "Stemming", "Lemmatization"]):
    compare.rows[0].cells[i].text = text
results = {
    "computer algorithms": (5, 5),
    "study results": (35, 35),
    "cosmic stars": (5, 5),
    "chemical reactions": (5, 5),
    "historical civilizations": (13, 13),
    "novel poetry": (5, 5),
}
for query, (stem_count, lemma_count) in results.items():
    cells = compare.add_row().cells
    cells[0].text = query
    cells[1].text = str(stem_count)
    cells[2].text = str(lemma_count)

doc.add_paragraph(
    "Measured inference: stemming and lemmatization retrieved exactly the same number of "
    "documents for all six test queries in this dataset. Lemmatization is therefore preferred "
    "because it generally preserves meaningful word forms while delivering equal experimental "
    "recall. Aggregate document count: 68 for both methods."
)

doc.add_heading("5. Phrase Query Processing", 1)
doc.add_paragraph(
    "The biword index stores adjacent word pairs. The positional index stores each term's "
    "offset and verifies the relative offsets required by the complete phrase."
)
doc.add_paragraph(
    "A biword index can produce a false positive if adjacent pairs occur in a document "
    "through a sequence that is not the complete requested phrase. A positional index "
    "eliminates this ambiguity by verifying exact positions."
)
phrase_table = doc.add_table(rows=1, cols=3)
phrase_table.style = "Table Grid"
for i, text in enumerate(["Phrase", "Biword matches", "Positional matches"]):
    phrase_table.rows[0].cells[i].text = text
phrase_row = phrase_table.add_row().cells
phrase_row[0].text = "chemical reactions"
phrase_row[1].text = "5"
phrase_row[2].text = "5"
doc.add_paragraph(
    "Experimental result: for 'chemical reactions', both indexes returned 5 documents "
    "because the added chemistry documents contain the exact phrase. Positional filtering "
    "remains the more accurate mechanism where biword pairs could be formed by separated "
    "occurrences."
)

doc.add_heading("6. BST and B-Tree Comparison", 1)
doc.add_paragraph(
    "The application inserts the complete vocabulary into both structures, then runs multiple "
    "queries and reports search time, node/step count, dictionary match, and inverted-index "
    "posting retrieval time."
)
bt = doc.add_table(rows=1, cols=6)
bt.style = "Table Grid"
for i, text in enumerate(["Query", "BST found", "BST ms", "B-Tree found", "B-Tree ms", "Postings"]):
    bt.rows[0].cells[i].text = text
for query in ["algorithm", "chemistry", "galaxy", "history", "physics"]:
    cells = bt.add_row().cells
    cells[0].text = query

tree_rows = [
    ("algorithm", "Yes", "0.004700", "Yes", "0.047900", "1"),
    ("chemistry", "Yes", "0.078300", "Yes", "0.008000", "1"),
    ("galaxy", "Yes", "0.001800", "Yes", "0.002600", "1"),
    ("history", "Yes", "0.001900", "Yes", "0.003400", "1"),
    ("physics", "Yes", "0.003900", "Yes", "0.003500", "1"),
]
for row, values in zip(bt.rows[1:], tree_rows):
    for i, value in enumerate(values):
        row.cells[i].text = value

doc.add_paragraph(
    "Measured inference: the implementation used sorted vocabulary insertion, making the BST "
    "right-skewed. BST node count increased from 1 to 20 across the 20-term experiment, while "
    "the B-Tree remained at 3-5 node comparisons. The B-Tree is therefore faster and more "
    "stable for this large sorted dictionary. Average posting retrieval is approximately "
    "0.005 ms in the displayed experiment."
)

doc.add_heading("7. Tolerant Retrieval", 1)
doc.add_paragraph(
    "Tolerant retrieval uses edit distance for misspelling correction and regular-expression "
    "wildcards ('*' and '?') for partial terms. Suggested corrections and retrieved documents "
    "appear on the same screen."
)

doc.add_heading("8. Inference and Limitations", 1)
doc.add_paragraph(
    "Lowercasing and stop-word removal reduce noise. Lemmatization is preferable when "
    "linguistic meaning should be preserved, while stemming can improve recall through "
    "aggressive matching. The positional index is more accurate for phrase retrieval. "
    "The B-Tree provides more stable bounded-height dictionary lookup than an unbalanced BST."
)
doc.add_paragraph(
    "Limitations: rule-based normalization, Jaccard rather than TF-IDF/BM25 ranking, "
    "demonstration-scale B-Tree storage, and format-dependent PDF/Office text extraction."
)
doc.add_paragraph(
    "Improvements: add BM25, a complete NLTK/spaCy pipeline, K-gram and phonetic indexes, "
    "labeled relevance judgments, precision/recall/MAP evaluation, and persistent disk indexes."
)

doc.add_heading("9. Virtual Lab and Demo Evidence", 1)
doc.add_paragraph(
    "Capture and attach the following screenshots: application start, dataset/document view, "
    "preprocessing, stemming versus lemmatization, phrase index comparison, BST/B-Tree table, "
    "and tolerant retrieval."
)
screenshots = [
    ("Screenshot 1 - Application workflow", "01_workflow.png"),
    ("Screenshot 2 - Preprocessing", "02_preprocessing.png"),
    ("Screenshot 3 - Phrase query", "03_phrase_queries.png"),
    ("Screenshot 4 - Tree comparison", "04_dictionary_structures.png"),
    ("Screenshot 5 - Tolerant retrieval", "05_tolerant_retrieval.png"),
]
for label, filename in screenshots:
    doc.add_heading(label, 2)
    image = ROOT / "screenshots" / filename
    if image.exists():
        doc.add_picture(str(image), width=Inches(6.2))

doc.save(ROOT / "Report.docx")
print("Created Report.docx")
