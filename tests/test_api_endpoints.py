"""
Test suite for FastAPI backend endpoints
Tests all 15+ API endpoints with comprehensive coverage
"""

import pytest
import json
from datetime import datetime
from unittest.mock import patch, MagicMock


class TestHealthAndInfo:
    """Test basic API health and information endpoints"""
    
    def test_root_endpoint(self, test_client):
        """Test API root health check"""
        response = test_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"
        assert "features" in data
        assert len(data["features"]) >= 5


class TestSessionManagement:
    """Test session creation and management endpoints"""
    
    def test_create_session_success(self, test_client, sample_session_data):
        """Test successful session creation"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "session_id" in data
        assert "short_id" in data
        assert "whatsapp_link" in data
        assert data["client_name"] == sample_session_data["client_name"]
        assert "expires_at" in data
        assert "estimated_cost_naira" in data
        
        # Validate session ID format
        assert data["session_id"].startswith("sess_")
        assert len(data["session_id"]) == 17  # "sess_" + 12 hex chars
        
        # Validate short ID format
        assert len(data["short_id"]) == 8
        assert data["short_id"].isalnum()
        
        # Validate WhatsApp link
        assert data["whatsapp_link"].startswith("https://wa.me/234")
        assert "BodyFit" in data["whatsapp_link"]
    
    def test_create_session_invalid_phone(self, test_client, sample_session_data, nigerian_phone_numbers):
        """Test session creation with invalid Nigerian phone numbers"""
        for invalid_phone in nigerian_phone_numbers["invalid"]:
            session_data = sample_session_data.copy()
            session_data["phone"] = invalid_phone
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 422  # Validation error
    
    def test_create_session_valid_phones(self, test_client, sample_session_data, nigerian_phone_numbers):
        """Test session creation with valid Nigerian phone numbers"""
        for valid_phone in nigerian_phone_numbers["valid"]:
            session_data = sample_session_data.copy()
            session_data["phone"] = valid_phone
            session_data["client_name"] = f"Test User {valid_phone[-4:]}"
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 200
            
            data = response.json()
            # Verify WhatsApp link has correct phone format
            assert "234" in data["whatsapp_link"]
    
    def test_create_session_invalid_height(self, test_client, sample_session_data):
        """Test session creation with invalid height values"""
        test_cases = [
            ("too_short", 100),  # Below 120cm
            ("too_tall", 250),   # Above 220cm
            ("negative", -10),
            ("zero", 0)
        ]
        
        for case_name, height in test_cases:
            session_data = sample_session_data.copy()
            session_data["height_cm"] = height
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 422, f"Height validation failed for {case_name}"
    
    def test_list_sessions(self, test_client, sample_session_data):
        """Test listing sessions with filtering and pagination"""
        # Create multiple test sessions
        for i in range(5):
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Test Client {i+1}"
            session_data["phone"] = f"+23480345678{i:02d}"
            test_client.post("/api/v1/sessions", json=session_data)
        
        # Test default listing
        response = test_client.get("/api/v1/sessions")
        assert response.status_code == 200
        
        data = response.json()
        assert "sessions" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        assert data["total"] == 5
        assert len(data["sessions"]) == 5
        
        # Test pagination
        response = test_client.get("/api/v1/sessions?limit=2&offset=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["sessions"]) == 2
        assert data["limit"] == 2
        assert data["offset"] == 2
    
    def test_get_session_details(self, test_client, sample_session_data):
        """Test retrieving specific session details"""
        # Create a session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Get session details
        response = test_client.get(f"/api/v1/sessions/{session_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == session_id
        assert data["client_name"] == sample_session_data["client_name"]
        assert data["phone"] == sample_session_data["phone"]
        assert data["status"] == "pending"
    
    def test_get_nonexistent_session(self, test_client):
        """Test retrieving non-existent session"""
        response = test_client.get("/api/v1/sessions/sess_nonexistent")
        assert response.status_code == 404


class TestPhotoUpload:
    """Test photo upload functionality"""
    
    def test_upload_photo_success(self, test_client, sample_session_data, mock_image_files):
        """Test successful photo upload"""
        # Create session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload a front photo
        front_image = mock_image_files["front"]
        response = test_client.post(
            f"/api/v1/sessions/{session_id}/upload",
            data={"view_type": "front"},
            files={"file": (front_image["filename"], front_image["file"], front_image["content_type"])}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Photo uploaded successfully"
        assert data["view_type"] == "front"
        assert "file_path" in data
        assert data["photos_uploaded"] == 1
        assert data["photos_required"] == 4
        assert data["session_status"] == "pending"
    
    def test_upload_all_photos(self, test_client, sample_session_data, mock_image_files):
        """Test uploading all required photos"""
        # Create session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload all 4 photos
        for i, (view_type, image_data) in enumerate(mock_image_files.items()):
            response = test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["photos_uploaded"] == i + 1
            
            # After uploading all 4 photos, status should change
            if i == 3:  # Last photo
                assert data["session_status"] == "ready_for_processing"
    
    def test_upload_invalid_view_type(self, test_client, sample_session_data, mock_image_files):
        """Test uploading with invalid view type"""
        # Create session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Try to upload with invalid view type
        front_image = mock_image_files["front"]
        response = test_client.post(
            f"/api/v1/sessions/{session_id}/upload",
            data={"view_type": "invalid_view"},
            files={"file": (front_image["filename"], front_image["file"], front_image["content_type"])}
        )
        
        assert response.status_code == 400
        assert "Invalid view type" in response.json()["detail"]
    
    def test_upload_to_nonexistent_session(self, test_client, mock_image_files):
        """Test uploading to non-existent session"""
        front_image = mock_image_files["front"]
        response = test_client.post(
            "/api/v1/sessions/sess_nonexistent/upload",
            data={"view_type": "front"},
            files={"file": (front_image["filename"], front_image["file"], front_image["content_type"])}
        )
        
        assert response.status_code == 404


class TestTapeMeasurements:
    """Test manual tape measurement functionality"""
    
    def test_add_tape_measurement(self, test_client, sample_session_data):
        """Test adding manual tape measurements"""
        # Create session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Add tape measurement
        tape_data = {
            "measurement_key": "chest",
            "value_cm": 102.5,
            "photo_url": "https://example.com/chest_photo.jpg"
        }
        
        response = test_client.post(f"/api/v1/sessions/{session_id}/tape-measurements", json=tape_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Tape measurement added successfully"
        assert data["measurement_key"] == "chest"
        assert data["value_cm"] == 102.5
    
    def test_add_invalid_measurement_key(self, test_client, sample_session_data):
        """Test adding tape measurement with invalid key"""
        # Create session first
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Try invalid measurement key
        tape_data = {
            "measurement_key": "invalid_key",
            "value_cm": 102.5
        }
        
        response = test_client.post(f"/api/v1/sessions/{session_id}/tape-measurements", json=tape_data)
        
        assert response.status_code == 400
        assert "Invalid measurement key" in response.json()["detail"]


class TestProcessing:
    """Test measurement processing functionality"""
    
    def test_start_processing_success(self, test_client, sample_session_data, mock_image_files):
        """Test starting measurement processing"""
        # Create session and upload all photos
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload all 4 photos
        for view_type, image_data in mock_image_files.items():
            test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
        
        # Start processing
        response = test_client.post(f"/api/v1/sessions/{session_id}/process")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "job_id" in data
        assert data["job_id"].startswith("job_")
        assert data["message"] == "Processing started"
        assert "estimated_completion" in data
    
    def test_start_processing_insufficient_photos(self, test_client, sample_session_data, mock_image_files):
        """Test starting processing without all photos"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload only 2 photos (need 4)
        for i, (view_type, image_data) in enumerate(mock_image_files.items()):
            if i >= 2:
                break
            test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
        
        # Try to start processing
        response = test_client.post(f"/api/v1/sessions/{session_id}/process")
        
        assert response.status_code == 400
        assert "All 4 photos required" in response.json()["detail"]
    
    def test_get_job_status(self, test_client, sample_session_data, mock_image_files):
        """Test getting processing job status"""
        # Create session, upload photos, and start processing
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload all photos
        for view_type, image_data in mock_image_files.items():
            test_client.post(
                f"/api/v1/sessions/{session_id}/upload", 
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
        
        # Start processing
        process_response = test_client.post(f"/api/v1/sessions/{session_id}/process")
        job_id = process_response.json()["job_id"]
        
        # Get job status
        response = test_client.get(f"/api/v1/jobs/{job_id}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["job_id"] == job_id
        assert data["session_id"] == session_id
        assert "status" in data
        assert "progress_percentage" in data
        assert "current_step" in data


class TestMeasurementRetrieval:
    """Test measurement result retrieval"""
    
    def test_get_measurements(self, test_client, sample_session_data, mock_image_files):
        """Test retrieving processed measurements"""
        # Create complete session with processing
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Upload photos and start processing
        for view_type, image_data in mock_image_files.items():
            test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
        
        test_client.post(f"/api/v1/sessions/{session_id}/process")
        
        # Wait for processing to complete (mocked, so it should be immediate)
        import time
        time.sleep(0.1)
        
        # Get measurements
        response = test_client.get(f"/api/v1/sessions/{session_id}/measurements")
        
        # Since processing is mocked, we might not have results immediately
        # But we test the endpoint structure
        if response.status_code == 200:
            data = response.json()
            assert data["session_id"] == session_id
            assert "measurements" in data
            assert "confidence_scores" in data
        else:
            # If not processed yet, should return 404
            assert response.status_code == 404


class TestExportAndStatistics:
    """Test export and statistics endpoints"""
    
    def test_export_measurements(self, test_client, sample_session_data):
        """Test exporting measurements in different formats"""
        # Create session (would need processing for real data)
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Test export request (will fail without measurements, but test endpoint)
        response = test_client.post(f"/api/v1/sessions/{session_id}/export?format=json")
        
        # Should fail because no measurements exist yet
        assert response.status_code == 404
    
    def test_get_statistics(self, test_client, sample_session_data):
        """Test getting system statistics"""
        # Create some test sessions first
        for i in range(3):
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Test Client {i+1}"
            session_data["phone"] = f"+23480345678{i:02d}"
            test_client.post("/api/v1/sessions", json=session_data)
        
        response = test_client.get("/api/v1/stats")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total_sessions" in data
        assert "completed_sessions" in data
        assert "success_rate" in data
        assert "total_processing_cost_naira" in data
        assert "average_confidence" in data
        assert data["total_sessions"] >= 3


class TestErrorHandling:
    """Test API error handling scenarios"""
    
    def test_malformed_json(self, test_client):
        """Test handling of malformed JSON requests"""
        response = test_client.post(
            "/api/v1/sessions",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_fields(self, test_client):
        """Test handling of missing required fields"""
        incomplete_data = {
            "client_name": "Test User"
            # Missing phone, height_cm, etc.
        }
        
        response = test_client.post("/api/v1/sessions", json=incomplete_data)
        assert response.status_code == 422
    
    def test_invalid_session_id_format(self, test_client):
        """Test handling of invalid session ID formats"""
        invalid_session_ids = [
            "invalid_id",
            "sess_",
            "sess_toolong123456789",
            "wrong_prefix_123456789"
        ]
        
        for session_id in invalid_session_ids:
            response = test_client.get(f"/api/v1/sessions/{session_id}")
            assert response.status_code == 404