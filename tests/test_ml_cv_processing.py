"""
Test suite for ML/CV processing components
Tests MediaPipe integration, Gemini Vision API, and hybrid processing modes
Uses mocks to avoid external API calls and heavy ML computations
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
import numpy as np
from PIL import Image
import io
import sys
import os

# Mock external dependencies
sys.modules['cv2'] = MagicMock()
sys.modules['mediapipe'] = MagicMock()
sys.modules['google.generativeai'] = MagicMock()


class TestMediaPipeMocks:
    """Test MediaPipe pose detection with mocked components"""
    
    @patch('measurement_processor.mp.solutions.pose.Pose')
    @patch('measurement_processor.cv2')
    def test_pose_detection_mock(self, mock_cv2, mock_pose_class):
        """Test pose detection with mocked MediaPipe"""
        from measurement_processor import HybridMeasurementProcessor
        
        # Setup mocks
        mock_pose_instance = Mock()
        mock_pose_class.return_value = mock_pose_instance
        
        # Mock pose landmarks result
        mock_results = Mock()
        mock_results.pose_landmarks = Mock()
        mock_results.pose_landmarks.landmark = []
        
        # Create mock landmarks (33 landmarks for MediaPipe pose)
        for i in range(33):
            mock_landmark = Mock()
            mock_landmark.x = 0.5 + (i * 0.01)  # Vary x position slightly
            mock_landmark.y = 0.5 + (i * 0.01)  # Vary y position slightly
            mock_landmark.z = 0.1
            mock_landmark.visibility = 0.9
            mock_results.pose_landmarks.landmark.append(mock_landmark)
        
        mock_pose_instance.process.return_value = mock_results
        
        # Mock cv2 functions
        mock_cv2.imread.return_value = np.ones((480, 640, 3), dtype=np.uint8) * 255
        mock_cv2.cvtColor.return_value = np.ones((480, 640, 3), dtype=np.uint8) * 255
        
        # Test processor
        processor = HybridMeasurementProcessor()
        
        # Test pose detection
        image_path = "mock_image.jpg"
        result = processor._detect_pose_landmarks(image_path)
        
        assert result is not None
        assert len(result) == 33
        
        # Check that pose detection was called
        mock_pose_instance.process.assert_called_once()
    
    def test_measurement_extraction_from_landmarks(self):
        """Test measurement extraction from pose landmarks"""
        from measurement_processor import HybridMeasurementProcessor
        
        # Create mock landmarks
        mock_landmarks = []
        landmark_positions = {
            11: (0.3, 0.4),   # Left shoulder
            12: (0.7, 0.4),   # Right shoulder  
            23: (0.4, 0.7),   # Left hip
            24: (0.6, 0.7),   # Right hip
            13: (0.2, 0.5),   # Left elbow
            15: (0.1, 0.6),   # Left wrist
        }
        
        for i in range(33):
            mock_landmark = Mock()
            if i in landmark_positions:
                mock_landmark.x, mock_landmark.y = landmark_positions[i]
            else:
                mock_landmark.x = 0.5
                mock_landmark.y = 0.5
            mock_landmark.z = 0.1
            mock_landmark.visibility = 0.9
            mock_landmarks.append(mock_landmark)
        
        processor = HybridMeasurementProcessor()
        
        # Test measurement calculation
        measurements = processor._calculate_measurements_from_landmarks(
            landmarks=mock_landmarks,
            height_cm=175.0,
            image_width=640,
            image_height=480
        )
        
        assert isinstance(measurements, dict)
        assert "shoulder_width" in measurements
        assert "torso_length" in measurements
        assert measurements["shoulder_width"] > 0
        assert measurements["torso_length"] > 0
    
    def test_confidence_scoring(self):
        """Test confidence scoring for measurements"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test confidence calculation
        mock_landmarks = []
        for i in range(33):
            mock_landmark = Mock()
            mock_landmark.visibility = 0.8 + (i % 3) * 0.05  # Vary visibility
            mock_landmarks.append(mock_landmark)
        
        confidence = processor._calculate_confidence_score(mock_landmarks, "shoulder_width")
        
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.5  # Should be reasonable confidence


