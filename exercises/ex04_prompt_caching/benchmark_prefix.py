"""Đo prefix cache cục bộ bằng llama.cpp (tùy chọn, llama-cpp-python 0.3.19).

Chạy từ exercises/ với SmolLM2-135M-Instruct-Q4_K_M.gguf:
    python ex04_prompt_caching/benchmark_prefix.py duong_dan_model.gguf
"""

import csv
import sys
from statistics import median
from time import perf_counter

from llama_cpp import Llama

from caching import SAMPLE_ORDERS, build_prompt


FIXED_LENGTHS = {"system": 384, "policy": 512, "tools": 128}
PREFIX_SIZE = sum(FIXED_LENGTHS.values())


class MeasuredLlama(Llama):
    """Đếm số token llama.cpp thực sự phải xử lý sau khi tra KV cache."""

    evaluated = 0

    def eval(self, tokens):
        self.evaluated += len(tokens)
        super().eval(tokens)


def prompt_tokens(llm, order_id, stable_first):
    # Giữ tỷ lệ 3:4:1 của ba đoạn cố định, rút xuống 1.024 token để đo trên CPU.
    segments, _ = build_prompt(order_id, stable_first)
    tokens = []
    for name, text, _ in segments:
        part = llm.tokenize((text + "\n").encode(), add_bos=False)
        if name in FIXED_LENGTHS:
            size = FIXED_LENGTHS[name]
            part = (part * (size // len(part) + 1))[:size]
        tokens.extend(part)
    return tokens


def benchmark(llm):
    next(llm.generate(llm.tokenize(b"Warmup"), temp=0))
    for run in range(1, 4):
        layouts = (True, False) if run % 2 else (False, True)
        for stable_first in layouts:
            llm.reset()
            for order_id in SAMPLE_ORDERS:
                tokens = prompt_tokens(llm, order_id, stable_first)
                llm.evaluated = 0
                start = perf_counter()
                next(llm.generate(tokens, temp=0))
                elapsed_ms = (perf_counter() - start) * 1000
                reused = len(tokens) - llm.evaluated
                yield {
                    "run": run,
                    "layout": "stable_first" if stable_first else "order_first",
                    "order_id": order_id,
                    "prompt_tokens": len(tokens),
                    "reused_tokens": reused,
                    "hit": int(reused >= PREFIX_SIZE),
                    "ttft_ms": round(elapsed_ms, 2),
                }


if __name__ == "__main__":
    model = MeasuredLlama(model_path=sys.argv[1], n_ctx=2048, n_threads=6,
                          n_threads_batch=6, n_gpu_layers=0, verbose=False)
    rows = list(benchmark(model))
    with open("prefix_benchmark.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for layout in ("stable_first", "order_first"):
        sample = [row for row in rows if row["layout"] == layout]
        hits = sum(row["hit"] for row in sample)
        ttft = median(row["ttft_ms"] for row in sample)
        print(f"{layout}: {hits}/{len(sample)} hit, TTFT trung vị {ttft:.2f} ms")
