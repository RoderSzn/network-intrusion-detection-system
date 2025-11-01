"""
Utility functions for NIDS
"""
import os
import logging
import json
from datetime import datetime
import config

def setup_logging(log_file='nids.log'):
    """
    Setup logging configuration
    """
    log_path = os.path.join(config.LOG_DIR, log_file)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger('NIDS')
    logger.info("Logging initialized")
    return logger

def load_config():
    """
    Load configuration settings
    """
    return config

def save_metrics(metrics, filename='metrics.json'):
    """
    Save model metrics to JSON file
    """
    filepath = os.path.join(config.MODEL_DIR, filename)
    with open(filepath, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"Metrics saved to {filepath}")

def load_metrics(filename='metrics.json'):
    """
    Load model metrics from JSON file
    """
    filepath = os.path.join(config.MODEL_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return None

def check_dataset_exists(dataset_name='monday'):
    """
    Check if dataset file exists
    """
    if config.DATASET_TYPE == 'cicids2017':
        filename = config.CICIDS2017_FILES.get(dataset_name)
        if filename:
            filepath = os.path.join(config.RAW_DATA_DIR, filename)
            return os.path.exists(filepath), filepath
    return False, None

def print_banner():
    """
    Print ASCII banner
    """
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║     AI-Based Network Intrusion Detection System          ║
    ║                     (NIDS v1.0)                          ║
    ║                                                           ║
    ║     Powered by TensorFlow & Scikit-learn                 ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)

def format_bytes(bytes_value):
    """
    Format bytes to human readable format
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} PB"

def get_timestamp():
    """
    Get current timestamp as string
    """
    return datetime.now().strftime('%Y%m%d_%H%M%S')

def create_sample_csv():
    """
    Create a small sample CSV for testing when real dataset is not available
    """
    import pandas as pd
    import numpy as np
    
    print("Creating sample dataset for testing...")
    
    # Sample data
    n_samples = 1000
    
    data = {
        'Duration': np.random.randint(0, 1000, n_samples),
        'Total Fwd Packets': np.random.randint(1, 100, n_samples),
        'Total Backward Packets': np.random.randint(1, 100, n_samples),
        'Total Length of Fwd Packets': np.random.randint(0, 50000, n_samples),
        'Total Length of Bwd Packets': np.random.randint(0, 50000, n_samples),
        'Fwd Packet Length Mean': np.random.uniform(0, 1500, n_samples),
        'Bwd Packet Length Mean': np.random.uniform(0, 1500, n_samples),
        'Flow Bytes/s': np.random.uniform(0, 100000, n_samples),
        'Flow Packets/s': np.random.uniform(0, 1000, n_samples),
        'Flow IAT Mean': np.random.uniform(0, 10000, n_samples),
        'Flow IAT Std': np.random.uniform(0, 5000, n_samples),
        'Fwd IAT Total': np.random.uniform(0, 10000, n_samples),
        'Bwd IAT Total': np.random.uniform(0, 10000, n_samples),
        'Fwd PSH Flags': np.random.randint(0, 5, n_samples),
        'Bwd PSH Flags': np.random.randint(0, 5, n_samples),
        'Fwd URG Flags': np.random.randint(0, 2, n_samples),
        'Bwd URG Flags': np.random.randint(0, 2, n_samples),
        'FIN Flag Count': np.random.randint(0, 5, n_samples),
        'SYN Flag Count': np.random.randint(0, 5, n_samples),
        'RST Flag Count': np.random.randint(0, 5, n_samples),
        'PSH Flag Count': np.random.randint(0, 5, n_samples),
        'ACK Flag Count': np.random.randint(0, 5, n_samples),
        'URG Flag Count': np.random.randint(0, 2, n_samples),
        'Down/Up Ratio': np.random.uniform(0, 10, n_samples),
        'Average Packet Size': np.random.uniform(0, 1500, n_samples),
        'Avg Fwd Segment Size': np.random.uniform(0, 1500, n_samples),
        'Avg Bwd Segment Size': np.random.uniform(0, 1500, n_samples),
    }
    
    # Labels
    labels = np.random.choice(
        ['BENIGN', 'DDoS', 'PortScan', 'Bot', 'Web Attack', 'Brute Force'],
        size=n_samples,
        p=[0.6, 0.1, 0.1, 0.1, 0.05, 0.05]
    )
    data['Label'] = labels
    
    df = pd.DataFrame(data)
    
    # Save to raw data directory
    filepath = os.path.join(config.RAW_DATA_DIR, 'sample_dataset.csv')
    df.to_csv(filepath, index=False)
    
    print(f"Sample dataset created: {filepath}")
    print(f"Total samples: {len(df)}")
    print(f"Label distribution:\n{df['Label'].value_counts()}")
    
    return filepath

if __name__ == "__main__":
    # Test utilities
    setup_logging()
    print_banner()
    create_sample_csv()