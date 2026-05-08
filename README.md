# ML/MLOps Technical Assessment

Minimal MLOps-style batch job that computes a rolling mean and generates binary signals from OHLCV data.

## Quick Start (How to run)

### Method 1: Local Python
```bash
# 1. Install requirements
pip install -r requirements.txt

# 2. Run the script
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

### Method 2: Docker
```bash
# 1. Build the image
docker build -t mlops-task .

# 2. Run the container
docker run --rm mlops-task
```

## Deliverables
- `run.py`: Core processing script
- `config.yaml`: Configuration parameters
- `data.csv`: OHLCV dataset (10,000 rows)
- `requirements.txt`: Python dependencies
- `Dockerfile`: Containerization setup
- `metrics.json`: Sample output from successful run
- `run.log`: Sample log from successful run

## Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the program:
   ```bash
   python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
   ```

## Docker Instructions

1. Build the image:
   ```bash
   docker build -t mlops-task .
   ```

2. Run the container:
   ```bash
   docker run --rm mlops-task
   ```

## Example Metrics Output (`metrics.json`)
```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4989,
  "latency_ms": 22,
  "seed": 42,
  "status": "success"
}
```
