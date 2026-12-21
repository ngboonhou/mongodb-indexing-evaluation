import os
import pandas as pd
import matplotlib.pyplot as plt

RESULTS_CSV = os.path.join("results", "benchmark_results.csv")
CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

df = pd.read_csv(RESULTS_CSV)

# Fig 1: Median Query Execution Time on Full Dataset (C0 vs C1 vs C2)
full_df = df[df["dataset"] == "full"]
pivot_exec = full_df.pivot(index="query", columns="config", values="median_ms")
ax = pivot_exec.plot(kind="bar", figsize=(9, 5), rot=0)
ax.set_title("Median Query Execution Time (Full Dataset: 541,909 Records)")
ax.set_xlabel("Query ID")
ax.set_ylabel("Median Execution Time (ms)")
ax.legend(title="Configuration")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "fig1_execution_time_full.png"), dpi=300)
plt.close()

# Fig 2: Scalability Line Graph (Q4 Compound ESR Query across 100k -> 250k -> full)
q4_df = df[df["query"] == "Q4"].copy()
order_map = {"100k": 100_000, "250k": 250_000, "full": 541_909}
q4_df["size_num"] = q4_df["dataset"].map(order_map)
q4_df = q4_df.sort_values("size_num")

plt.figure(figsize=(8, 5))
for cfg in ["C0", "C1", "C2"]:
    sub = q4_df[q4_df["config"] == cfg]
    plt.plot(sub["size_num"], sub["median_ms"], marker="o", label=cfg)
plt.title("Query Scalability Across Dataset Sizes (Q4: Equality + Sort + Range)")
plt.xlabel("Dataset Size (Documents)")
plt.ylabel("Median Execution Time (ms)")
plt.legend(title="Configuration")
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "fig2_scalability_q4.png"), dpi=300)
plt.close()

# Fig 3: Index Storage Size & 10k Insert Overhead (Full Dataset)
res_full = full_df.drop_duplicates(subset=["config"]).set_index("config")[
    ["index_size_mb", "build_time_s", "insert_time_s"]
]
ax = res_full.plot(kind="bar", subplots=True, layout=(1, 3), figsize=(12, 4), legend=False, rot=0)
plt.suptitle("Resource Overhead on Full Dataset (C0 vs C1 vs C2)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "fig3_resource_overhead.png"), dpi=300)
plt.close()

print("Saved charts to charts/ folder.")