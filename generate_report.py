import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches


ROOT = Path(__file__).resolve().parent
experiments = json.loads((ROOT / "experiment_results.json").read_text(encoding="utf-8"))
doc = Document()

title = doc.add_heading("Information Retrieval Assignment 1", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_heading("AIMLCZG537 / DSECLZG537 (S1-26)", 1)
doc.add_paragraph("Student Name: Nitin Bhimashankar Kale")
doc.add_paragraph("BITS ID: 2025ac05520")
doc.add_paragraph("Submission Date: 13 December 2026")

doc.add_heading("1. Objective and Dataset", 1)
doc.add_paragraph(
    f"This project implements an interactive end-to-end Information Retrieval system using "
    f"Streamlit. The bundled collection contains {experiments['document_count']} files across "
    "TXT, CSV, DOCX, PDF, and XLSX formats. The interface also accepts a user-uploaded "
    "collection in these formats."
)
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Format", "Count", "Purpose"]):
    table.rows[0].cells[i].text = text
for row in [
    ("TXT", "10", "Plain text documents"),
    ("CSV", "10", "Tabular records"),
    ("DOCX", "10", "Word documents"),
    ("PDF", "10", "Portable documents"),
    ("XLSX", "10", "Excel workbooks"),
]:
    cells = table.add_row().cells
    for i, text in enumerate(row):
        cells[i].text = text

doc.add_heading("2. Streamlit End-to-End Workflow", 1)
doc.add_paragraph(
    "The application supports multi-file upload, document viewing, search query entry, "
    "preprocessing settings, index creation, and display of intermediate and final results. "
    "The workflow is available through the Streamlit interface."
)

doc.add_heading("3. Text Preprocessing", 1)
doc.add_paragraph(
    "Tokens are extracted after optional lowercasing and hyphen splitting; optional stop-word "
    "removal, stemming, or lemmatization is applied consistently to the search index and query. "
    "The app displays token previews and the inverted index. In the bundled corpus, the current "
    f"configuration produces {experiments['vocabulary_size']} distinct indexed terms."
)

doc.add_heading("4. Stemming versus Lemmatization", 1)
doc.add_paragraph(
    "Retrieval quality is measured over six topic queries. Each topic's five documents are "
    "treated as relevance judgments using the topic in the filename. Jaccard ranking is "
    "evaluated with Precision@5, Recall@5, and F1@5."
)
table = doc.add_table(rows=1, cols=6)
table.style = "Table Grid"
for i, text in enumerate(["Query", "Method", "Relevant", "Precision@5", "Recall@5", "F1@5"]):
    table.rows[0].cells[i].text = text
for result in experiments["quality_at_5"]:
    cells = table.add_row().cells
    values = [
        result["query"], result["method"], str(result["relevant_count"]),
        f'{result["precision_at_5"]:.2f}', f'{result["recall_at_5"]:.2f}',
        f'{result["f1_at_5"]:.2f}',
    ]
    for i, value in enumerate(values):
        cells[i].text = value
stem_f1 = experiments["mean_f1_at_5"]["Stemming"]
lemma_f1 = experiments["mean_f1_at_5"]["Lemmatization"]
if stem_f1 > lemma_f1:
    normalization_inference = "Stemming has the higher measured mean F1@5."
elif lemma_f1 > stem_f1:
    normalization_inference = "Lemmatization has the higher measured mean F1@5."
else:
    normalization_inference = (
        "The measured mean F1@5 is tied; lemmatization is preferred because it generally "
        "preserves more readable word forms."
    )
doc.add_paragraph(
    f"Measured macro mean F1@5: stemming={stem_f1:.3f}; lemmatization={lemma_f1:.3f}. "
    f"{normalization_inference} Topic labels are a proxy relevance judgment; the synthetic "
    "nature of the collection limits generalization."
)

doc.add_heading("5. Phrase Query Processing", 1)
doc.add_paragraph(
    "The biword index stores adjacent term pairs. The positional index records each term's "
    "positions and confirms exact offsets for the complete phrase. Stop words are retained "
    "for phrase processing to preserve phrase adjacency."
)
phrase = experiments["phrase_query"]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Query", "Biword matches", "Positional matches"]):
    table.rows[0].cells[i].text = text
cells = table.add_row().cells
cells[0].text = phrase["query"]
cells[1].text = str(len(phrase["biword_results"]))
cells[2].text = str(len(phrase["positional_results"]))
false_positive = experiments["false_positive_demo"]
doc.add_paragraph(
    f"False-positive demonstration: text '{false_positive['document_text']}' contains "
    "the pairs alpha-beta and beta-gamma but not the complete adjacent phrase alpha-beta-gamma. "
    f"The biword intersection returns {len(false_positive['biword_results'])} candidate; "
    f"the positional index returns {len(false_positive['positional_results'])} exact match. "
    "This shows why positional verification is more accurate for longer phrases."
)

doc.add_heading("6. BST and B-Tree Comparison", 1)
doc.add_paragraph(
    "Both dictionaries contain the collection vocabulary. Query times are the average of "
    "10,000 repeated lookups per term; times are in microseconds and depend on machine load. "
    "Node visits provide a deterministic structural comparison."
)
table = doc.add_table(rows=1, cols=8)
table.style = "Table Grid"
headers = [
    "Term", "BST found", "BST us", "BST visits", "B-Tree found",
    "B-Tree us", "B-Tree visits", "Postings",
]
for i, text in enumerate(headers):
    table.rows[0].cells[i].text = text
for result in experiments["tree_results"]:
    cells = table.add_row().cells
    values = [
        result["term"], str(result["found"]), str(result["bst_average_us"]),
        str(result["bst_node_visits"]), str(result["btree_found"]),
        str(result["btree_average_us"]), str(result["btree_node_visits"]),
        str(result["posting_count"]),
    ]
    for i, value in enumerate(values):
        cells[i].text = value
bst_mean = sum(r["bst_average_us"] for r in experiments["tree_results"]) / len(experiments["tree_results"])
btree_mean = sum(r["btree_average_us"] for r in experiments["tree_results"]) / len(experiments["tree_results"])
bst_visits = sum(r["bst_node_visits"] for r in experiments["tree_results"]) / len(experiments["tree_results"])
btree_visits = sum(r["btree_node_visits"] for r in experiments["tree_results"]) / len(experiments["tree_results"])
doc.add_paragraph(
    f"Mean measured lookup: BST={bst_mean:.3f} us ({bst_visits:.1f} node visits); "
    f"B-Tree={btree_mean:.3f} us ({btree_visits:.1f} node visits). The BST is built from "
    "sorted terms and can become skewed; the B-Tree keeps a multiway balanced structure. "
    "Timing differences at this small scale can be dominated by interpreter and system noise, "
    "so node visits and repeated timings are both reported."
)

doc.add_heading("7. Tolerant Retrieval", 1)
tolerant = experiments["tolerant_query"]
doc.add_paragraph(
    f"Edit-distance test: input '{tolerant['input']}' was corrected to "
    f"'{ ' '.join(tolerant['corrected']) }'. The system proposes nearest vocabulary terms "
    "within edit distance two and ranks documents for the corrected query. Wildcard '*' and "
    "'?' patterns are also supported over the vocabulary."
)

doc.add_heading("8. Inference, Limitations, and Improvements", 1)
doc.add_paragraph(
    "Lowercasing and stop-word removal reduce vocabulary noise; hyphen splitting supports "
    "consistent term matching. The measured F1@5 results decide the normalization choice for "
    "this collection. Positional phrase search rejects non-contiguous phrase candidates. "
    "A B-Tree provides balanced multiway dictionary lookup, whereas an unbalanced BST is "
    "sensitive to insertion order. Edit-distance correction demonstrates tolerance to "
    "small typographical errors."
)
doc.add_paragraph(
    "Limitations include rule-based normalization, Jaccard instead of BM25 ranking, a "
    "synthetic corpus, proxy topic labels, and in-memory indexes. Improvements include "
    "linguistic libraries, relevance judgments from human assessors, BM25, precision/recall/MAP "
    "evaluation on real collections, K-gram/phonetic retrieval, and persistent indexes."
)

doc.add_heading("9. Application and Virtual Lab Evidence", 1)
doc.add_paragraph(
    "The following screenshots document the local Streamlit app. The assignment separately "
    "requires execution through the BITS Lab portal. Replace/add authentic portal screenshots "
    "after running the app there; local evidence does not establish Virtual Lab usage."
)
doc.add_paragraph(
    "A narrated local feature walkthrough is provided as "
    "demo/IR_Assignment1_Narrated_Demo.mp4, with a standalone audio track at "
    "demo/IR_Assignment1_Narration.wav and narration transcript at demo/Transcript.txt."
)
screenshots = [
    ("Local screenshot 1 - Workflow", "01_workflow.png"),
    ("Local screenshot 2 - Preprocessing", "02_preprocessing.png"),
    ("Local screenshot 3 - Phrase queries", "03_phrase_queries.png"),
    ("Local screenshot 4 - Dictionary structures", "04_dictionary_structures.png"),
    ("Local screenshot 5 - Tolerant retrieval", "05_tolerant_retrieval.png"),
]
for label, filename in screenshots:
    image = ROOT / "screenshots" / filename
    if image.exists():
        doc.add_heading(label, 2)
        doc.add_picture(str(image), width=Inches(6.2))
doc.add_heading("BITS Lab portal evidence - add before submission", 2)
doc.add_paragraph(
    "[Insert screenshot(s) captured inside the BITS Lab portal showing the running application "
    "and required execution/demo evidence.]"
)

doc.save(ROOT / "Report.docx")
print("Created Report.docx from experiment_results.json")