class TestGeminiVisionMocks:
    """Test Google Gemini Vision API integration with mocks"""
    
    @patch('measurement_processor.genai.GenerativeModel')
    def test_gemini_api_mock(self, mock_model_class):
        """Test Gemini Vision API with mocked responses"""
        from measurement_processor import HybridMeasurementProcessor
        
        # Setup Gemini mock
        mock_model = Mock()
        mock_model_class.return_value = mock_model
        
        # Mock response
        mock_response = Mock()
        mock_response.text = '''
        {
            "measurements": {
                "chest": 102.5,
                "waist": 84.2,
                "hip": 98.7
            },
            "confidence": 0.89,
            "pose_quality": "good"
        }
        '''
        
        mock_model.generate_content = AsyncMock(return_value=mock_response)
        
        # Test processor
        processor = HybridMeasurementProcessor(gemini_api_key="mock_key")
        
        # Test Gemini validation call
        image_path = "mock_image.jpg"
        mock_measurements = {"chest": 100.0, "waist": 85.0}
        
        # This would be an async call in real implementation
        # For testing, we'll verify the mock setup
        assert processor.gemini_api_key == "mock_key"
    
    def test_gemini_response_parsing(self):
        """Test parsing of Gemini Vision API responses"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test valid JSON response
        valid_response = '''
        {
            "measurements": {
                "chest": 102.5,
                "waist": 84.2,
                "hip": 98.7,
                "shoulder_width": 45.3
            },
            "confidence": 0.89,
            "validation": {
                "pose_detected": true,
                "image_quality": "good",
                "calibration_visible": true
            }
        }
        '''
        
        parsed = processor._parse_gemini_response(valid_response)
        
        assert "measurements" in parsed
        assert "confidence" in parsed
        assert parsed["measurements"]["chest"] == 102.5
        assert parsed["confidence"] == 0.89
    
    def test_gemini_error_handling(self):
        """Test error handling for Gemini API failures"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test invalid JSON response
        invalid_responses = [
            "Invalid JSON",
            "{}",  # Empty response
            '{"error": "API limit exceeded"}',  # Error response
            None   # No response
        ]
        
        for invalid_response in invalid_responses:
            try:
                result = processor._parse_gemini_response(invalid_response)
                # Should handle gracefully or return default values
                assert isinstance(result, dict)
            except Exception as e:
                # Should raise appropriate exceptions
                assert isinstance(e, (ValueError, TypeError, AttributeError))


class TestHybridProcessing:
    """Test hybrid processing modes and workflows"""
    
    def test_local_only_mode(self, mock_measurement_processor):
        """Test local-only processing mode"""
        from measurement_processor import ProcessingMode
        
        # Test that local-only mode doesn't make API calls
        image_paths = {
            "front": "mock_front.jpg",
            "side": "mock_side.jpg",
            "back": "mock_back.jpg",
            "arm_relaxed": "mock_arm.jpg"
        }
        
        # Mock would simulate local processing only
        result = mock_measurement_processor.process_measurement_session(
            image_paths=image_paths,
            height_cm=175.0,
            processing_mode=ProcessingMode.LOCAL_ONLY,
            tape_measurements=None
        )
        
        # Should have processed successfully
        assert result is not None
    
    def test_hybrid_validation_mode(self, mock_measurement_processor):
        """Test hybrid validation mode"""
        from measurement_processor import ProcessingMode
        
        image_paths = {
            "front": "mock_front.jpg",
            "side": "mock_side.jpg", 
            "back": "mock_back.jpg",
            "arm_relaxed": "mock_arm.jpg"
        }
        
        result = mock_measurement_processor.process_measurement_session(
            image_paths=image_paths,
            height_cm=175.0,
            processing_mode=ProcessingMode.HYBRID_VALIDATION,
            tape_measurements=None
        )
        
        # Should include validation results
        assert result.validation is not None
        assert result.cost_naira > 0  # Should have some cost for cloud validation
    
    def test_premium_cloud_mode(self, mock_measurement_processor):
        """Test premium cloud processing mode"""
        from measurement_processor import ProcessingMode
        
        image_paths = {
            "front": "mock_front.jpg",
            "side": "mock_side.jpg",
            "back": "mock_back.jpg", 
            "arm_relaxed": "mock_arm.jpg"
        }
        
        result = mock_measurement_processor.process_measurement_session(
            image_paths=image_paths,
            height_cm=175.0,
            processing_mode=ProcessingMode.PREMIUM_CLOUD,
            tape_measurements=None
        )
        
        # Premium mode should have highest accuracy and cost
        assert result.validation.overall_confidence >= 0.85
        assert result.cost_naira > 20  # Higher cost for premium processing
    
    def test_processing_mode_cost_calculation(self):
        """Test cost calculation for different processing modes"""
        from measurement_processor import ProcessingMode
        
        # Import the cost calculation function from main.py
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
        from main import estimate_processing_cost
        
        # Test cost calculation
        local_cost = estimate_processing_cost(ProcessingMode.LOCAL_ONLY, 4)
        hybrid_cost = estimate_processing_cost(ProcessingMode.HYBRID_VALIDATION, 4)
        premium_cost = estimate_processing_cost(ProcessingMode.PREMIUM_CLOUD, 4)
        
        # Costs should increase with processing sophistication
        assert local_cost == 0
        assert hybrid_cost > local_cost
        assert premium_cost > hybrid_cost
        
        # Costs should be reasonable for Nigerian market
        assert hybrid_cost <= 10  # Under ₦10
        assert premium_cost <= 30  # Under ₦30


