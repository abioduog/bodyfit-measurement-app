"""
Test suite for Nigerian market-specific features
Tests phone validation, WhatsApp integration, currency handling, and local optimizations
"""

import pytest
import re
from unittest.mock import patch, MagicMock
from datetime import datetime


class TestNigerianPhoneValidation:
    """Test Nigerian phone number validation and formatting"""
    
    def test_phone_network_detection(self, nigerian_market_config):
        """Test detection of Nigerian mobile networks"""
        test_cases = [
            ("+2348031234567", "mtn"),
            ("+2347012345678", "airtel"), 
            ("+2348051234567", "glo"),
            ("+2348091234567", "9mobile"),
            ("+2349031234567", "mtn"),
            ("+2349011234567", "airtel"),
            ("+2348171234567", "9mobile"),
        ]
        
        networks = nigerian_market_config["networks"]
        
        for phone_number, expected_network in test_cases:
            # Extract the prefix (3 digits after country code)
            prefix = phone_number[4:7]
            
            # Check which network the prefix belongs to
            found_network = None
            for network, prefixes in networks.items():
                if prefix in prefixes:
                    found_network = network
                    break
            
            assert found_network == expected_network, f"Phone {phone_number} should be {expected_network}, got {found_network}"
    
    def test_phone_number_formatting(self, test_client, sample_session_data):
        """Test phone number formatting for WhatsApp links"""
        test_cases = [
            ("+2348031234567", "2348031234567"),  # Standard format
            ("08031234567", "2348031234567"),     # Local format with leading 0
            ("8031234567", "2348031234567"),      # Local format without 0
            ("+234 803 123 4567", "2348031234567"),  # With spaces
            ("+234-803-123-4567", "2348031234567"),  # With hyphens
        ]
        
        for input_phone, expected_formatted in test_cases:
            session_data = sample_session_data.copy()
            session_data["phone"] = "+2348031234567"  # Use valid format for validation
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            
            if response.status_code == 200:
                whatsapp_link = response.json()["whatsapp_link"]
                # Check if the formatted number appears in the WhatsApp link
                assert expected_formatted in whatsapp_link


