import os
import shutil
from pathlib import Path


def load_data(df, config):
    out = config["output"]

    if out["mode"] == "file":
        output_format = out["format"]
        output_path = Path(out["path"])
        custom_filename = out.get("filename")

        if custom_filename:
            temp_path = output_path.parent / f".{output_path.name}.spark-temp"

            if temp_path.exists():
                shutil.rmtree(temp_path)

            writer = df.coalesce(1).write.mode("overwrite").format(output_format)
            if output_format.lower() == "csv":
                writer = writer.option("header", "true")

            writer.save(str(temp_path))

            if output_format.lower() == "csv":
                part_files = list(temp_path.glob("part-*.csv"))
            else:
                part_files = list(temp_path.glob("part-*"))

            if not part_files:
                shutil.rmtree(temp_path, ignore_errors=True)
                raise RuntimeError("Spark did not create an output data file")

            if output_path.exists():
                shutil.rmtree(output_path)
            output_path.mkdir(parents=True)

            final_path = output_path / custom_filename
            shutil.move(str(part_files[0]), str(final_path))
            shutil.rmtree(temp_path, ignore_errors=True)
            print(f"Output file created: {final_path}")
        else:
            writer = df.write.mode("overwrite").format(output_format)
            if output_format.lower() == "csv":
                writer = writer.option("header", "true")
            writer.save(str(output_path))

    elif out["mode"] == "table":
        url = out["jdbc_url"]
        table = out["table"]
        user = os.getenv("DB_USER", out.get("user"))
        password = os.getenv("DB_PASSWORD", out.get("password"))

        if not user or not password:
            raise RuntimeError("Database credentials must be provided through DB_USER and DB_PASSWORD")

        props = {"user": user, "password": password}

        df.write.jdbc(url=url, table=table, mode="overwrite", properties=props)

    else:
        raise Exception("Unsupported output mode")