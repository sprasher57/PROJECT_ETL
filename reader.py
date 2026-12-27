import pandas as pd
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("IngestionFramework").getOrCreate()

def read_data(config):
    fmt = config["input"]["format"]
    path = config["input"]["path"]

    if fmt == "csv":
        return spark.read.csv(path,header=True,inferSchema=True)

    elif fmt == "excel":
        pdf = pd.read_excel(path)
        return spark.createDataFrame(pdf)

    elif fmt == "parquet":
        return spark.read.parquet(path)

    else:
        raise Exception("Unsupported format")