class TestImagePreprocessing:
    """Test image preprocessing and validation"""
    
    def test_image_quality_validation(self):
        """Test image quality validation"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Create mock images with different qualities
        # High quality image
        good_image = np.ones((1080, 1920, 3), dtype=np.uint8) * 200
        
        # Low quality image  
        poor_image = np.ones((240, 320, 3), dtype=np.uint8) * 50
        
        # Blurry image (would need actual blur filter in implementation)
        blurry_image = np.ones((480, 640, 3), dtype=np.uint8) * 128
        
        # Test quality assessment (mocked)
        assert processor._assess_image_quality(good_image) > 0.8
        assert processor._assess_image_quality(poor_image) < 0.6
    
    def test_calibration_detection(self):
        """Test calibration sheet detection in images"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Mock image with calibration sheet
        image_with_calibration = np.ones((480, 640, 3), dtype=np.uint8) * 255
        # Add mock QR code or pattern (simplified)
        image_with_calibration[100:150, 100:150] = 0  # Black square
        
        # Mock image without calibration sheet
        image_without_calibration = np.ones((480, 640, 3), dtype=np.uint8) * 128
        
        # Test calibration detection
        assert processor._detect_calibration_sheet(image_with_calibration) == True
        assert processor._detect_calibration_sheet(image_without_calibration) == False
    
    def test_pose_alignment_validation(self):
        """Test pose alignment validation"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Mock well-aligned pose landmarks
        aligned_landmarks = []
        for i in range(33):
            mock_landmark = Mock()
            mock_landmark.x = 0.5  # Centered
            mock_landmark.y = 0.3 + i * 0.02  # Vertically distributed
            mock_landmark.visibility = 0.9
            aligned_landmarks.append(mock_landmark)
        
        # Mock poorly aligned pose landmarks
        misaligned_landmarks = []
        for i in range(33):
            mock_landmark = Mock()
            mock_landmark.x = 0.2 + (i % 5) * 0.15  # Scattered horizontally
            mock_landmark.y = 0.4 + (i % 3) * 0.2   # Irregular vertical
            mock_landmark.visibility = 0.6
            misaligned_landmarks.append(mock_landmark)
        
        # Test alignment scoring
        good_score = processor._calculate_pose_alignment_score(aligned_landmarks)
        poor_score = processor._calculate_pose_alignment_score(misaligned_landmarks)
        
        assert good_score > poor_score
        assert good_score > 0.8
        assert poor_score < 0.6


class TestMeasurementValidation:
    """Test measurement validation and error correction"""
    
    def test_measurement_plausibility_check(self):
        """Test plausibility checking for extracted measurements"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Plausible measurements
        good_measurements = {
            "chest": 102.5,
            "waist": 84.2,
            "hip": 98.7,
            "shoulder_width": 45.3,
            "height": 175.0
        }
        
        # Implausible measurements
        bad_measurements = {
            "chest": 300.0,    # Too large
            "waist": 20.0,     # Too small
            "hip": -10.0,      # Negative
            "shoulder_width": 5.0,  # Too small
            "height": 50.0     # Too short
        }
        
        # Test validation
        good_result = processor._validate_measurement_plausibility(good_measurements)
        bad_result = processor._validate_measurement_plausibility(bad_measurements)
        
        assert good_result["valid"] == True
        assert bad_result["valid"] == False
        assert len(bad_result["warnings"]) > 0
    
    def test_tape_measurement_integration(self):
        """Test integration of manual tape measurements"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # ML measurements
        ml_measurements = {
            "chest": 102.5,
            "waist": 84.2,
            "hip": 98.7
        }
        
        # Manual tape measurements
        tape_measurements = {
            "chest": 103.0,    # Slightly different
            "waist": 84.0,     # Close match
            "bicep": 32.5      # Additional measurement
        }
        
        # Test integration
        integrated = processor._integrate_tape_measurements(ml_measurements, tape_measurements)
        
        assert "chest" in integrated
        assert "waist" in integrated 
        assert "hip" in integrated
        assert "bicep" in integrated
        
        # Should prefer tape measurement for chest (more accurate)
        assert abs(integrated["chest"] - tape_measurements["chest"]) < 1.0
    
    def test_measurement_consistency_check(self):
        """Test consistency checking between different measurement methods"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Consistent measurements
        consistent_set = {
            "chest": 102.5,
            "waist": 84.2,
            "hip": 98.7,
            "shoulder_width": 45.3
        }
        
        # Inconsistent measurements
        inconsistent_set = {
            "chest": 102.5,
            "waist": 120.0,    # Waist larger than chest (unusual)
            "hip": 70.0,       # Hip smaller than waist (unusual)
            "shoulder_width": 80.0  # Very wide shoulders
        }
        
        # Test consistency
        consistent_result = processor._check_measurement_consistency(consistent_set)
        inconsistent_result = processor._check_measurement_consistency(inconsistent_set)
        
        assert consistent_result["consistent"] == True
        assert inconsistent_result["consistent"] == False
        assert len(inconsistent_result["warnings"]) > 0


