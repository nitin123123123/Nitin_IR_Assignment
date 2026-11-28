import json
from pathlib import Path

import app as ir


ROOT = Path(__file__).resolve().parent
documents = ir.load_collection(None)
processed, inverted, positional, biwords = ir.build_indexes(
    documents, "None", True, True, True
)

queries = [
    ("astronomy galaxies", "astronomy"),
    ("biology organisms", "biology"),
    ("chemical reactions", "chemistry"),
    ("computer algorithms", "computer_science"),
    ("economic markets", "economics"),
    ("geography landscapes", "geography"),
]
stemmed = ir.build_indexes(documents, "Stemming", True, True, True)[0]
lemmatized = ir.build_indexes(documents, "Lemmatization", True, True, True)[0]
quality = []
for query, category in queries:
    relevant = sorted(name for name in documents if f"_{category}." in name)
    for method, index in (("Stemming", stemmed), ("Lemmatization", lemmatized)):
        terms = ir.preprocess(query, True, True, True, method)
        precision, recall, f1 = ir.retrieval_quality_at_k(terms, relevant, index)
        quality.append({
            "query": query,
            "method": method,
            "relevant_count": len(relevant),
            "precision_at_5": precision,
            "recall_at_5": recall,
            "f1_at_5": f1,
        })

phrase_positional, phrase_biwords = ir.build_phrase_indexes(
    documents, True, True, "None"
)
phrase_query = ["chemical", "reactions"]
phrase_biword_results = ir.phrase_biword(phrase_query, phrase_biwords, phrase_positional)
phrase_positional_results = ir.phrase_positional(phrase_query, phrase_positional)
false_positive_collection = {"separated-pairs.txt": "alpha beta x beta gamma"}
fp_positional, fp_biwords = ir.build_phrase_indexes(
    false_positive_collection, True, False, "None"
)

bst = ir.BST()
btree = ir.SimpleBTree(t=3)
for term in sorted(inverted):
    bst.insert(term)
    btree.insert(term)
terms = [term for term in ["algorithms", "chemistry", "galaxies", "history", "physics"]
         if term in inverted]
tree_rows = ir.benchmark_dictionary_search(
    (bst, btree), terms, inverted, repeats=10000
)
tree_results = [{
    "term": row[0],
    "found": row[1],
    "bst_average_us": row[2],
    "bst_node_visits": row[3],
    "btree_found": row[4],
    "btree_average_us": row[5],
    "btree_node_visits": row[6],
    "posting_count": row[7],
    "posting_lookup_us": row[8],
} for row in tree_rows]

corrected, suggestions, ranked = ir.tolerant_search(
    "astronmy galaxies", set(inverted), documents, processed
)
mean_f1 = {
    method: sum(row["f1_at_5"] for row in quality if row["method"] == method)
    / sum(1 for row in quality if row["method"] == method)
    for method in ("Stemming", "Lemmatization")
}
experiments = {
    "document_count": len(documents),
    "vocabulary_size": len(inverted),
    "quality_at_5": quality,
    "mean_f1_at_5": mean_f1,
    "phrase_query": {
        "query": " ".join(phrase_query),
        "biword_results": phrase_biword_results,
        "positional_results": phrase_positional_results,
    },
    "false_positive_demo": {
        "document_text": false_positive_collection["separated-pairs.txt"],
        "query": "alpha beta gamma",
        "biword_results": ir.phrase_biword(
            ["alpha", "beta", "gamma"], fp_biwords, fp_positional
        ),
        "positional_results": ir.phrase_positional(
            ["alpha", "beta", "gamma"], fp_positional
        ),
    },
    "tree_results": tree_results,
    "tolerant_query": {
        "input": "astronmy galaxies",
        "corrected": corrected,
        "suggestions": suggestions,
        "result_count": len(ranked),
        "top_results": ranked[:5],
    },
}
(ROOT / "experiment_results.json").write_text(
    json.dumps(experiments, indent=2), encoding="utf-8"
)
print(json.dumps(experiments, indent=2))