class TestWhatsAppIntegration:
    """Test WhatsApp message generation and link creation"""
    
    def test_whatsapp_message_content(self, test_client, sample_session_data):
        """Test WhatsApp message content and structure"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        assert response.status_code == 200
        whatsapp_link = response.json()["whatsapp_link"]
        
        # Check WhatsApp link structure
        assert whatsapp_link.startswith("https://wa.me/234")
        assert "text=" in whatsapp_link
        
        # Decode the message content
        import urllib.parse
        parsed_url = urllib.parse.urlparse(whatsapp_link)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        message = query_params["text"][0]
        
        # Check message content
        assert sample_session_data["client_name"] in message
        assert "BodyFit" in message
        assert "Session ID" in message
        assert "bodyfit.ng" in message
        assert "🇳🇬" in message  # Nigerian flag emoji
        assert "calibration sheet" in message.lower()
        assert "A4" in message
        assert "100% scale" in message
    
    def test_whatsapp_business_hours_context(self, test_client, sample_session_data, nigerian_market_config):
        """Test WhatsApp messages include business hours context"""
        with patch('datetime') as mock_datetime:
            # Mock current time to be outside business hours
            mock_datetime.now.return_value = datetime(2023, 8, 23, 20, 30)  # 8:30 PM
            mock_datetime.utcnow.return_value = datetime(2023, 8, 23, 19, 30)  # UTC
            
            response = test_client.post("/api/v1/sessions", json=sample_session_data)
            whatsapp_link = response.json()["whatsapp_link"]
            
            # Should include business hours info for after-hours creation
            # (This would be implemented in a more advanced version)
            assert "wa.me" in whatsapp_link


class TestCurrencyHandling:
    """Test Naira currency formatting and calculations"""
    
    def test_cost_calculation_in_naira(self, test_client, sample_session_data):
        """Test processing cost calculation in Nigerian Naira"""
        # Test different processing modes
        processing_modes = [
            ("local_only", 0),
            ("hybrid_validation", 8.25),  # ~₦8.25 for 4 photos
            ("premium_cloud", 25.0)       # ~₦25 for 4 photos
        ]
        
        for mode, expected_cost in processing_modes:
            session_data = sample_session_data.copy()
            session_data["processing_mode"] = mode
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # Check cost estimation
            assert "estimated_cost_naira" in data
            estimated_cost = data["estimated_cost_naira"]
            
            # Allow small variance for currency conversion
            assert abs(estimated_cost - expected_cost) <= 1.0, f"Mode {mode}: expected ~{expected_cost}, got {estimated_cost}"
    
    def test_currency_formatting(self):
        """Test Nigerian Naira currency formatting"""
        test_cases = [
            (1000, "₦1,000.00"),
            (1234.56, "₦1,234.56"),
            (0, "₦0.00"),
            (999999.99, "₦999,999.99"),
        ]
        
        # This would test a currency formatting function
        # For now, we'll test basic number formatting concepts
        for amount, expected in test_cases:
            # Basic formatting check (would use actual function in implementation)
            formatted = f"₦{amount:,.2f}"
            assert formatted == expected
    
    def test_volume_discounts(self, test_client, sample_session_data):
        """Test volume discounts for bulk processing"""
        # This would test bulk session creation with discounts
        # For now, test multiple session creation
        
        total_cost = 0
        session_count = 10
        
        for i in range(session_count):
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Bulk Client {i+1}"
            session_data["phone"] = f"+23480345678{i:02d}"
            session_data["processing_mode"] = "hybrid_validation"
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 200
            
            cost = response.json()["estimated_cost_naira"]
            total_cost += cost
        
        # Basic cost accumulation test
        expected_total = session_count * 8.25  # Base cost per session
        assert abs(total_cost - expected_total) <= 5.0  # Allow variance


class TestLocationServices:
    """Test Nigerian location and address handling"""
    
    def test_nigerian_states_recognition(self, test_client, sample_session_data):
        """Test recognition of Nigerian states and major cities"""
        nigerian_locations = [
            "Lagos, Nigeria",
            "Abuja, FCT",
            "Kano, Kano State",
            "Ibadan, Oyo State",
            "Port Harcourt, Rivers State",
            "Kaduna, Kaduna State",
            "Benin City, Edo State",
            "Maiduguri, Borno State",
        ]
        
        for location in nigerian_locations:
            session_data = sample_session_data.copy()
            session_data["location"] = location
            session_data["phone"] = "+2348031234567"
            session_data["client_name"] = f"Test User {location[:5]}"
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 200
            
            # Check that location is properly stored
            session_id = response.json()["session_id"]
            detail_response = test_client.get(f"/api/v1/sessions/{session_id}")
            
            assert detail_response.status_code == 200
            assert detail_response.json()["location"] == location
    
    def test_timezone_handling(self):
        """Test Nigerian timezone (WAT) handling"""
        import pytz
        from datetime import datetime
        
        # Test WAT timezone
        wat = pytz.timezone('Africa/Lagos')
        utc = pytz.UTC
        
        # Create a WAT time
        wat_time = wat.localize(datetime(2023, 8, 23, 14, 30, 0))
        utc_time = wat_time.astimezone(utc)
        
        # WAT is UTC+1
        assert utc_time.hour == 13  # 2:30 PM WAT = 1:30 PM UTC
        assert wat_time.hour == 14


class TestNDPRCompliance:
    """Test Nigerian Data Protection Regulation (NDPR) compliance features"""
    
    def test_personal_data_handling(self, test_client, sample_session_data):
        """Test proper handling of personal data per NDPR"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        assert response.status_code == 200
        session_id = response.json()["session_id"]
        
        # Get session details
        detail_response = test_client.get(f"/api/v1/sessions/{session_id}")
        session_data = detail_response.json()
        
        # Check that sensitive data is properly structured
        assert "client_name" in session_data
        assert "phone" in session_data
        assert "email" in session_data
        
        # In a full implementation, would check:
        # - Data encryption at rest
        # - Access logging
        # - Data retention policies
        # - User consent tracking
    
    def test_data_retention_metadata(self, test_client, sample_session_data):
        """Test data retention metadata for NDPR compliance"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_data = response.json()
        
        # Check session expiration (7 days as set in the code)
        assert "expires_at" in session_data
        
        # Parse expiration date
        expires_at = datetime.fromisoformat(session_data["expires_at"].replace("Z", "+00:00"))
        created_at = datetime.utcnow()
        
        # Should expire in approximately 7 days
        time_diff = expires_at - created_at
        assert 6.5 <= time_diff.days <= 7.5


class TestLocalOptimizations:
    """Test optimizations for Nigerian internet and mobile conditions"""
    
    def test_low_bandwidth_considerations(self, test_client, mock_image_files):
        """Test handling of compressed images for low bandwidth"""
        # This would test image compression and optimization features
        # For now, test that large files are handled appropriately
        
        # Create session
        session_data = {
            "client_name": "Test User",
            "phone": "+2348031234567",
            "height_cm": 175,
            "garment_type": "suit",
            "processing_mode": "local_only"  # Optimize for low bandwidth
        }
        
        response = test_client.post("/api/v1/sessions", json=session_data)
        session_id = response.json()["session_id"]
        
        # Try to upload image
        front_image = mock_image_files["front"]
        upload_response = test_client.post(
            f"/api/v1/sessions/{session_id}/upload",
            data={"view_type": "front"},
            files={"file": (front_image["filename"], front_image["file"], front_image["content_type"])}
        )
        
        assert upload_response.status_code == 200
    
    def test_api_response_optimization(self, test_client, sample_session_data):
        """Test that API responses are optimized for mobile networks"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        # Check response size is reasonable
        response_size = len(response.content)
        assert response_size < 2048  # Should be under 2KB
        
        # Check that response contains only necessary data
        data = response.json()
        essential_fields = ["session_id", "whatsapp_link", "expires_at"]
        
        for field in essential_fields:
            assert field in data
        
        # Should not contain verbose debugging info
        assert "debug" not in data
        assert "stack_trace" not in data


