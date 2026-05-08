import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import os
import sys

def setup_logging(log_file):
    # Ensure log directory exists if it's a path
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

def write_metrics(output_path, metrics):
    # Ensure output directory exists if it's a path
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(output_path, 'w') as f:
        json.dump(metrics, f, indent=2)

def main():
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument("--input", required=True, help="Input data.csv")
    parser.add_argument("--config", required=True, help="Input config.yaml")
    parser.add_argument("--output", required=True, help="Output metrics.json")
    parser.add_argument("--log-file", required=True, help="Output run.log")
    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job start timestamp")

    start_time = time.time()
    version = "v1" # Default version for error output if loading fails
    seed = 42      # Default seed

    try:
        # Load config
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file not found: {args.config}")
        
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
        
        if not config:
            raise ValueError("Config file is empty or invalid YAML")
            
        required_config = ['seed', 'window', 'version']
        for key in required_config:
            if key not in config:
                raise ValueError(f"Missing required config field: {key}")
        
        seed = config['seed']
        window = config['window']
        version = config['version']
        
        np.random.seed(seed)
        logging.info(f"Config loaded + validated (seed={seed}/window={window}/version={version})")

        # Load dataset
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input file not found: {args.input}")
        
        try:
            df = pd.read_csv(args.input)
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {str(e)}")
            
        if df.empty:
            raise ValueError("Empty file")
        
        if 'close' not in df.columns:
            raise ValueError("Missing required column (close)")
        
        rows_loaded = len(df)
        logging.info(f"Rows loaded: {rows_loaded}")

        # Rolling mean
        logging.info("Processing steps (rolling mean)")
        df['rolling_mean'] = df['close'].rolling(window=window).mean()
        
        # Signal generation
        logging.info("Processing steps (signal generation)")
        # handle the first window-1 rows: close > NaN is False, so signal becomes 0
        df['signal'] = (df['close'] > df['rolling_mean']).astype(int)
        
        signal_rate = float(df['signal'].mean())
        
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        metrics = {
            "version": version,
            "rows_processed": rows_loaded,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        logging.info(f"Metrics summary: {json.dumps(metrics)}")
        write_metrics(args.output, metrics)
        logging.info("Job end + status: success")
        
        # Print final metrics JSON to stdout as required by Docker
        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        logging.error(f"Exception / validation error: {str(e)}")
        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        write_metrics(args.output, error_metrics)
        print(json.dumps(error_metrics, indent=2))
        sys.exit(1)

if __name__ == "__main__":
    main()
