import os
import json
import time
import numpy as np
import pandas as pd
from datetime import datetime
from pymongo import MongoClient, ASCENDING
from scipy.stats import mannwhitneyu

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "online_retail_db"
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)

COLLECTIONS = {
    "100k": "retail_100k",
    "250k": "retail_250k",
    "full": "retail_full",
}

CONFIGS = {
    "C0": [],
    "C1": [
        [("CustomerID", ASCENDING)],
        [("Country", ASCENDING)],
        [("InvoiceDate", ASCENDING)],
        [("Quantity", ASCENDING)],
    ],
    "C2": [
        [("CustomerID", ASCENDING), ("InvoiceDate", ASCENDING)],
        [("Country", ASCENDING), ("InvoiceDate", ASCENDING), ("Quantity", ASCENDING)],
    ],
}

QUERIES = {
    "Q1": {"filter": {"CustomerID": 17850}, "sort": None},
    "Q2": {
        "filter": {"InvoiceDate": {"$gte": datetime(2011, 6, 1), "$lt": datetime(2011, 7, 1)}},
        "sort": None,
    },
    "Q3": {"filter": {"Country": "France"}, "sort": [("InvoiceDate", ASCENDING)]},
    "Q4": {
        "filter": {"Country": "Germany", "Quantity": {"$gte": 10}},
        "sort": [("InvoiceDate", ASCENDING)],
    },
    "Q5": {
        "filter": {
            "CustomerID": 17850,
            "InvoiceDate": {"$gte": datetime(2011, 1, 1), "$lt": datetime(2012, 1, 1)},
        },
        "sort": [("InvoiceDate", ASCENDING)],
    },
    "Q6": {"filter": {"Country": "United Kingdom"}, "sort": [("InvoiceDate", ASCENDING)]},
}

WARMUP_RUNS = 5
MEASURED_RUNS = 30
INSERT_BATCH = 10_000


def extract_stages(plan: dict) -> list:
    stages = []
    def walk(node):
        if isinstance(node, dict):
            if "stage" in node:
                stages.append(node["stage"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)
    walk(plan)
    return list(dict.fromkeys(stages))


def measure_insert_overhead(coll, sample_docs: list) -> float:
    batch = [{k: v for k, v in doc.items() if k != "_id"} for doc in sample_docs]
    start = time.perf_counter()
    res = coll.insert_many(batch, ordered=False)
    elapsed_s = time.perf_counter() - start
    coll.delete_many({"_id": {"$in": res.inserted_ids}})
    return elapsed_s


def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    summary_rows = []
    raw_times = {}  # (size, query_id, config) -> list of 30 executionTimeMillis
    sample_explain = {}

    for size_label, coll_name in COLLECTIONS.items():
        coll = db[coll_name]
        # Grab 10,000 docs once for insert-overhead benchmark
        sample_docs = list(coll.find({}, limit=INSERT_BATCH))

        for cfg_id, index_specs in CONFIGS.items():
            print(f"\n=== Dataset: {size_label} | Config: {cfg_id} ===")
            coll.drop_indexes()

            # Build indexes & measure build time
            build_start = time.perf_counter()
            for spec in index_specs:
                coll.create_index(spec)
            build_time_s = time.perf_counter() - build_start if index_specs else 0.0

            # Measure total index size in MB
            stats = db.command("collStats", coll_name)
            index_size_mb = stats.get("totalIndexSize", 0) / (1024 * 1024)

            # Measure 10k insert overhead
            insert_time_s = measure_insert_overhead(coll, sample_docs)
            print(f"Build: {build_time_s:.3f}s | Index Size: {index_size_mb:.2f} MB | Insert 10k: {insert_time_s:.3f}s")

            for q_id, q_spec in QUERIES.items():
                def run_explain():
                    cursor = coll.find(q_spec["filter"])
                    if q_spec["sort"]:
                        cursor = cursor.sort(q_spec["sort"])
                    return cursor.explain()

                for _ in range(WARMUP_RUNS):
                    run_explain()

                times_ms = []
                last_exp = None
                for _ in range(MEASURED_RUNS):
                    exp = run_explain()
                    times_ms.append(exp["executionStats"]["executionTimeMillis"])
                    last_exp = exp

                es = last_exp["executionStats"]
                n_ret = es["nReturned"]
                docs_ex = es["totalDocsExamined"]
                keys_ex = es["totalKeysExamined"]
                ratio = (docs_ex / n_ret) if n_ret > 0 else 0.0
                stages = " -> ".join(extract_stages(last_exp["queryPlanner"]["winningPlan"]))

                raw_times[(size_label, q_id, cfg_id)] = times_ms
                sample_explain[f"{size_label}_{cfg_id}_{q_id}"] = {
                    "nReturned": n_ret,
                    "totalDocsExamined": docs_ex,
                    "totalKeysExamined": keys_ex,
                    "stages": stages,
                }

                row = {
                    "dataset": size_label,
                    "config": cfg_id,
                    "query": q_id,
                    "median_ms": float(np.median(times_ms)),
                    "mean_ms": float(np.mean(times_ms)),
                    "std_ms": float(np.std(times_ms, ddof=1)),
                    "p95_ms": float(np.percentile(times_ms, 95)),
                    "nReturned": n_ret,
                    "totalDocsExamined": docs_ex,
                    "totalKeysExamined": keys_ex,
                    "examined_to_returned": round(ratio, 2),
                    "stages": stages,
                    "index_size_mb": round(index_size_mb, 3),
                    "build_time_s": round(build_time_s, 3),
                    "insert_time_s": round(insert_time_s, 3),
                }
                summary_rows.append(row)
                print(f"  {q_id}: median={row['median_ms']} ms | docs={docs_ex} | keys={keys_ex} | {stages}")

    df_res = pd.DataFrame(summary_rows)

    # Calculate Improvement (%) vs C0 median
    c0_medians = (
        df_res[df_res["config"] == "C0"]
        .set_index(["dataset", "query"])["median_ms"]
        .to_dict()
    )

    def calc_improvement(r):
        if r["config"] == "C0":
            return 0.0
        t0 = c0_medians.get((r["dataset"], r["query"]), 0.0)
        if t0 == 0:
            return None
        return round(((t0 - r["median_ms"]) / t0) * 100.0, 2)

    df_res["improvement_pct"] = df_res.apply(calc_improvement, axis=1)
    df_res.to_csv(os.path.join(RESULTS_DIR, "benchmark_results.csv"), index=False)

    # Mann-Whitney U test (C1 vs C2, alpha=0.05)
    mwu_rows = []
    for size_label in COLLECTIONS.keys():
        for q_id in QUERIES.keys():
            t1 = raw_times[(size_label, q_id, "C1")]
            t2 = raw_times[(size_label, q_id, "C2")]
            stat, pval = mannwhitneyu(t1, t2, alternative="two-sided")
            mwu_rows.append({
                "dataset": size_label,
                "query": q_id,
                "u_statistic": float(stat),
                "p_value": float(pval),
                "significant_alpha_0_05": pval < 0.05,
            })
    pd.DataFrame(mwu_rows).to_csv(os.path.join(RESULTS_DIR, "mann_whitney_u.csv"), index=False)

    with open(os.path.join(RESULTS_DIR, "explain_logs.json"), "w") as f:
        json.dump(sample_explain, f, indent=2)

    print("\nSaved results/benchmark_results.csv, results/mann_whitney_u.csv, and results/explain_logs.json")
    client.close()


if __name__ == "__main__":
    main()