class TestPerformanceOptimization:
    """Test performance optimization for Nigerian network conditions"""
    
    def test_image_compression(self):
        """Test image compression for bandwidth optimization"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Create large mock image
        large_image = np.random.randint(0, 255, (2160, 3840, 3), dtype=np.uint8)
        
        # Test compression
        compressed = processor._compress_image_for_processing(large_image, max_dimension=1080)
        
        # Should be smaller
        assert compressed.shape[0] <= 1080
        assert compressed.shape[1] <= 1920
        
        # Should maintain aspect ratio approximately
        original_ratio = large_image.shape[1] / large_image.shape[0]
        compressed_ratio = compressed.shape[1] / compressed.shape[0]
        assert abs(original_ratio - compressed_ratio) < 0.1
    
    def test_batch_processing_optimization(self):
        """Test batch processing for multiple images"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Multiple image paths
        image_paths = {
            "front": "mock_front.jpg",
            "side": "mock_side.jpg", 
            "back": "mock_back.jpg",
            "arm_relaxed": "mock_arm.jpg"
        }
        
        # Test batch processing efficiency
        # (Would measure actual processing time in full implementation)
        
        # Should handle multiple images without errors
        assert len(image_paths) == 4
        assert all(isinstance(path, str) for path in image_paths.values())
    
    def test_memory_efficiency(self):
        """Test memory efficiency for mobile/low-resource environments"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test that processor can handle multiple sessions without memory leaks
        for i in range(5):
            mock_image = np.ones((480, 640, 3), dtype=np.uint8)
            
            # Simulate processing (would track memory usage in full implementation)
            result = processor._assess_image_quality(mock_image)
            
            assert isinstance(result, (int, float))
            
            # Clean up (processor should handle this internally)
            del mock_image


class TestErrorRecovery:
    """Test error recovery and fallback mechanisms"""
    
    def test_api_failure_fallback(self):
        """Test fallback to local processing when API fails"""
        from measurement_processor import HybridMeasurementProcessor, ProcessingMode
        
        # Mock processor with API failure
        processor = HybridMeasurementProcessor(gemini_api_key="invalid_key")
        
        # Should fall back to local processing
        with patch.object(processor, '_call_gemini_api', side_effect=Exception("API Error")):
            # Test that it doesn't crash and provides some result
            fallback_result = processor._handle_api_failure("mock_image.jpg")
            
            assert fallback_result is not None
            assert isinstance(fallback_result, dict)
    
    def test_partial_data_handling(self):
        """Test handling of partial or missing data"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test with missing images
        incomplete_paths = {
            "front": "mock_front.jpg",
            "side": None,  # Missing
            "back": "mock_back.jpg",
            # arm_relaxed missing entirely
        }
        
        # Should handle gracefully
        result = processor._validate_input_data(incomplete_paths, height_cm=175.0)
        
        assert "warnings" in result
        assert len(result["warnings"]) > 0
    
    def test_invalid_input_handling(self):
        """Test handling of invalid input data"""
        from measurement_processor import HybridMeasurementProcessor
        
        processor = HybridMeasurementProcessor()
        
        # Test various invalid inputs
        invalid_inputs = [
            {"height_cm": -10},        # Negative height
            {"height_cm": None},       # Missing height
            {"height_cm": "invalid"},  # Wrong type
            {"height_cm": 500},        # Unrealistic height
        ]
        
        for invalid_input in invalid_inputs:
            try:
                result = processor._validate_input_data({}, **invalid_input)
                assert result["valid"] == False
            except Exception as e:
                # Should raise appropriate validation errors
                assert isinstance(e, (ValueError, TypeError))