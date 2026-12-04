"""Runs one benchmark test on each model and appends one row per answer to benchmark/runs.jsonl."""
import json, os, sys, time
import yaml
from models import load, qwen_models, unload
from setups import BENCH_SETUPS as SETUPS

RUNS = 1
RESULTS = "benchmark/runs.jsonl"  # your runs; our published ones are in benchmark/results/
# Each test runs these setups, each on the first N models (None: all).
TESTS = {
    "models": [("serpapi", None)],  # model vs model
    "engines": [("serpapi-google", 1), ("serpapi", 1)],  # Google only vs multiple engines, on the biggest model
    "known_facts": [("none", None), ("serpapi", None)],  # small model with search vs big model without, on old facts
    "simpleqa_verified": [("serpapi", None)],
    "frames": [("serpapi", None)],
    "livenewsbench": [("serpapi", None)],
    # Plain tool calling vs MCP vs Qwen-Agent, plus both of our loops with Qwen-Agent's limit of 20 model calls
    "pilot": [("serpapi", None), ("mcp", None), ("qwen-agent", None), ("mcp-20", None), ("serpapi-20", None)],
    "effort": [("serpapi-off", None), ("serpapi-low", None)],  # Qwen4's lower thinking levels; its default scored 100
    "models_rerun": [("serpapi", None)],  # the models test again on a newer Ollama, to check older rows still hold
}
QUESTIONS = {"effort": "models", "models_rerun": "models"}  # tests that reuse another test's questions
# Pages that may publish the answers: the benchmarks' own pages and this repo.
LEAKS = ("qwen-web-search", "simpleqa", "frames-benchmark", "frames benchmark", "livenewsbench", "huggingface.co/datasets")

test, *names = sys.argv[1:]  # python bench.py models [qwen3.5:9b qwen3.5:4b]
models = names or [m["name"] for m in qwen_models()]
setups = TESTS[test]
question_file = f"benchmark/questions/{QUESTIONS.get(test, test)}.yaml"
if not os.path.exists(question_file):
    question_file = f"benchmark/questions/public/{test}.yaml"
questions = yaml.safe_load(open(question_file, encoding="utf-8"))
done = set()  # rows already in RESULTS, so an interrupted run picks up where it stopped
if os.path.exists(RESULTS):
    rows = map(json.loads, open(RESULTS, encoding="utf-8"))
    done = {(r["test"], r["model"], r["setup"], r["question"], r["run"]) for r in rows}

with open(RESULTS, "a", encoding="utf-8") as out:
    for model in models:
        todo = [(setup, q, run) for setup, first in setups if model in models[:first] for q in questions
                for run in range(1, RUNS + 1) if (test, model, setup, q["id"], run) not in done]
        if not todo:
            continue
        load(model)  # so the first answer's time doesn't include loading the model
        for setup, q, run in todo:
            print(f"\n{model} | {setup} | {q['id']} | run {run}: {q['prompt']}")
            squash = lambda text: "".join((text or "").lower().split())  # ignore spaces: "168 만 3,000원" is "168만 3,000원"
            found = lambda text: any(squash(a) in squash(text) for a in q["accept"])
            start, payloads = time.time(), []
            try:
                for event in SETUPS[setup](q["prompt"], model=model):
                    if "payload" in event:
                        payloads.append(event["payload"])
                result = event  # the last event is the answer
            except Exception as e:
                result = {"answer": "", "searches": [], "error": str(e)}
            row = {"test": test, "model": model, "setup": setup, "question": q["id"], "run": run, **result,
                   "total_seconds": round(time.time() - start, 1), "correct": found(result["answer"]),
                   "grounded": any(map(found, payloads)) if payloads else None,  # did the results hold the answer?
                   "leak": any(m in p.lower() for p in payloads for m in LEAKS)}
            print(f"  -> {[s['tool'] for s in result['searches']]} | correct: {row['correct']} | grounded: {row['grounded']}")
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
        unload(model)
