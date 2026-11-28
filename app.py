from pathlib import Path
from io import BytesIO
import re
import time

import streamlit as st
import pandas as pd

from docx import Document as WordDocument
from pypdf import PdfReader
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "dataset"

STOPWORDS = set("""
a an and are as at be because been but by for from had has have he her hers him his
i in is it its of on or our ours she so that the their theirs them then there these
they this those to too was we were what when where which while who why with you your
""".split())


def tokenize(text):
    text = re.sub(r"\b([A-Za-z]+)-([A-Za-z]+)\b", r"\1 \2", text)
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", text.lower())


def preprocess(text, lower=True, remove_stopwords=True, handle_hyphen=True, mode="None"):
    if lower:
        text = text.lower()
    if handle_hyphen:
        text = re.sub(r"\b([A-Za-z]+)-([A-Za-z]+)\b", r"\1 \2", text)
    words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", text)
    words = [w for w in words if not remove_stopwords or w.casefold() not in STOPWORDS]
    if mode == "Stemming":
        return [stem(w.casefold()) for w in words]
    if mode == "Lemmatization":
        return [lemmatize(w.casefold()) for w in words]
    return words


def stem(word):
    irregular = {"studies": "study", "cities": "city", "matrices": "matrix",
                 "children": "child", "people": "person", "better": "good"}
    if word in irregular:
        return irregular[word]
    if len(word) > 5 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 5 and word.endswith("ied"):
        return word[:-3] + "y"
    if len(word) > 5 and word.endswith("ing"):
        base = word[:-3]
        if len(base) > 2 and base[-1] == base[-2]:
            base = base[:-1]
        return base
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("es"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def lemmatize(word):
    irregular = {"studies": "study", "studied": "study", "better": "good",
                 "children": "child", "people": "person", "mice": "mouse"}
    if word in irregular:
        return irregular[word]
    for suffix, replacement in (("ies", "y"), ("sses", "ss"), ("xes", "x"), ("oes", "o")):
        if len(word) > 5 and word.endswith(suffix):
            return word[:-len(suffix)] + replacement
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us")):
        return word[:-1]
    return word


def read_file(path_or_name, uploaded=None):
    name = uploaded.name if uploaded is not None else Path(path_or_name).name
    ext = Path(name).suffix.lower()
    if uploaded is not None:
        data = uploaded.getvalue()
    else:
        data = Path(path_or_name).read_bytes()

    if ext == ".txt":
        return data.decode("utf-8", errors="replace")
    if ext == ".csv":
        df = pd.read_csv(BytesIO(data))
        return "\n".join(" ".join(map(str, row)) for row in df.astype(str).values)
    if ext == ".xlsx":
        wb = load_workbook(BytesIO(data), read_only=True, data_only=True)
        lines = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                lines.append(" ".join("" if v is None else str(v) for v in row))
        return "\n".join(lines)
    if ext == ".docx":
        doc = WordDocument(BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    if ext == ".pdf":
        reader = PdfReader(BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    return data.decode("utf-8", errors="replace")


def load_collection(uploaded_files):
    documents = {}
    if uploaded_files:
        for f in uploaded_files:
            try:
                documents[f.name] = read_file("", f)
            except Exception as exc:
                st.warning(f"Could not read {f.name}: {exc}")
    elif DATA_DIR.exists():
        for p in sorted(DATA_DIR.iterdir()):
            if p.suffix.lower() in {".txt", ".csv", ".xlsx", ".docx", ".pdf"}:
                try:
                    documents[p.name] = read_file(p)
                except Exception as exc:
                    st.warning(f"Could not read {p.name}: {exc}")
    return documents


def build_indexes(documents, mode, lower, stop, hyphen):
    processed = {}
    inverted = {}
    positional = {}
    biword = {}
    for doc_name, text in documents.items():
        words = preprocess(text, lower, stop, hyphen, mode)
        processed[doc_name] = words
        positions = {}
        for pos, word in enumerate(words):
            inverted.setdefault(word, set()).add(doc_name)
            positions.setdefault(word, []).append(pos)
        positional[doc_name] = positions
        pairs = set(zip(words, words[1:]))
        for pair in pairs:
            biword.setdefault(pair, set()).add(doc_name)
    return processed, inverted, positional, biword


def rank_documents(query_words, processed):
    query_set = set(query_words)
    scores = []
    for name, words in processed.items():
        doc_set = set(words)
        intersection = len(query_set & doc_set)
        union = len(query_set | doc_set)
        score = intersection / union if union else 0
        if score:
            scores.append((name, score))
    return sorted(scores, key=lambda x: (-x[1], x[0]))


def build_phrase_indexes(documents, lower, hyphen, mode):
    positional = {}
    biword = {}
    for doc_name, text in documents.items():
        words = preprocess(text, lower, False, hyphen, mode)
        positions = {}
        for pos, word in enumerate(words):
            positions.setdefault(word, []).append(pos)
        positional[doc_name] = positions
        for pair in set(zip(words, words[1:])):
            biword.setdefault(pair, set()).add(doc_name)
    return positional, biword


def phrase_positional(query, positional):
    words = query
    if not words:
        return []
    candidates = set(positional)
    for word in words:
        candidates = {d for d in candidates if word in positional[d]}
    results = []
    for name in candidates:
        starts = set(positional[name][words[0]])
        for offset in range(1, len(words)):
            next_positions = set(positional[name][words[offset]])
            starts = {p for p in starts if p + offset in next_positions}
        if starts:
            results.append(name)
    return sorted(results)


def phrase_biword(query, biword, positional=None):
    pairs = list(zip(query, query[1:]))
    if not pairs:
        if not query or positional is None:
            return []
        return sorted(doc for doc, positions in positional.items() if query[0] in positions)
    result = set(biword.get(pairs[0], set()))
    for pair in pairs[1:]:
        result &= biword.get(pair, set())
    return sorted(result)


class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
            return
        node = self.root
        while True:
            if key == node.key:
                return
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key)
                    return
                node = node.right

    def search(self, key):
        node = self.root
        steps = 0
        while node:
            steps += 1
            if key == node.key:
                return True, steps
            node = node.left if key < node.key else node.right
        return False, steps


class BTreeNode:
    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys = []
        self.children = []


class SimpleBTree:
    def __init__(self, t=3):
        self.t = t
        self.root = BTreeNode()

    def insert(self, key):
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(False)
            new_root.children.append(root)
            self._split(new_root, 0)
            self.root = new_root
        self._insert_non_full(self.root, key)

    def _insert_non_full(self, node, key):
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key)

    def _split(self, parent, i):
        t = self.t
        full = parent.children[i]
        right = BTreeNode(full.leaf)
        parent.children.insert(i + 1, right)
        parent.keys.insert(i, full.keys[t - 1])
        right.keys = full.keys[t:]
        full.keys = full.keys[:t - 1]
        if not full.leaf:
            right.children = full.children[t:]
            full.children = full.children[:t]

    def search(self, key):
        node = self.root
        steps = 0
        while node:
            steps += 1
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            if i < len(node.keys) and key == node.keys[i]:
                return True, steps
            if node.leaf:
                return False, steps
            node = node.children[i]


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = current
    return prev[-1]


def tolerant_search(query, vocabulary, documents, processed, lower=True, stop=True, hyphen=True, mode="None"):
    suggestions = {}
    corrected = []
    for word in preprocess(query, lower, stop, hyphen, mode):
        if word in vocabulary:
            corrected.append(word)
            continue
        candidates = sorted(((edit_distance(word, term), term) for term in vocabulary), key=lambda x: (x[0], x[1]))
        if candidates and candidates[0][0] <= 2:
            suggestions[word] = candidates[:5]
            corrected.append(candidates[0][1])
        else:
            suggestions[word] = []
    ranked = rank_documents(corrected, processed)
    return corrected, suggestions, ranked


def retrieval_quality_at_k(query, relevant_documents, processed, k=5):
    ranked = rank_documents(query, processed)[:k]
    retrieved = {name for name, _ in ranked}
    relevant = set(relevant_documents)
    hits = len(retrieved & relevant)
    precision = hits / len(retrieved) if retrieved else 0.0
    recall = hits / len(relevant) if relevant else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def benchmark_dictionary_search(tree, terms, inverted, repeats=1000):
    rows = []
    for term in terms:
        bst_found, bst_steps = tree[0].search(term)
        btree_found, btree_steps = tree[1].search(term)
        if bst_found != btree_found:
            raise RuntimeError(f"Dictionary search disagreement for {term!r}")

        for _ in range(100):
            tree[0].search(term)
            tree[1].search(term)
        start = time.perf_counter_ns()
        for _ in range(repeats):
            tree[0].search(term)
        bst_time = (time.perf_counter_ns() - start) / repeats / 1000

        start = time.perf_counter_ns()
        for _ in range(repeats):
            tree[1].search(term)
        btree_time = (time.perf_counter_ns() - start) / repeats / 1000

        start = time.perf_counter_ns()
        for _ in range(repeats):
            len(inverted.get(term, ()))
        retrieval_time = (time.perf_counter_ns() - start) / repeats / 1000
        rows.append([
            term, bst_found, round(bst_time, 3), bst_steps,
            btree_found, round(btree_time, 3), btree_steps,
            len(inverted.get(term, ())), round(retrieval_time, 3),
        ])
    return rows



def main():
    st.set_page_config(page_title="Interactive Information Retrieval System", layout="wide")
    st.title("Interactive Information Retrieval System")
    st.caption("Assignment 1 - Upload, preprocess, index, query, compare, and inspect retrieval behavior.")

    with st.sidebar:
        st.header("Dataset")
        uploaded = st.file_uploader(
            "Upload TXT, CSV, XLSX, DOCX or PDF files",
            type=["txt", "csv", "xlsx", "docx", "pdf"],
            accept_multiple_files=True,
        )
        st.header("Options")
        lower = st.checkbox("Lowercasing", value=True)
        stop = st.checkbox("Stop-word removal", value=True)
        hyphen = st.checkbox("Hyphen handling", value=True)
        mode = st.radio("Normalization", ["None", "Stemming", "Lemmatization"])

    documents = load_collection(uploaded)
    if not documents:
        st.error("No documents available. Upload a collection or run `python generate_dataset.py`.")
        st.stop()

    processed, inverted, positional, biword = build_indexes(documents, mode, lower, stop, hyphen)
    vocabulary = sorted(inverted)
    phrase_positional_index, phrase_biword_index = build_phrase_indexes(
        documents, lower, hyphen, mode
    )

    tabs = st.tabs([
        "1. Workflow", "2. Preprocessing", "3. Phrase Queries",
        "4. Dictionary Structures", "5. Tolerant Retrieval", "6. Inference"
    ])

    with tabs[0]:
        st.subheader("End-to-end document workflow")
        c1, c2, c3 = st.columns(3)
        c1.metric("Documents", len(documents))
        c2.metric("Unique terms", len(vocabulary))
        c3.metric("Inverted index entries", len(inverted))

        query = st.text_input("Search query", value="computer algorithms")
        if query:
            query_words = preprocess(query, lower, stop, hyphen, mode)
            ranked = rank_documents(query_words, processed)
            st.write("**Preprocessed query:**", " ".join(query_words))
            if ranked:
                st.dataframe(pd.DataFrame(ranked, columns=["Document", "Jaccard score"]),
                             use_container_width=True)
            else:
                st.info("No exact document match.")

        with st.expander("View uploaded or bundled documents"):
            names = sorted(documents)
            selected = st.selectbox("Document", names)
            st.text_area("Document content", documents[selected], height=260)

        st.subheader("Inverted Index")
        inv_rows = [(term, len(docs), ", ".join(sorted(docs))) for term, docs in sorted(inverted.items())]
        st.dataframe(pd.DataFrame(inv_rows, columns=["Term", "Document frequency", "Documents"]),
                     use_container_width=True, height=300)

    with tabs[1]:
        st.subheader("Text preprocessing effects")
        sample_name = st.selectbox("Sample document", sorted(documents), key="pre_doc")
        raw = documents[sample_name]
        raw_tokens = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", raw)
        lower_tokens = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", raw.lower())
        stopped = [w for w in lower_tokens if w not in STOPWORDS]
        stemmed = [stem(w) for w in stopped]
        lemma = [lemmatize(w) for w in stopped]

        cols = st.columns(5)
        data = [
            ("Raw", raw_tokens),
            ("Lowercased", lower_tokens),
            ("Stop words removed", stopped),
            ("Hyphen handled", preprocess(raw, True, True, True, "None")),
            ("Normalized", processed[sample_name]),
        ]
        for col, (title, values) in zip(cols, data):
            col.metric(title, len(values))
            with col.expander("Preview"):
                st.write(" ".join(values[:80]))

        st.write("**Stemming vs lemmatization preview:**")
        compare = pd.DataFrame({
            "Original": stopped[:30],
            "Stemmed": stemmed[:30],
            "Lemmatized": lemma[:30],
        })
        st.dataframe(compare, use_container_width=True)

        test_queries = [
            ("astronomy galaxies", "astronomy"),
            ("biology organisms", "biology"),
            ("chemical reactions", "chemistry"),
            ("computer algorithms", "computer_science"),
            ("economic markets", "economics"),
            ("geography landscapes", "geography"),
        ]
        stem_processed = build_indexes(documents, "Stemming", lower, stop, hyphen)[0]
        lemma_processed = build_indexes(documents, "Lemmatization", lower, stop, hyphen)[0]
        quality_rows = []
        for q, category in test_queries:
            stem_q = preprocess(q, lower, stop, hyphen, "Stemming")
            lemma_q = preprocess(q, lower, stop, hyphen, "Lemmatization")
            relevant = {
                name for name in documents
                if f"_{category}." in name
            }
            for label, query_terms, index in (
                ("Stemming", stem_q, stem_processed),
                ("Lemmatization", lemma_q, lemma_processed),
            ):
                precision, recall, f1 = retrieval_quality_at_k(query_terms, relevant, index)
                quality_rows.append([q, label, len(relevant), round(precision, 3),
                                     round(recall, 3), round(f1, 3)])
        quality = pd.DataFrame(quality_rows, columns=[
            "Query", "Method", "Relevant documents", "Precision@5", "Recall@5", "F1@5"
        ])
        st.dataframe(quality, use_container_width=True)
        mean_scores = quality.groupby("Method")[["Precision@5", "Recall@5", "F1@5"]].mean()
        if mean_scores.loc["Stemming", "F1@5"] > mean_scores.loc["Lemmatization", "F1@5"]:
            conclusion = "Stemming achieved higher mean F1@5 for these topic-labeled queries."
        elif mean_scores.loc["Lemmatization", "F1@5"] > mean_scores.loc["Stemming", "F1@5"]:
            conclusion = "Lemmatization achieved higher mean F1@5 for these topic-labeled queries."
        else:
            conclusion = "Both methods achieved equal mean F1@5; prefer lemmatization to preserve readable word forms."
        st.info(conclusion)
        st.caption(
            "Gold relevance labels use the dataset's topic in each filename. Precision, recall, "
            "and F1 are measured over the top five ranked documents."
        )

    with tabs[2]:
        st.subheader("Phrase Query Processing")
        phrase = st.text_input("Phrase query", value="chemical reactions")
        phrase_words = preprocess(phrase, lower, False, hyphen, mode)
        biword_result = phrase_biword(phrase_words, phrase_biword_index, phrase_positional_index)
        positional_result = phrase_positional(phrase_words, phrase_positional_index)

        c1, c2 = st.columns(2)
        c1.metric("Biword index results", len(biword_result))
        c2.metric("Positional index results", len(positional_result))
        c1.write(biword_result if biword_result else "No matches")
        c2.write(positional_result if positional_result else "No matches")

        st.write("**Biword representation (pair -> documents):**")
        biword_preview = {
            f"{left} {right}": sorted(phrase_biword_index[(left, right)])
            for left, right in list(phrase_biword_index)[:30]
        }
        st.json(biword_preview)
        st.write("**Positional representation (first 10 documents):**")
        pos_preview = {
            d: phrase_positional_index[d]
            for d in list(phrase_positional_index)[:10]
        }
        st.json(pos_preview)
        st.caption(
            "Biword indexes record adjacent word pairs but can produce false positives when the pair appears "
            "in one document but the complete phrase is not in sequence. Positional indexes verify exact offsets "
            "and therefore give more accurate phrase matches."
        )
        example_text = "alpha beta x beta gamma"
        example_positional, example_biword = build_phrase_indexes(
            {"separated-pairs.txt": example_text}, True, False, "None"
        )
        example_query = ["alpha", "beta", "gamma"]
        example_biword_results = phrase_biword(example_query, example_biword, example_positional)
        example_positional_results = phrase_positional(example_query, example_positional)
        st.write("**Biword false-positive demonstration**")
        st.code(f"Document: {example_text}\nQuery: {' '.join(example_query)}")
        st.write({
            "Biword candidates": example_biword_results,
            "Positional exact matches": example_positional_results,
        })

    with tabs[3]:
        st.subheader("Binary Search Tree vs B-Tree")
        st.write("Run several dictionary-search queries against all unique terms.")
        default_terms = " ".join([term for term in vocabulary if term.isalpha()][:20])
        term_query = st.text_input("Terms separated by spaces", value=default_terms)
        terms = [w for w in preprocess(term_query, True, True, True, mode) if w]
        if terms:
            bst = BST()
            btree = SimpleBTree(t=3)
            for term in sorted(vocabulary):
                bst.insert(term)
                btree.insert(term)

            rows = benchmark_dictionary_search((bst, btree), terms, inverted)

            results = pd.DataFrame(rows, columns=[
                "Query term", "BST found", "BST query us", "BST node visits",
                "B-Tree found", "B-Tree query us", "B-Tree node visits",
                "Retrieved postings", "Posting lookup us"
            ])
            st.dataframe(results, use_container_width=True)
            st.write("BST mean search:", f"{results['BST query us'].mean():.3f} us")
            st.write("B-Tree mean search:", f"{results['B-Tree query us'].mean():.3f} us")

    with tabs[4]:
        st.subheader("Tolerant Retrieval")
        imperfect = st.text_input("Imperfect query", value="astronmy galaxies")
        corrected, suggestions, ranked = tolerant_search(
            imperfect, set(vocabulary), documents, processed, lower, stop, hyphen, mode
        )
        st.write("**Corrected query:**", " ".join(corrected))
        st.write("**Suggestions:**")
        st.json(suggestions)
        if ranked:
            st.dataframe(pd.DataFrame(ranked, columns=["Document", "Jaccard score"]),
                         use_container_width=True)
        else:
            st.info("No suggestions or matching documents.")

        wildcard = st.text_input("Wildcard query (* or ?)", value="star*")
        pattern = "^" + re.escape(wildcard).replace(r"\*", ".*").replace(r"\?", ".") + "$"
        wildcard_matches = sorted([term for term in vocabulary if re.match(pattern, term, re.I)])
        st.write("K-gram / wildcard matches:", wildcard_matches[:100])

    with tabs[5]:
        st.subheader("Inference and Discussion")
        st.markdown("""
    ### Task-wise inference

    - **Preprocessing:** Lowercasing and stop-word removal reduce noise and make the inverted index compact. Hyphen handling improves phrase and term matching. The selected normalization mode should be based on the recorded stemming/lemmatization comparison.
    - **Stemming vs lemmatization:** The experimental table compares the number of documents retrieved for repeated queries. Lemmatization is preferable when meaning-preserving forms are important; stemming is faster and more aggressive but may merge unrelated terms.
    - **Phrase search:** The positional index is more accurate because it verifies the exact relative offsets of each term. The biword index is smaller in logic but can yield false positives for non-adjacent occurrences.
    - **Dictionary structures:** BST search depends heavily on insertion order and can degrade toward linear search in an unbalanced tree. The B-Tree uses a balanced multi-way structure and provides bounded-height dictionary lookup.
    - **Tolerant retrieval:** Edit-distance correction handles misspellings up to the configured threshold, and wildcard/K-gram-style matching supports partial terms.

    ### Limitations
    - The custom lemmatizer and stemming implementation is rule-based rather than a full linguistic pipeline.
    - Ranking uses Jaccard similarity; it does not include term frequency or inverse document frequency.
    - The B-Tree implementation demonstrates the core structure but is not disk-optimized.
    - PDF, DOCX, Excel, and CSV parsing quality depends on source text and layout.

    ### Improvements
    - Add TF-IDF or BM25 ranking and a complete NLTK/spaCy linguistic pipeline.
    - Add wildcard K-grams, phonetic matching, and query feedback.
    - Evaluate on a labeled relevance set using precision, recall, MAP, and MRR.
    - Persist indexes and use a production search library for larger collections.
    """)


if __name__ == "__main__":
    main()
