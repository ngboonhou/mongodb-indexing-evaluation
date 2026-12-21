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