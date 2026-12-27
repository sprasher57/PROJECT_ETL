import yaml
from reader import read_data
from transformer import apply_transformations
from dqm import run_dqm
from loader import load_data
import sys


def run_pipeline(config_path):
    with open(config_path, "r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    df = read_data(config)
    df = apply_transformations(df, config)

    errors = run_dqm(df, config)
    if errors:
        print("DQM FAILED:")
        for e in errors:
            print(" -", e)
        return

    load_data(df, config)
    print("Pipeline completed successfully")


if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "configs/customers_config.yaml"
    run_pipeline(config_path)