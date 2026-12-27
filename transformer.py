from pyspark.sql.functions import expr

def apply_transformations(df, config):
    for t in config.get("transformations",[]):
        if t["type"] == "rename":
            for old,new in t["columns"].items():
                df = df.withColumnRenamed(old, new)

        elif t["type"] == "filter":
            df = df.filter(expr(t["condition"]))

    return df