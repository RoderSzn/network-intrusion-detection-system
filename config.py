"""
Configuration settings for NIDS
"""
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')

# Model directories
MODEL_DIR = os.path.join(BASE_DIR, 'models')

# Log directory
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# Dataset settings
DATASET_TYPE = 'cicids2017'  # or 'nslkdd'
LABEL_COLUMN = 'Label'  # Column name for labels in dataset

# Training settings
TEST_SIZE = 0.2
RANDOM_STATE = 42
VALIDATION_SPLIT = 0.2

# Model hyperparameters
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 20
RF_N_JOBS = -1

NN_EPOCHS = 50
NN_BATCH_SIZE = 256
NN_LEARNING_RATE = 0.001

LSTM_EPOCHS = 50
LSTM_BATCH_SIZE = 128
LSTM_WINDOW_SIZE = 10

# Live capture settings
NETWORK_INTERFACE = 'eth0'  # Change based on your system
PACKET_TIMEOUT = 1
FLOW_TIMEOUT = 300  # seconds
MAX_FLOWS = 10000

# Dashboard settings
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000
DEBUG_MODE = True
SECRET_KEY = 'nids-secret-key-change-in-production'

# Alert settings
ALERT_CONFIDENCE_THRESHOLD = 0.7
HIGH_SEVERITY_ATTACKS = ['DDoS', 'DoS', 'Infiltration', 'Bot']
MEDIUM_SEVERITY_ATTACKS = ['Web Attack', 'Brute Force', 'PortScan']

# File paths for sample dataset
# Download from: https://www.unb.ca/cic/datasets/ids-2017.html
CICIDS2017_FILES = {
    'monday': 'Monday-WorkingHours.pcap_ISCX.csv',
    'tuesday': 'Tuesday-WorkingHours.pcap_ISCX.csv',
    'wednesday': 'Wednesday-workingHours.pcap_ISCX.csv',
    'thursday': 'Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv',
    'friday': 'Friday-WorkingHours-Morning.pcap_ISCX.csv'
}

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODEL_DIR, LOG_DIR]:
    os.makedirs(directory, exist_ok=True)