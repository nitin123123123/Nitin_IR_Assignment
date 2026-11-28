import time
import app as ir


documents = ir.load_collection(None)
processed, inverted, positional, biword = ir.build_indexes(
    documents, "None", True, True, True
)

queries = [
    "computer algorithms",
    "study results",
    "cosmic stars",
    "chemical reactions",
    "historical civilizations",
    "novel poetry",
]
stem_processed = ir.build_indexes(documents, "Stemming", True, True, True)[0]
lemma_processed = ir.build_indexes(documents, "Lemmatization", True, True, True)[0]

print("DATA_DOCUMENTS", len(documents))
print("VOCABULARY", len(inverted))
print("PHRASE_BIWORD", len(ir.phrase_biword(["chemical", "reactions"], biword)))
print("PHRASE_POSITIONAL", len(ir.phrase_positional(["chemical", "reactions"], positional)))
print("STEM_LEMMA")
for query in queries:
    stem_q = [ir.stem(w) for w in ir.preprocess(query, True, True, True, "None")]
    lemma_q = [ir.lemmatize(w) for w in ir.preprocess(query, True, True, True, "None")]
    stem_count = len(ir.rank_documents(stem_q, stem_processed))
    lemma_count = len(ir.rank_documents(lemma_q, lemma_processed))
    print(query, stem_count, lemma_count)

vocabulary = sorted(inverted)
test_terms = vocabulary[:20]
bst = ir.BST()
btree = ir.SimpleBTree(t=3)
for term in vocabulary:
    bst.insert(term)
    btree.insert(term)

print("TREE")
for term in test_terms:
    start = time.perf_counter()
    bst_found, bst_steps = bst.search(term)
    bst_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    btree_found, btree_steps = btree.search(term)
    btree_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    postings = len(inverted.get(term, set()))
    retrieval_ms = (time.perf_counter() - start) * 1000
    print(term, bst_found, bst_steps, f"{bst_ms:.6f}", btree_found, btree_steps,
          f"{btree_ms:.6f}", postings, f"{retrieval_ms:.6f}")
