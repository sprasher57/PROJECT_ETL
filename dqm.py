from pyspark.sql.functions import col


def run_dqm(df, config):
    errors = []

    for check in config.get("dqm_checks", []):
        if check["type"] == "not_null":
            for c in check["columns"]:
                null_count = df.filter(col(c).isNull()).count()
                if null_count > 0:
                    errors.append(f"Null Values found in {c}")

        elif check["type"] == "domain":
            allowed = check["allowed_values"]
            c = check["column"]
            invalid = df.filter(col(c).isNull() | ~col(c).isin(allowed)).count()
            if invalid > 0:
                errors.append(f"Invalid domain values in {c}")

        elif check["type"] == "datatype":
            for col_name, dtype in check["columns"].items():
                actual_type = df.schema[col_name].dataType.simpleString()
                if actual_type != dtype:
                    errors.append(
                        f"Datatype mismatch in {col_name}: expected {dtype}, got {actual_type}"
                    )

    return errors