"""
NIDS - AI-Based Network Intrusion Detection System
"""

__version__ = '1.0.0'
__author__ = 'Your Name'

from .preprocessing import NIDSPreprocessor
from .models import NIDSModelTrainer
from .utils import setup_logging, load_config

__all__ = ['NIDSPreprocessor', 'NIDSModelTrainer', 'setup_logging', 'load_config']