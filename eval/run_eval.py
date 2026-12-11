"""Chạy bộ câu hỏi đánh giá qua Agent API, đo độ chính xác chọn tool, từ khóa và độ trễ.

  python eval/run_eval.py --out eval/results_qwen25_3b.csv

So sánh: chạy lại với LLM_MODEL khác (qwen3:4b, Bedrock...) rồi so các file CSV.
Đánh giá sâu hơn cho RAG (faithfulness, context precision) dùng RAGAS.
"""
import argparse
import csv
import json
import statistics
from pathlib import Path

import httpx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--questions", default=str(Path(__file__).parent / "questions.jsonl"))
    ap.add_argument("--out", default=str(Path(__file__).parent / "results.csv"))
    args = ap.parse_args()

    qs = [json.loads(l) for l in Path(args.questions).read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = []
    for q in qs:
        r = httpx.post(f"{args.api}/chat", json={"message": q["question"]}, timeout=300).json()
        tool_ok = set(q["expected_tools"]) <= set(r["tools_used"])
        kw_ok = all(k.lower() in r["answer"].lower() for k in q["expect_keywords"])
        rows.append({**q, "tools_used": "|".join(r["tools_used"]), "tool_ok": tool_ok, "keyword_ok": kw_ok,
                     "latency_s": r["latency_s"], "model": r["model"], "answer": r["answer"]})
        print(f"{q['id']} tool={'✓' if tool_ok else '✗'} kw={'✓' if kw_ok else '✗'} {r['latency_s']}s")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for row in rows:
            w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v for k, v in row.items()})

    n = len(rows)
    print(f"\nTool accuracy: {sum(r['tool_ok'] for r in rows) / n:.0%}")
    print(f"Keyword match: {sum(r['keyword_ok'] for r in rows) / n:.0%}")
    print(f"Latency median: {statistics.median(r['latency_s'] for r in rows):.1f}s")


if __name__ == "__main__":
    main()
