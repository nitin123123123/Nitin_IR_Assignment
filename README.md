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
python -m pip install -r requirements.txt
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

## Generate experimental results and report

```powershell
python compute_experiments.py
python generate_report.py
```

`compute_experiments.py` writes reproducible quality, phrase-index, tolerant-retrieval, and
dictionary measurements to `experiment_results.json`. The report uses that output rather than
hard-coded timing values.

## Create the narrated feature demo

In one terminal, start the app:

```powershell
streamlit run app.py
```

In another terminal, generate the narrated MP4 and standalone WAV transcript:

```powershell
python create_demo.py --url http://127.0.0.1:8501
```

The script uses local Windows text-to-speech and captures the running local Streamlit interface.
Outputs are saved in `demo/`. The recording is a local walkthrough, not proof of BITS Lab
execution.

## Virtual Lab evidence

The assignment awards a separate mark for running the project on the BITS Lab portal. Local
screenshots are not proof of Virtual Lab execution. Open this project in the portal, install
dependencies if needed, run `streamlit run app.py`, and capture portal screenshots of the
running app and its experimental tabs. Run `python compute_experiments.py` followed by
`python generate_report.py` there if you need to regenerate the tables/report. Add those
authentic images to the report before submission. Local demonstration screenshots are also
saved in `screenshots/`.
