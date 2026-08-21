"""
Configuration file for Adaptive Traffic Control System
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your_secret_key_here_change_in_production')
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # API Configuration
    TOMTOM_API_KEY = os.environ.get('TOMTOM_API_KEY', 'ZURiylAkLmnaq1iPEQ7blI2VVtg3aeEh')
    
    # Database Configuration (for future use)
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///traffic.db')
    
    # Cache Configuration
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    
    # Traffic System Configuration
    TRAFFIC_UPDATE_INTERVAL = 30  # seconds
    EMERGENCY_DETECTION_INTERVAL = 120  # seconds
    MAX_HISTORY_RECORDS = 100
    
    # AI Configuration
    AI_CONFIDENCE_THRESHOLD = 0.8
    PREDICTION_HORIZON_HOURS = 2
    
    # Performance Configuration
    MAX_CONCURRENT_REQUESTS = 100
    REQUEST_TIMEOUT = 10  # seconds
    
    # Security Configuration
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
