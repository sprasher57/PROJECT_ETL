import yaml
from reader import read_data
from transformer import apply_transformations
from dqm import run_dqm
from loader import load_data

def run_pipeline(config_path):
    config = yaml.safe_load(open(config_path))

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
    run_pipeline("configs/customer_ingest.yaml")