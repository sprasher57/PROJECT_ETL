# PySpark Config-Driven ETL Framework

A reusable, configuration-driven ingestion pipeline built with Python and PySpark. The framework reads source data, applies configured transformations, validates the resulting data, and writes it to a file or database table.

## Features

- CSV, Excel, and Parquet input
- YAML-based pipeline configuration
- Column renaming
- Spark SQL filtering
- Data-quality checks:
  - Required/null columns
  - Allowed-domain values
  - Data types
- CSV or Parquet file output
- Optional JDBC database output
- Custom CSV output filenames with headers
- Environment-variable database credentials

## Pipeline Overview

```text
YAML configuration
        |
        v
Read source data ----------------> PySpark DataFrame
        |
        v
Apply rename and filter rules
        |
        v
Run data-quality checks
        |
        v
Load to file or database
```

The pipeline stops and does not write output when a DQM check fails.

## Project Structure

```text
PROJECT_ETL/
├── configs/
│   └── customers_config.yaml
├── source/
│   └── customers.csv               # Ignored by Git
├── target/                         # Ignored by Git
├── dqm.py                         # Data-quality checks
├── loader.py                      # File/JDBC loading
├── main.py                        # Pipeline entry point
├── reader.py                      # Input readers
├── transformer.py                  # Configured transformations
├── requirements.txt
└── README.md
```

## Requirements

- Windows 10 or 11
- Python 3.12
- Java 17
- PySpark
- Hadoop Windows binaries, including `winutils.exe`, for local Windows file operations

## Installation

Clone the repository and enter the project directory:

```powershell
cd PROJECT_ETL
```

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Verify Java and Python:

```powershell
java -version
python --version
```

The Java version should be Java 17, and Python should be Python 3.12.

### Windows Hadoop Setup

Set `HADOOP_HOME` to a directory containing `bin\winutils.exe` and `bin\hadoop.dll`:

```powershell
$env:HADOOP_HOME="C:\hadoop"
$env:PATH="C:\hadoop\bin;$env:PATH"
```

To set `HADOOP_HOME` persistently for the user:

```powershell
[Environment]::SetEnvironmentVariable("HADOOP_HOME", "C:\hadoop", "User")
```

## Running the Pipeline

Run the default configuration:

```powershell
python main.py
```

Run a specific configuration:

```powershell
python main.py configs/customers_config.yaml
```

A successful run prints:

```text
Output file created: target/customers_output.csv
Pipeline completed successfully
```

A failed DQM run prints the validation errors and does not load the output.

## Configuration

Configuration files are YAML documents stored in `configs/`.

### Example

```yaml
input:
  format: csv
  path: "source"

transformations:
  - type: rename
    columns:
      customerID: id
      FullName: name

  - type: filter
    condition: "id is not null"

dqm_checks:
  - type: not_null
    columns:
      - id

  - type: domain
    column: status
    allowed_values:
      - Active
      - Inactive

  - type: datatype
    columns:
      id: string
      status: string

output:
  mode: file
  format: csv
  path: "target"
  filename: "customers_output.csv"
```

Paths are resolved by PySpark from the process working directory. Using paths relative to the project directory makes configurations portable.

## Input Formats

| Format | Configuration value | Notes |
|---|---|---|
| CSV | `csv` | Reads the header and infers schema |
| Excel | `excel` | Converts through pandas before creating a Spark DataFrame |
| Parquet | `parquet` | Reads a Parquet file or directory |

## Transformations

### Rename Columns

```yaml
transformations:
  - type: rename
    columns:
      old_name: new_name
```

### Filter Rows

```yaml
transformations:
  - type: filter
    condition: "id is not null"
```

Filter conditions use Spark SQL expressions.

## Data-Quality Checks

### Not-Null Check

```yaml
- type: not_null
  columns:
    - id
    - name
```

Reports a failure when one or more values are null.

### Domain Check

```yaml
- type: domain
  column: status
  allowed_values:
    - Active
    - Inactive
```

Reports a failure for values outside the allowed list.

### Datatype Check

```yaml
- type: datatype
  columns:
    id: string
    status: string
```

The framework compares the Spark `simpleString()` schema value, such as `string`, `int`, or `double`.

## File Output

When `filename` is configured, the framework combines the Spark output into one named file.

```yaml
output:
  mode: file
  format: csv
  path: "target"
  filename: "customers_output.csv"
```

CSV output includes a header row. Without `filename`, Spark produces a standard output directory containing partitioned files and a `_SUCCESS` marker.

Supported output formats include Spark-compatible formats such as `csv` and `parquet`.

## JDBC Database Output

Example:

```yaml
output:
  mode: table
  jdbc_url: "jdbc:postgresql://localhost:5432/appdb"
  table: "customers"
```

Set credentials through environment variables:

```powershell
$env:DB_USER="database_user"
$env:DB_PASSWORD="database_password"
python main.py
```

Do not store real passwords in committed YAML files or source code. The database JDBC driver for your database must also be available to PySpark.

## Adding Another Dataset

1. Place the source file in `source/` or update the `input.path` setting.
2. Create a new YAML file under `configs/`.
3. Define its input, transformations, DQM checks, and output.
4. Run:

```powershell
python main.py configs/my_new_config.yaml
```

## Git and Sensitive Data

The repository ignores:

- `.venv/`
- Python cache files
- Logs
- `source/`
- `target/`
- `.env` and private-key files
- `.vscode/`

Do not commit source data, output data, credentials, logs, private keys, or virtual environments. Remove sensitive files from Git history if they were committed previously and rotate any exposed credentials.

## Troubleshooting

### PySpark Cannot Find Java

Set `JAVA_HOME` to your Java 17 installation and add Java's `bin` directory to `PATH`.

### Hadoop Native-Library Error on Windows

Confirm these values:

```powershell
$env:HADOOP_HOME
Test-Path "C:\hadoop\bin\winutils.exe"
```

Both `HADOOP_HOME` and `winutils.exe` must be available.

### `DQM FAILED`

Review the printed check errors, then update the source data or adjust the configured allowed values, datatype expectations, or null-column rules.

### Unsupported Input Format

Supported formats are `csv`, `excel`, and `parquet`. JSON is not implemented in the current reader.

## Current Limitations

- JSON input is not implemented
- Transformations support rename and filter operations
- DQM supports null, domain, and datatype checks
- No duplicate or custom-rule checks are implemented
- DQM reports are printed to the terminal rather than saved to a file
- Database credentials require `DB_USER` and `DB_PASSWORD` when table loading is used
