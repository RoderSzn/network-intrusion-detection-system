"""
NIDS - Data Preprocessing Module
Handles data loading, feature engineering, and preprocessing
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import os
import config

class NIDSPreprocessor:
    """
    Preprocessor for network intrusion detection datasets
    """
    
    def __init__(self, dataset_type='cicids2017'):
        self.dataset_type = dataset_type
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = None
        
    def load_data(self, filepath):
        """
        Load dataset based on type
        """
        print(f"Loading dataset from: {filepath}")
        
        if self.dataset_type == 'cicids2017':
            return self._load_cicids2017(filepath)
        elif self.dataset_type == 'nslkdd':
            return self._load_nslkdd(filepath)
        else:
            raise ValueError(f"Unknown dataset type: {self.dataset_type}")
    
    def _load_cicids2017(self, filepath):
        """Load CICIDS2017 dataset"""
        try:
            df = pd.read_csv(filepath, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(filepath, encoding='latin1')
        
        # Clean column names
        df.columns = df.columns.str.strip()
        
        # Handle infinite values
        df.replace([np.inf, -np.inf], np.nan, inplace=True)
        
        # Drop rows with missing values
        initial_rows = len(df)
        df.dropna(inplace=True)
        dropped_rows = initial_rows - len(df)
        
        if dropped_rows > 0:
            print(f"Dropped {dropped_rows} rows with missing values")
        
        print(f"Dataset loaded successfully: {len(df)} samples")
        return df
    
    def _load_nslkdd(self, filepath):
        """Load NSL-KDD dataset"""
        columns = [
            'duration', 'protocol_type', 'service', 'flag', 'src_bytes',
            'dst_bytes', 'land', 'wrong_fragment', 'urgent', 'hot',
            'num_failed_logins', 'logged_in', 'num_compromised', 'root_shell',
            'su_attempted', 'num_root', 'num_file_creations', 'num_shells',
            'num_access_files', 'num_outbound_cmds', 'is_host_login',
            'is_guest_login', 'count', 'srv_count', 'serror_rate',
            'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate', 'same_srv_rate',
            'diff_srv_rate', 'srv_diff_host_rate', 'dst_host_count',
            'dst_host_srv_count', 'dst_host_same_srv_rate',
            'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
            'dst_host_srv_diff_host_rate', 'dst_host_serror_rate',
            'dst_host_srv_serror_rate', 'dst_host_rerror_rate',
            'dst_host_srv_rerror_rate', 'label', 'difficulty'
        ]
        
        df = pd.read_csv(filepath, names=columns)
        print(f"Dataset loaded successfully: {len(df)} samples")
        return df
    
    def engineer_features(self, df, label_column='Label'):
        """
        Feature engineering for network traffic data
        """
        print("Engineering features...")
        
        # Check if label column exists
        if label_column not in df.columns:
            # Try common alternatives
            possible_labels = ['Label', ' Label', 'label', 'class', 'attack_type']
            for col in possible_labels:
                if col in df.columns:
                    label_column = col
                    print(f"Using label column: {label_column}")
                    break
            else:
                raise ValueError(f"Label column not found. Available columns: {df.columns.tolist()}")
        
        # Separate features and labels
        X = df.drop(columns=[label_column])
        y = df[label_column]
        
        # Store original feature names
        self.feature_names = X.columns.tolist()
        
        # Handle categorical variables
        categorical_cols = X.select_dtypes(include=['object']).columns
        
        if len(categorical_cols) > 0:
            print(f"Encoding {len(categorical_cols)} categorical features...")
            for col in categorical_cols:
                dummies = pd.get_dummies(X[col], prefix=col, drop_first=True)
                X = pd.concat([X, dummies], axis=1)
                X = X.drop(columns=[col])
        
        print(f"Feature engineering complete: {X.shape[1]} features")
        return X, y
    
    def preprocess_data(self, X, y=None, fit=True):
        """
        Normalize features and encode labels
        """
        # Scale features
        if fit:
            X_scaled = self.scaler.fit_transform(X)
            print("Fitted scaler on training data")
        else:
            X_scaled = self.scaler.transform(X)
        
        # Encode labels if provided
        if y is not None:
            if fit:
                y_encoded = self.label_encoder.fit_transform(y)
                print(f"Number of classes: {len(self.label_encoder.classes_)}")
                print(f"Classes: {self.label_encoder.classes_}")
            else:
                y_encoded = self.label_encoder.transform(y)
            return X_scaled, y_encoded
        
        return X_scaled
    
    def prepare_sequential_data(self, X, y, window_size=10):
        """
        Prepare data for LSTM model (sequential patterns)
        """
        print(f"Preparing sequential data with window size {window_size}...")
        
        X_seq = []
        y_seq = []
        
        for i in range(len(X) - window_size + 1):
            X_seq.append(X[i:i+window_size])
            y_seq.append(y[i+window_size-1])
        
        X_seq = np.array(X_seq)
        y_seq = np.array(y_seq)
        
        print(f"Sequential data prepared: {X_seq.shape}")
        return X_seq, y_seq
    
    def save_preprocessor(self, filename='preprocessor.pkl'):
        """Save preprocessor for later use"""
        filepath = os.path.join(config.MODEL_DIR, filename)
        with open(filepath, 'wb') as f:
            pickle.dump({
                'scaler': self.scaler,
                'label_encoder': self.label_encoder,
                'feature_names': self.feature_names,
                'dataset_type': self.dataset_type
            }, f)
        print(f"Preprocessor saved to {filepath}")
    
    def load_preprocessor(self, filename='preprocessor.pkl'):
        """Load saved preprocessor"""
        filepath = os.path.join(config.MODEL_DIR, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Preprocessor not found at {filepath}")
        
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.scaler = data['scaler']
            self.label_encoder = data['label_encoder']
            self.feature_names = data['feature_names']
            self.dataset_type = data.get('dataset_type', 'cicids2017')
        
        print(f"Preprocessor loaded from {filepath}")