data_ingestion_framework/
│
├── configs/
│   ├── customer_ingest.yaml
│   └── sales_ingest.yaml
│
├── src/
│   ├── reader.py
│   ├── transformer.py
│   ├── dqm.py
│   ├── loader.py
│   └── main.py
│
├── logs/
└── output/


A reusable ingestion framework should:

Read any file type (CSV, Excel, JSON, Parquet).

Apply transformations defined only in config (no hard‑coded logic).

Apply DQM checks (null checks, datatype checks, domain checks, duplicates, custom rules).

Load output into:

a database table (SQLite, Postgres, MySQL), or

a CSV/Parquet file.

Generate logs + DQM reports.

Everything should be config‑driven, so adding a new dataset requires only a new config file.