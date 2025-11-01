"""
Test script to verify NIDS installation and functionality
Usage: python test_system.py
"""

import sys
import os

def test_imports():
    """Test if all required packages are installed"""
    print("Testing imports...")
    
    tests = [
        ('TensorFlow', 'tensorflow'),
        ('Scikit-learn', 'sklearn'),
        ('Pandas', 'pandas'),
        ('NumPy', 'numpy'),
        ('Flask', 'flask'),
        ('Flask-SocketIO', 'flask_socketio'),
    ]
    
    failed = []
    
    for name, module in tests:
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name}")
            failed.append(name)
    
    return len(failed) == 0, failed

def test_directories():
    """Test if required directories exist"""
    print("\nTesting directories...")
    
    dirs = [
        'data',
        'data/raw',
        'data/processed',
        'models',
        'logs',
        'src'
    ]
    
    failed = []
    
    for directory in dirs:
        if os.path.exists(directory):
            print(f"  ✅ {directory}/")
        else:
            print(f"  ❌ {directory}/")
            failed.append(directory)
    
    return len(failed) == 0, failed

def test_config():
    """Test configuration file"""
    print("\nTesting configuration...")
    
    try:
        import config
        print(f"  ✅ config.py loaded")
        print(f"     - Model directory: {config.MODEL_DIR}")
        print(f"     - Data directory: {config.DATA_DIR}")
        print(f"     - Flask port: {config.FLASK_PORT}")
        return True, []
    except Exception as e:
        print(f"  ❌ Failed to load config: {e}")
        return False, [str(e)]

def test_modules():
    """Test custom modules"""
    print("\nTesting custom modules...")
    
    modules = [
        'src.preprocessing',
        'src.models',
        'src.utils'
    ]
    
    failed = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except Exception as e:
            print(f"  ❌ {module}: {e}")
            failed.append(module)
    
    return len(failed) == 0, failed

def test_sample_data():
    """Test sample data generation"""
    print("\nTesting sample data generation...")
    
    try:
        from src.utils import create_sample_csv
        filepath = create_sample_csv()
        
        if os.path.exists(filepath):
            print(f"  ✅ Sample data created: {filepath}")
            return True, []
        else:
            print(f"  ❌ Sample data file not found")
            return False, ['Sample data not created']
    except Exception as e:
        print(f"  ❌ Failed to create sample data: {e}")
        return False, [str(e)]

def test_preprocessing():
    """Test preprocessing functionality"""
    print("\nTesting preprocessing...")
    
    try:
        from src.preprocessing import NIDSPreprocessor
        import pandas as pd
        import numpy as np
        
        # Create tiny test dataset
        data = {
            'feature1': np.random.rand(100),
            'feature2': np.random.rand(100),
            'feature3': np.random.rand(100),
            'Label': np.random.choice(['BENIGN', 'Attack'], 100)
        }
        df = pd.DataFrame(data)
        
        # Test preprocessing
        preprocessor = NIDSPreprocessor()
        X, y = preprocessor.engineer_features(df)
        X_scaled, y_encoded = preprocessor.preprocess_data(X, y, fit=True)
        
        print(f"  ✅ Preprocessing works")
        print(f"     - Input shape: {df.shape}")
        print(f"     - Processed shape: {X_scaled.shape}")
        return True, []
        
    except Exception as e:
        print(f"  ❌ Preprocessing failed: {e}")
        return False, [str(e)]

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("NIDS SYSTEM TEST")
    print("="*60 + "\n")
    
    all_passed = True
    
    # Run tests
    tests = [
        ("Package Imports", test_imports),
        ("Directory Structure", test_directories),
        ("Configuration", test_config),
        ("Custom Modules", test_modules),
        ("Sample Data Generation", test_sample_data),
        ("Preprocessing", test_preprocessing)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        passed, failed_items = test_func()
        results.append((test_name, passed, failed_items))
        if not passed:
            all_passed = False
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60 + "\n")
    
    for test_name, passed, failed_items in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
        if failed_items:
            for item in failed_items:
                print(f"  - {item}")
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
        print("\n✅ System is ready to use!")
        print("\nNext steps:")
        print("1. Run: python train_models.py --use-sample")
        print("2. Run: python dashboard.py")
        print("3. Open: http://localhost:5000")
    else:
        print("❌ SOME TESTS FAILED")
        print("="*60)
        print("\nPlease fix the issues above before proceeding.")
        return False
    
    return True

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)