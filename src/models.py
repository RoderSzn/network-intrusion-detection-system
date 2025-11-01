"""
NIDS - Machine Learning Models Module
Implements various ML/DL models for intrusion detection
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import json
import os
import config

class NIDSModelTrainer:
    """
    Train and evaluate multiple models for network intrusion detection
    """
    
    def __init__(self):
        self.models = {}
        self.history = {}
        self.metrics = {}
        
    def build_neural_network(self, input_dim, num_classes):
        """
        Build a deep neural network for classification
        """
        model = models.Sequential([
            layers.Dense(256, activation='relu', input_dim=input_dim),
            layers.Dropout(0.3),
            layers.BatchNormalization(),
            
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.BatchNormalization(),
            
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.2),
            
            layers.Dense(32, activation='relu'),
            
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def build_lstm_model(self, window_size, num_features, num_classes):
        """
        Build LSTM model for sequential traffic pattern detection
        """
        model = models.Sequential([
            layers.LSTM(128, return_sequences=True, 
                       input_shape=(window_size, num_features)),
            layers.Dropout(0.3),
            
            layers.LSTM(64, return_sequences=True),
            layers.Dropout(0.3),
            
            layers.LSTM(32),
            layers.Dropout(0.2),
            
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.2),
            
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_random_forest(self, X_train, y_train, X_test, y_test):
        """
        Train Random Forest classifier
        """
        print("\n" + "="*60)
        print("Training Random Forest Classifier")
        print("="*60)
        
        rf_model = RandomForestClassifier(
            n_estimators=config.RF_N_ESTIMATORS,
            max_depth=config.RF_MAX_DEPTH,
            random_state=config.RANDOM_STATE,
            n_jobs=config.RF_N_JOBS,
            verbose=1
        )
        
        rf_model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = rf_model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nRandom Forest Accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Store metrics
        self.metrics['random_forest'] = {
            'accuracy': float(accuracy),
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }
        
        self.models['random_forest'] = rf_model
        return rf_model, accuracy
    
    def train_neural_network(self, X_train, y_train, X_test, y_test, 
                            epochs=None, batch_size=None):
        """
        Train Deep Neural Network
        """
        print("\n" + "="*60)
        print("Training Deep Neural Network")
        print("="*60)
        
        epochs = epochs or config.NN_EPOCHS
        batch_size = batch_size or config.NN_BATCH_SIZE
        
        num_classes = len(np.unique(y_train))
        model = self.build_neural_network(X_train.shape[1], num_classes)
        
        print(f"\nModel Architecture:")
        model.summary()
        
        # Callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        )
        
        # Train
        print(f"\nTraining for {epochs} epochs with batch size {batch_size}...")
        history = model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Evaluate
        test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
        print(f"\nNeural Network Test Accuracy: {test_accuracy:.4f}")
        print(f"Neural Network Test Loss: {test_loss:.4f}")
        
        # Store metrics
        self.metrics['neural_network'] = {
            'accuracy': float(test_accuracy),
            'loss': float(test_loss)
        }
        
        self.models['neural_network'] = model
        self.history['neural_network'] = history.history
        
        return model, test_accuracy
    
    def train_lstm(self, X_train_seq, y_train_seq, X_test_seq, y_test_seq,
                   epochs=None, batch_size=None):
        """
        Train LSTM model on sequential data
        """
        print("\n" + "="*60)
        print("Training LSTM Model")
        print("="*60)
        
        epochs = epochs or config.LSTM_EPOCHS
        batch_size = batch_size or config.LSTM_BATCH_SIZE
        
        num_classes = len(np.unique(y_train_seq))
        window_size = X_train_seq.shape[1]
        num_features = X_train_seq.shape[2]
        
        model = self.build_lstm_model(window_size, num_features, num_classes)
        
        print(f"\nModel Architecture:")
        model.summary()
        
        # Callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=7,
            min_lr=1e-7,
            verbose=1
        )
        
        # Train
        print(f"\nTraining for {epochs} epochs with batch size {batch_size}...")
        history = model.fit(
            X_train_seq, y_train_seq,
            validation_data=(X_test_seq, y_test_seq),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Evaluate
        test_loss, test_accuracy = model.evaluate(X_test_seq, y_test_seq, verbose=0)
        print(f"\nLSTM Test Accuracy: {test_accuracy:.4f}")
        print(f"LSTM Test Loss: {test_loss:.4f}")
        
        # Store metrics
        self.metrics['lstm'] = {
            'accuracy': float(test_accuracy),
            'loss': float(test_loss)
        }
        
        self.models['lstm'] = model
        self.history['lstm'] = history.history
        
        return model, test_accuracy
    
    def _convert_to_serializable(self, obj):
        """
        Convert numpy/tensorflow types to JSON-serializable Python types
        """
        import numpy as np
        
        if isinstance(obj, dict):
            return {key: self._convert_to_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_serializable(item) for item in obj]
        elif isinstance(obj, (np.integer, np.int32, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float32, np.float64)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj
    
    def save_models(self):
        """Save all trained models"""
        print("\n" + "="*60)
        print("Saving Models")
        print("="*60)
        
        # Save Keras models
        for name, model in self.models.items():
            if isinstance(model, keras.Model):
                filepath = os.path.join(config.MODEL_DIR, f'{name}_model.h5')
                model.save(filepath)
                print(f"✓ Saved {name} model to {filepath}")
        
        # Save sklearn models
        if 'random_forest' in self.models:
            filepath = os.path.join(config.MODEL_DIR, 'random_forest_model.pkl')
            with open(filepath, 'wb') as f:
                pickle.dump(self.models['random_forest'], f)
            print(f"✓ Saved Random Forest model to {filepath}")
        
        # Save training history (convert numpy types to Python types)
        if self.history:
            filepath = os.path.join(config.MODEL_DIR, 'training_history.json')
            serializable_history = self._convert_to_serializable(self.history)
            with open(filepath, 'w') as f:
                json.dump(serializable_history, f, indent=4)
            print(f"✓ Saved training history to {filepath}")
        
        # Save metrics (convert numpy types to Python types)
        if self.metrics:
            filepath = os.path.join(config.MODEL_DIR, 'model_metrics.json')
            serializable_metrics = self._convert_to_serializable(self.metrics)
            with open(filepath, 'w') as f:
                json.dump(serializable_metrics, f, indent=4)
            print(f"✓ Saved model metrics to {filepath}")
    
    def load_models(self):
        """Load saved models"""
        print("\n" + "="*60)
        print("Loading Models")
        print("="*60)
        
        # Load Keras models
        for model_name in ['neural_network', 'lstm']:
            filepath = os.path.join(config.MODEL_DIR, f'{model_name}_model.h5')
            if os.path.exists(filepath):
                self.models[model_name] = keras.models.load_model(filepath)
                print(f"✓ Loaded {model_name} model from {filepath}")
        
        # Load sklearn models
        filepath = os.path.join(config.MODEL_DIR, 'random_forest_model.pkl')
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                self.models['random_forest'] = pickle.load(f)
            print(f"✓ Loaded Random Forest model from {filepath}")
        
        return len(self.models) > 0