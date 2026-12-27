def load_data(df, config):
    out = config["output"]

    if out["mode"] == "file":
        df.write.mode("overwrite").format(out["format"]).save(out["path"])

    elif out["mode"] == "table":
        url = out["jdbc_url"]
        table = out["table"]
        props = {"user":out["user"], "password":out["password"]}

        df.write.jdbc(url = url, table = table, mode = "overwrite",properties = props)

    else:
        raise Exception("Unsupported output mode")