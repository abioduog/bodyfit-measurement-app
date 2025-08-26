"""
Pytest configuration and fixtures for BodyFit Measurement App Testing
"""

import pytest
import sys
import os
from unittest.mock import Mock, AsyncMock, MagicMock
from fastapi.testclient import TestClient
from typing import Dict, Any

# Add backend directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Mock external dependencies before importing main modules
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()
sys.modules['google.generativeai'] = MagicMock()

@pytest.fixture
def mock_measurement_processor():
    """Mock HybridMeasurementProcessor for testing"""
    from measurement_processor import MeasurementResult, ValidationResult
    
    mock_processor = Mock()
    
    # Mock measurement result
    mock_result = MeasurementResult(
        measurements={
            'chest': 102.5,
            'waist': 84.2,
            'hip': 98.7,
            'shoulder_width': 45.3,
            'arm_length': 63.8,
            'inseam': 76.2
        },
        confidence_scores={
            'chest': 0.89,
            'waist': 0.91,
            'hip': 0.87,
            'shoulder_width': 0.85,
            'arm_length': 0.82,
            'inseam': 0.88
        },
        validation=ValidationResult(
            pose_detected=True,
            calibration_found=True,
            image_quality_good=True,
            lighting_adequate=True,
            pose_alignment_score=0.92,
            overall_confidence=0.88,
            warnings=[]
        ),
        processing_mode="hybrid_validation",
        cost_naira=8.25
    )
    
    mock_processor.process_measurement_session = AsyncMock(return_value=mock_result)
    
    return mock_processor

@pytest.fixture
def test_client(mock_measurement_processor):
    """FastAPI test client with mocked dependencies"""
    # Import after mocking external dependencies
    from main import app
    
    # Replace the processor with our mock
    app.state.processor = mock_measurement_processor
    
    # Create test client
    client = TestClient(app)
    return client

@pytest.fixture
def sample_session_data():
    """Sample session creation data"""
    return {
        "client_name": "Adebayo Johnson",
        "phone": "+2348034567890",
        "email": "adebayo@example.com",
        "location": "Lagos, Nigeria", 
        "height_cm": 175.5,
        "garment_type": "suit",
        "processing_mode": "hybrid_validation",
        "units": "cm"
    }

@pytest.fixture
def nigerian_phone_numbers():
    """Various Nigerian phone number formats for testing"""
    return {
        "valid": [
            "+2348034567890",  # MTN
            "+2347012345678",  # Airtel
            "+2349087654321",  # Glo
            "+2348123456789",  # 9mobile
        ],
        "invalid": [
            "+234803456789",   # Too short
            "+23480345678901", # Too long
            "+2345034567890",  # Invalid prefix
            "08034567890",     # No country code
            "+234903456789",   # Invalid network code
        ]
    }

@pytest.fixture
def mock_image_files():
    """Mock image files for testing"""
    from io import BytesIO
    from PIL import Image
    
    # Create sample images
    images = {}
    for view_type in ['front', 'side', 'back', 'arm_relaxed']:
        # Create a simple RGB image
        img = Image.new('RGB', (640, 480), color='white')
        img_buffer = BytesIO()
        img.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        
        images[view_type] = {
            'file': img_buffer,
            'filename': f'{view_type}_photo.jpg',
            'content_type': 'image/jpeg'
        }
    
    return images

@pytest.fixture
def mock_gemini_api():
    """Mock Google Gemini API responses"""
    return {
        "measurement_extraction": {
            "chest": 102.5,
            "waist": 84.2,
            "confidence": 0.89
        },
        "validation": {
            "pose_detected": True,
            "image_quality": "good",
            "confidence": 0.92
        }
    }

@pytest.fixture(autouse=True)
def clean_test_data():
    """Clean up test data before and after each test"""
    # Import main module after mocking
    import main
    
    # Clear in-memory databases before test
    main.sessions_db.clear()
    main.processing_jobs.clear()
    main.users_db.clear()
    
    yield
    
    # Clear after test as well
    main.sessions_db.clear() 
    main.processing_jobs.clear()
    main.users_db.clear()

@pytest.fixture
def nigerian_market_config():
    """Nigerian market specific configuration"""
    return {
        "currency": "NGN",
        "country_code": "234",
        "timezone": "Africa/Lagos",
        "networks": {
            "mtn": ["803", "806", "813", "816", "703", "706", "903", "906"],
            "airtel": ["701", "708", "802", "808", "812", "901", "902"],
            "glo": ["805", "807", "815", "811", "905"],
            "9mobile": ["809", "817", "818", "908", "909"]
        },
        "business_hours": {
            "start": "08:00",
            "end": "18:00",
            "timezone": "Africa/Lagos"
        }
    }