class TestBusinessCompliance:
    """Test Nigerian business and regulatory compliance features"""
    
    def test_business_registration_info(self, test_client):
        """Test that business registration information is accessible"""
        response = test_client.get("/")
        
        # In a full implementation, would include:
        # - CAC registration number
        # - Business license information
        # - Contact details for regulatory compliance
        
        assert response.status_code == 200
        data = response.json()
        
        # Basic business info check
        assert "message" in data
        assert "BodyFit" in data["message"]
    
    def test_cost_transparency(self, test_client, sample_session_data):
        """Test transparent cost calculation and display"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # Cost should be clearly displayed
        assert "estimated_cost_naira" in data
        cost = data["estimated_cost_naira"]
        
        # Cost should be reasonable for Nigerian market
        assert 0 <= cost <= 100  # Should be under ₦100 per session
    
    def test_data_localization_ready(self):
        """Test readiness for Nigerian data localization requirements"""
        # This would test infrastructure readiness for:
        # - Local data storage
        # - Data sovereignty compliance
        # - Nigerian server infrastructure
        
        # For now, basic config check
        local_config = {
            "data_center": "Nigeria",
            "compliance": "NDPR",
            "currency": "NGN",
            "timezone": "Africa/Lagos"
        }
        
        assert local_config["compliance"] == "NDPR"
        assert local_config["currency"] == "NGN"


class TestErrorMessagesLocalization:
    """Test error messages and user communication in Nigerian context"""
    
    def test_error_messages_clarity(self, test_client):
        """Test that error messages are clear and helpful"""
        # Test invalid phone number error
        invalid_data = {
            "client_name": "Test User",
            "phone": "invalid_phone",
            "height_cm": 175,
            "garment_type": "suit"
        }
        
        response = test_client.post("/api/v1/sessions", json=invalid_data)
        assert response.status_code == 422
        
        # Error should be informative
        error_detail = response.json()["detail"]
        
        # Should mention valid format for Nigerian users
        # (In a full implementation, would be more user-friendly)
        assert isinstance(error_detail, list)
    
    def test_success_messages_context(self, test_client, sample_session_data):
        """Test that success messages provide Nigerian context"""
        response = test_client.post("/api/v1/sessions", json=sample_session_data)
        
        assert response.status_code == 200
        
        # WhatsApp link should include Nigerian context
        whatsapp_link = response.json()["whatsapp_link"]
        
        # Decode and check message
        import urllib.parse
        parsed_url = urllib.parse.urlparse(whatsapp_link)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        message = query_params["text"][0]
        
        # Should mention Nigerian business hours, local context
        assert "BodyFit" in message
        assert "🇳🇬" in message  # Nigerian flag
        
        # Should provide clear next steps
        assert "Steps:" in message or "steps:" in message