# A Comparative Evaluation of Indexing Techniques for Query Performance in MongoDB

This repository contains the source code, datasets, benchmark scripts, statistical analysis, generated figures, and execution screenshots for our **SEG2102 Database Management Systems** final assignment.

## Research Objectives

- **O1:** Investigate the impact of indexing on MongoDB query performance.
- **O2:** Compare single-field (`C1`) and ESR-ordered compound indexing (`C2`).
- **O3:** Evaluate query execution time and database resource efficiency under different index configurations.

## Experimental Environment

- **Database:** MongoDB Community Server 9.0.9 (Standalone, single-node)
- **Driver & Language:** Python 3.12+ with PyMongo `4.20.3`
- **Libraries:** `pandas`, `openpyxl`, `matplotlib`, `scipy`
- **Hardware / OS:** Windows 11, Intel Core i5-12450H, 24 GB DDR4 RAM, 1 TB NVMe SSD

## Repository Structure

```text
mongodb-indexing-evaluation/
├── README.md
├── requirements.txt
├── mongodb_indexing_evaluation.ipynb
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
```

## Setup and Execution

### Prerequisites

- MongoDB Community Server 9.0.9, running locally on `mongodb://localhost:27017/`
- Python 3.12+
- Git

### Step 1: Clone the repository

```bash
git clone [https://github.com/ngboonhou/mongodb-indexing-evaluation.git](https://github.com/ngboonhou/mongodb-indexing-evaluation.git)
cd mongodb-indexing-evaluation
```

### Step 2: Set up the Python environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Step 3: Check that MongoDB is running

Make sure `mongod` is active on port 27017. On Windows, open `services.msc` and confirm that MongoDB Server is running.

### Step 4: Run the scripts in order

Run these from the repository root.

```bash
python scripts/01_seed_data.py
python scripts/02_run_benchmarks.py
python scripts/03_plot_results.py
```

> **Note:** The first script drops and recreates the three `retail_*` collections in `online_retail_db`. The other two overwrite the files in `results/` and `charts/`.

## Expected Outputs

| Path | Contents |
| :--- | :--- |
| `results/benchmark_results.csv` | Median, mean, standard deviation and P95 times, examination counts, plan stages, index size, build time, insert time and improvement over C0 |
| `results/explain_logs.json` | Returned, documents examined, keys examined and plan stages for each run |
| `results/mann_whitney_u.csv` | Mann-Whitney U test of C1 against C2 (α = 0.05) |
| `charts/` | Three figures, shown below |

## Execution Evidence

### 1. Data seeding

![Data seeding](screenshots/01_seed_data.png)

### 2. Benchmark execution

#### 100k dataset

![Benchmark, 100k](screenshots/02a_benchmark_100k.png)

#### 250k dataset

![Benchmark, 250k](screenshots/02b_benchmark_250k.png)

#### Full dataset (541,909 records)

![Benchmark, full](screenshots/02c_benchmark_full.png)

### 3. MongoDB Compass collection and index statistics

![Compass statistics](screenshots/03_compass_collections_stats.png)

## Results and Charts

### Median query execution time (full dataset)

![Execution time](charts/fig1_execution_time_full.png)

### Scalability across dataset sizes (Q4: equality, sort and range)

![Scalability](charts/fig2_scalability_q4.png)

### Resource overhead (full dataset)

![Resource overhead](charts/fig3_resource_overhead.png)

### 4. Chart generation (`03_plot_results.py`)

![Chart generation](screenshots/04_plot_results.png)

## Dataset

Chen, D. *Online Retail*. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33 (CC BY 4.0)
