"""So sánh trigram với embedding học từ dữ liệu, không gửi câu hỏi ra ngoài.

Tùy chọn, cần sentence-transformers và model MiniLM đã tải về máy.
Chạy từ exercises/ với python ex05_semantic_cache_trap/compare_embeddings.py.
"""

import csv

from sentence_transformers import SentenceTransformer

from trap import entity_guard, load_pairs, score_pairs, sweep

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
THRESHOLDS = (0.80, 0.85, 0.90, 0.95)


def compare(pairs):
    encoder = SentenceTransformer(MODEL, device="cpu", local_files_only=True)
    texts = [pair[field] for pair in pairs for field in ("cached", "incoming")]
    vectors = dict(zip(texts, encoder.encode(texts)))
    scores = {
        "trigram": score_pairs(pairs),
        "MiniLM": score_pairs(pairs, embed_fn=vectors.__getitem__),
    }
    for model, scored in scores.items():
        for guard in (None, entity_guard):
            for result in sweep(scored, THRESHOLDS, guard):
                yield {"model": model, "entity_guard": guard is not None, **result}


if __name__ == "__main__":
    results = list(compare(load_pairs()))
    with open("embedding_comparison.csv", "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
