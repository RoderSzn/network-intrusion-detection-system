"""
Main script to train all NIDS models
Usage: python train_models.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.preprocessing import NIDSPreprocessor
from src.models import NIDSModelTrainer
from src.utils import setup_logging, print_banner, check_dataset_exists, create_sample_csv
from sklearn.model_selection import train_test_split
import config

def train_all_models(data_path=None, use_sample=False):
    """
    Complete training pipeline for all models
    """
    # Setup
    logger = setup_logging('training.log')
    print_banner()
    
    # Check for dataset
    if data_path is None:
        # Try to find dataset
        exists, data_path = check_dataset_exists('monday')
        
        if not exists:
            if use_sample:
                print("\n⚠️  Real dataset not found. Creating sample dataset for testing...")
                data_path = create_sample_csv()
            else:
                print("\n❌ Dataset not found!")
                print("\nPlease download CICIDS2017 dataset from:")
                print("https://www.unb.ca/cic/datasets/ids-2017.html")
                print(f"\nAnd place it in: {config.RAW_DATA_DIR}")
                print("\nOr run with --use-sample flag to create a test dataset")
                return False
    
    print(f"\n📁 Using dataset: {data_path}\n")
    
    # Initialize preprocessor
    print("="*60)
    print("STEP 1: Data Preprocessing")
    print("="*60)
    
    preprocessor = NIDSPreprocessor(dataset_type=config.DATASET_TYPE)
    
    # Load dataset
    df = preprocessor.load_data(data_path)
    
    # Sample data if too large (for faster training during development)
    if len(df) > 100000:
        print(f"\n⚠️  Dataset is large ({len(df)} samples). Sampling 100,000 for training...")
        df = df.sample(n=100000, random_state=config.RANDOM_STATE)
    
    print(f"\n📊 Dataset Statistics:")
    print(f"   Total samples: {len(df)}")
    print(f"\n   Attack distribution:")
    label_counts = df[config.LABEL_COLUMN].value_counts()
    for label, count in label_counts.items():
        print(f"   - {label}: {count} ({count/len(df)*100:.2f}%)")
    
    # Engineer features
    X, y = preprocessor.engineer_features(df, label_column=config.LABEL_COLUMN)
    
    # Split data
    print(f"\n🔀 Splitting data (test_size={config.TEST_SIZE})...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=config.TEST_SIZE,
        random_state=config.RANDOM_STATE,
        stratify=y
    )
    
    print(f"   Training samples: {len(X_train)}")
    print(f"   Testing samples: {len(X_test)}")
    
    # Preprocess
    print("\n🔄 Normalizing features...")
    X_train_scaled, y_train_encoded = preprocessor.preprocess_data(
        X_train, y_train, fit=True
    )
    X_test_scaled, y_test_encoded = preprocessor.preprocess_data(
        X_test, y_test, fit=False
    )
    
    # Save preprocessor
    preprocessor.save_preprocessor()
    
    # Initialize trainer
    trainer = NIDSModelTrainer()
    
    # Train Random Forest
    print("\n" + "="*60)
    print("STEP 2: Training Random Forest Classifier")
    print("="*60)
    
    try:
        rf_model, rf_acc = trainer.train_random_forest(
            X_train_scaled, y_train_encoded,
            X_test_scaled, y_test_encoded
        )
        print(f"✅ Random Forest training completed! Accuracy: {rf_acc:.4f}")
    except Exception as e:
        print(f"❌ Random Forest training failed: {e}")
    
    # Train Neural Network
    print("\n" + "="*60)
    print("STEP 3: Training Deep Neural Network")
    print("="*60)
    
    try:
        nn_model, nn_acc = trainer.train_neural_network(
            X_train_scaled, y_train_encoded,
            X_test_scaled, y_test_encoded
        )
        print(f"✅ Neural Network training completed! Accuracy: {nn_acc:.4f}")
    except Exception as e:
        print(f"❌ Neural Network training failed: {e}")
    
    # Prepare sequential data for LSTM
    print("\n" + "="*60)
    print("STEP 4: Preparing Sequential Data for LSTM")
    print("="*60)
    
    try:
        X_train_seq, y_train_seq = preprocessor.prepare_sequential_data(
            X_train_scaled, y_train_encoded, 
            window_size=config.LSTM_WINDOW_SIZE
        )
        X_test_seq, y_test_seq = preprocessor.prepare_sequential_data(
            X_test_scaled, y_test_encoded,
            window_size=config.LSTM_WINDOW_SIZE
        )
        
        print(f"   Sequential training data: {X_train_seq.shape}")
        print(f"   Sequential test data: {X_test_seq.shape}")
        
        # Train LSTM
        print("\n" + "="*60)
        print("STEP 5: Training LSTM Model")
        print("="*60)
        
        lstm_model, lstm_acc = trainer.train_lstm(
            X_train_seq, y_train_seq,
            X_test_seq, y_test_seq
        )
        print(f"✅ LSTM training completed! Accuracy: {lstm_acc:.4f}")
        
    except Exception as e:
        print(f"❌ LSTM training failed: {e}")
        lstm_acc = 0
    
    # Save all models
    trainer.save_models()
    
    # Print summary
    print("\n" + "="*60)
    print("🎉 TRAINING COMPLETE!")
    print("="*60)
    print("\n📈 Model Performance Summary:")
    print(f"   Random Forest Accuracy:  {rf_acc:.4f} ({rf_acc*100:.2f}%)")
    print(f"   Neural Network Accuracy: {nn_acc:.4f} ({nn_acc*100:.2f}%)")
    print(f"   LSTM Accuracy:           {lstm_acc:.4f} ({lstm_acc*100:.2f}%)")
    
    print(f"\n💾 All models saved in: {config.MODEL_DIR}")
    print("\n✅ You can now run the dashboard: python dashboard.py")
    
    return True

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train NIDS models')
    parser.add_argument('--data', type=str, help='Path to dataset file')
    parser.add_argument('--use-sample', action='store_true', 
                       help='Create and use sample dataset for testing')
    
    args = parser.parse_args()
    
    success = train_all_models(
        data_path=args.data,
        use_sample=args.use_sample
    )
    
    if not success:
        sys.exit(1)