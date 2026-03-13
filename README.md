# Zero-Copy Lakehouse Project

## 🎯 Overview
This project demonstrates a **Zero-Copy Lakehouse** architecture. The goal is to provide high-performance analytics without moving or duplicating underlying data, reducing storage costs and data latency.

## 🛠️ Tech Stack
- **Storage:** (e.g., S3 / Azure Data Lake / Local Parquet)
- **Table Format:** (e.g., Apache Iceberg / Delta Lake)
- **Engine:** (e.g., DuckDB / Trino / Spark)
- **Language:** Python

## 🚀 Key Features
- **Zero-Copy Cloning:** Efficiently creating environments for dev/test without duplicating data.
- **Unified Metadata:** Accessing the same data across different compute engines.
- **Time Travel:** Querying historical versions of the data.

## 🏁 Getting Started
1. Clone the repo:
   `git clone https://github.com/ATHARNAWAZ/ZERO_COPY_LAKEHOUSE.git`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Run the main script:
   `python main.py`