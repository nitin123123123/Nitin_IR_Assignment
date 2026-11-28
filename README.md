# Information Retrieval Assignment 1

Streamlit application for an end-to-end information retrieval workflow.

## Dataset

The `dataset` folder contains 50 documents: 10 TXT, 10 CSV, 10 DOCX, 10 PDF, and 10 XLSX.

Regenerate it with:

```powershell
python generate_dataset.py
```

## Install dependencies

```powershell
python -m pip install streamlit pandas openpyxl python-docx pypdf reportlab
```

## Run the application

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, normally `http://localhost:8501`.

## Features

- Multiple-format document upload and viewing
- Lowercasing, stop-word removal, hyphen handling, and tokenization
- Inverted index creation
- Stemming and lemmatization comparison
- Biword and positional phrase queries
- BST and B-Tree search comparison
- Edit-distance correction and wildcard matching
- Experimental tables and task-wise inference

## Virtual Lab evidence

1. Start the app.
2. Capture the workflow tab with the bundled 50-document dataset.
3. Capture preprocessing, phrase, tree, and tolerant-retrieval tabs.
4. Save screenshots in a `screenshots` folder.
5. Optionally record a 1-2 minute application walkthrough.
6. Five browser screenshots are provided in `screenshots/` and embedded in `Report.docx`.
