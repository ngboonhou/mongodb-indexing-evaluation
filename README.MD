# A Comparative Evaluation of Indexing Techniques for Query Performance in MongoDB

This repository contains the source code, datasets, benchmark scripts, statistical analysis, generated figures, and execution screenshots for our **SEG2102 Database Management Systems** final assignment.

## Research Objectives
1. **O1:** Investigate the impact of indexing on MongoDB query performance.
2. **O2:** Compare single-field (`C1`) and ESR-ordered compound indexing (`C2`).
3. **O3:** Evaluate query execution time and database resource efficiency under different index configurations.

## Experimental Environment
* **Database:** MongoDB Community Server 9.0.9 (Standalone, single-node)
* **Driver & Language:** Python 3.11+ with PyMongo `4.20.3`
* **Libraries:** `pandas`, `openpyxl`, `matplotlib`, `scipy`
* **Hardware / OS:** Windows 11, Intel Core i5-12450H, 24 GB DDR4 RAM, 1 TB NVMe SSD

## Repository Structure
```text
mongodb-indexing-evaluation/
├── README.md
├── requirements.txt
├── data/
│   └── Online Retail.xlsx          # UCI Online Retail dataset (541,909 records)
├── scripts/
│   ├── 01_seed_data.py             # Seeds 100k, 250k, and full collections (seed=42)
│   ├── 02_run_benchmarks.py        # Runs C0/C1/C2 across Q1–Q6 + Mann-Whitney U test
│   └── 03_plot_results.py          # Generates charts from benchmark_results.csv
├── results/
│   ├── benchmark_results.csv       # Summary metrics (median, mean, std, p95, overhead)
│   ├── explain_logs.json           # Raw MongoDB executionStats stages & counts
│   └── mann_whitney_u.csv          # Statistical validation (C1 vs C2, α = 0.05)
├── charts/
│   ├── fig1_execution_time_full.png
│   ├── fig2_scalability_q4.png
│   └── fig3_resource_overhead.png
└── screenshots/
    ├── 01_seed_data.png
    ├── 02a_benchmark_100k.png
    ├── 02b_benchmark_250k.png
    ├── 02c_benchmark_full.png
    └── 03_compass_collections_stats.png


Setup & Execution Instructions
Prerequisites

    MongoDB Community Server 9.0.9 (running locally on mongodb://localhost:27017/)

    Python 3.11+

    Git

Step 1: Clone the Repository

git clone https://github.com/YOUR_USERNAME/mongodb-indexing-evaluation.git
cd mongodb-indexing-evaluation

Step 2: Set Up the Python Environment

python -m venv .venv

# Windows:
.venv\Scripts\activate

# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt

Step 3: Verify MongoDB Is Running

Make sure your local MongoDB server (mongod) is active on port 27017. On Windows, open Services (services.msc) and confirm MongoDB Server is Running.
Step 4: Run the Scripts in Sequence

python scripts/01_seed_data.py
python scripts/02_run_benchmarks.py
python scripts/03_plot_results.py

Expected Outputs

    results/benchmark_results.csv — Summary metrics (median_ms, mean_ms, std_ms, p95_ms, index_size_mb, build_time_s, insert_time_s, improvement_pct)

    results/explain_logs.json — Raw MongoDB executionStats plans and document/key counts

    results/mann_whitney_u.csv — Statistical significance results comparing C1 and C2 (alpha = 0.05)

    charts/ — fig1_execution_time_full.png, fig2_scalability_q4.png, fig3_resource_overhead.png

Execution Evidence (Screenshots)
1. Data Seeding (01_seed_data.py)
2. Benchmark Execution (02_run_benchmarks.py)

100k Dataset:

250k Dataset:

Full Dataset (541,909 records):
3. MongoDB Compass Collection & Index Stats
Generated Results & Charts
Median Query Execution Time (Full Dataset)
Scalability Across Dataset Sizes (Q4: Equality + Sort + Range)
Resource Overhead (Full Dataset: Index Size, Build Time, Insert Time)
