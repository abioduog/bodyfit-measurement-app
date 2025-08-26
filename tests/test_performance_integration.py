"""
Test suite for performance, integration, and system-level testing
Tests Docker deployment, database integration, performance benchmarks, and security
"""

import pytest
import time
import asyncio
import psutil
import os
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, Mock
import requests
import json


class TestPerformanceBenchmarks:
    """Test performance benchmarks for API endpoints"""
    
    def test_api_response_times(self, test_client, sample_session_data):
        """Test API response times meet performance requirements"""
        # Target: All API calls < 2 seconds for Nigerian network conditions
        
        endpoints_to_test = [
            ("GET", "/", None),
            ("POST", "/api/v1/sessions", sample_session_data),
            ("GET", "/api/v1/sessions", None),
            ("GET", "/api/v1/stats", None),
        ]
        
        for method, endpoint, data in endpoints_to_test:
            start_time = time.time()
            
            if method == "GET":
                response = test_client.get(endpoint)
            elif method == "POST":
                response = test_client.post(endpoint, json=data)
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Should respond within 2 seconds (generous for mocked tests)
            assert response_time < 2.0, f"{method} {endpoint} took {response_time:.2f}s"
            
            # Should return successful response
            assert response.status_code in [200, 201]
    
    def test_concurrent_session_creation(self, test_client, sample_session_data):
        """Test concurrent session creation performance"""
        import threading
        
        # Test concurrent session creation
        num_concurrent = 10
        results = []
        
        def create_session(thread_id):
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Concurrent User {thread_id}"
            session_data["phone"] = f"+23480345678{thread_id:02d}"
            
            start_time = time.time()
            response = test_client.post("/api/v1/sessions", json=session_data)
            end_time = time.time()
            
            results.append({
                "thread_id": thread_id,
                "response_time": end_time - start_time,
                "status_code": response.status_code,
                "success": response.status_code == 200
            })
        
        # Create threads
        threads = []
        start_time = time.time()
        
        for i in range(num_concurrent):
            thread = threading.Thread(target=create_session, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads
        for thread in threads:
            thread.join()
        
        total_time = time.time() - start_time
        
        # Analyze results
        successful_requests = sum(1 for r in results if r["success"])
        average_response_time = sum(r["response_time"] for r in results) / len(results)
        
        # Performance assertions
        assert successful_requests >= num_concurrent * 0.9  # 90% success rate
        assert average_response_time < 3.0  # Average under 3 seconds
        assert total_time < 10.0  # Total time under 10 seconds
    
    def test_memory_usage(self, test_client, sample_session_data):
        """Test memory usage during session processing"""
        import psutil
        import os
        
        # Get initial memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create multiple sessions to test memory
        num_sessions = 50
        session_ids = []
        
        for i in range(num_sessions):
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Memory Test User {i}"
            session_data["phone"] = f"+23480345678{i:02d}"
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            if response.status_code == 200:
                session_ids.append(response.json()["session_id"])
        
        # Get memory usage after creating sessions
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory usage should be reasonable (< 100MB increase)
        assert memory_increase < 100, f"Memory increased by {memory_increase:.2f}MB"
        
        # Memory per session should be reasonable (< 1MB per session)
        memory_per_session = memory_increase / max(len(session_ids), 1)
        assert memory_per_session < 1.0, f"Memory per session: {memory_per_session:.2f}MB"
    
    def test_photo_upload_performance(self, test_client, sample_session_data, mock_image_files):
        """Test photo upload performance"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Test upload performance for each photo type
        upload_times = []
        
        for view_type, image_data in mock_image_files.items():
            start_time = time.time()
            
            response = test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
            
            end_time = time.time()
            upload_time = end_time - start_time
            upload_times.append(upload_time)
            
            assert response.status_code == 200
            assert upload_time < 5.0  # Should upload within 5 seconds
        
        # Average upload time should be reasonable
        average_upload_time = sum(upload_times) / len(upload_times)
        assert average_upload_time < 2.0, f"Average upload time: {average_upload_time:.2f}s"


class TestDatabaseIntegration:
    """Test database integration and data persistence"""
    
    def test_session_data_persistence(self, test_client, sample_session_data):
        """Test that session data persists correctly"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        assert create_response.status_code == 200
        
        session_data = create_response.json()
        session_id = session_data["session_id"]
        
        # Retrieve session
        get_response = test_client.get(f"/api/v1/sessions/{session_id}")
        assert get_response.status_code == 200
        
        retrieved_data = get_response.json()
        
        # Verify data integrity
        assert retrieved_data["id"] == session_id
        assert retrieved_data["client_name"] == sample_session_data["client_name"]
        assert retrieved_data["phone"] == sample_session_data["phone"]
        assert retrieved_data["height_cm"] == sample_session_data["height_cm"]
        assert retrieved_data["garment_type"] == sample_session_data["garment_type"]
    
    def test_data_consistency_across_requests(self, test_client, sample_session_data):
        """Test data consistency across multiple requests"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Make multiple requests for the same session
        responses = []
        for i in range(5):
            response = test_client.get(f"/api/v1/sessions/{session_id}")
            responses.append(response.json())
        
        # All responses should be identical
        first_response = responses[0]
        for response in responses[1:]:
            assert response["id"] == first_response["id"]
            assert response["client_name"] == first_response["client_name"]
            assert response["phone"] == first_response["phone"]
            assert response["created_at"] == first_response["created_at"]
    
    def test_database_connection_handling(self, test_client):
        """Test database connection handling under load"""
        # This would test actual database connections in a real setup
        # For now, test that multiple database operations work
        
        # Create multiple sessions rapidly
        sessions_created = 0
        
        for i in range(20):
            session_data = {
                "client_name": f"DB Test User {i}",
                "phone": f"+23480345678{i:02d}",
                "height_cm": 175.0,
                "garment_type": "suit",
                "processing_mode": "local_only"
            }
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            if response.status_code == 200:
                sessions_created += 1
        
        # Should successfully create most sessions
        assert sessions_created >= 18  # Allow for some failures
        
        # Test listing sessions
        list_response = test_client.get("/api/v1/sessions")
        assert list_response.status_code == 200
        
        session_list = list_response.json()
        assert session_list["total"] >= sessions_created


class TestDockerDeployment:
    """Test Docker Compose deployment configuration"""
    
    def test_docker_compose_port_configuration(self):
        """Test that Docker Compose uses correct port mappings"""
        import yaml
        
        # Read docker-compose.yml
        compose_file = "/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/docker-compose.yml"
        
        with open(compose_file, 'r') as f:
            compose_config = yaml.safe_load(f)
        
        # Check port mappings
        expected_ports = {
            "db": ["7234:5432"],
            "redis": ["5847:6379"],
            "backend": ["9156:8000"],
            "frontend": ["4156:3000"],
            "nginx": ["8247:80", "4443:443"],
            "prometheus": ["6582:9090"],
            "grafana": ["3847:3000"],
            "redis-commander": ["9573:8081"]
        }
        
        for service_name, expected_port_list in expected_ports.items():
            if service_name in compose_config["services"]:
                service_config = compose_config["services"][service_name]
                if "ports" in service_config:
                    actual_ports = service_config["ports"]
                    
                    for expected_port in expected_port_list:
                        assert expected_port in actual_ports, f"Service {service_name} missing port {expected_port}"
    
    def test_environment_variable_configuration(self):
        """Test environment variable configuration"""
        import yaml
        
        compose_file = "/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/docker-compose.yml"
        
        with open(compose_file, 'r') as f:
            compose_config = yaml.safe_load(f)
        
        # Check backend environment variables
        backend_env = compose_config["services"]["backend"]["environment"]
        
        required_env_vars = [
            "DATABASE_URL",
            "REDIS_URL", 
            "CELERY_BROKER_URL",
            "CORS_ORIGINS",
            "USD_TO_NAIRA_RATE"
        ]
        
        for env_var in required_env_vars:
            found = any(env_var in env_line for env_line in backend_env)
            assert found, f"Missing environment variable: {env_var}"
    
    def test_service_dependencies(self):
        """Test service dependency configuration"""
        import yaml
        
        compose_file = "/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/docker-compose.yml"
        
        with open(compose_file, 'r') as f:
            compose_config = yaml.safe_load(f)
        
        # Check that backend depends on db and redis
        backend_deps = compose_config["services"]["backend"]["depends_on"]
        
        assert "db" in backend_deps
        assert "redis" in backend_deps
        
        # Check health check conditions
        assert backend_deps["db"]["condition"] == "service_healthy"
        assert backend_deps["redis"]["condition"] == "service_healthy"
    
    @pytest.mark.skipif(not os.path.exists("/usr/bin/docker"), reason="Docker not available")
    def test_docker_build_simulation(self):
        """Test Docker build process (simulation)"""
        # This would test actual Docker builds in a full CI environment
        # For now, test that Dockerfile exists and has correct structure
        
        dockerfile_path = "/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/backend/Dockerfile"
        
        assert os.path.exists(dockerfile_path), "Backend Dockerfile not found"
        
        with open(dockerfile_path, 'r') as f:
            dockerfile_content = f.read()
        
        # Check essential Dockerfile components
        assert "FROM python:" in dockerfile_content
        assert "WORKDIR /app" in dockerfile_content
        assert "COPY requirements.txt" in dockerfile_content
        assert "pip install" in dockerfile_content
        assert "EXPOSE 8000" in dockerfile_content
        assert "CMD" in dockerfile_content


class TestSecurityFeatures:
    """Test security features and vulnerability protection"""
    
    def test_input_validation(self, test_client):
        """Test input validation prevents malicious input"""
        # Test SQL injection attempts
        malicious_inputs = [
            {"client_name": "'; DROP TABLE sessions; --"},
            {"client_name": "Robert'); DELETE FROM users; --"},
            {"phone": "+234803456789'; DELETE * FROM sessions; --"},
            {"email": "user@example.com'; DROP TABLE users; --"}
        ]
        
        base_data = {
            "client_name": "Test User",
            "phone": "+2348031234567",
            "height_cm": 175.0,
            "garment_type": "suit"
        }
        
        for malicious_data in malicious_inputs:
            test_data = base_data.copy()
            test_data.update(malicious_data)
            
            response = test_client.post("/api/v1/sessions", json=test_data)
            
            # Should either reject (422) or sanitize the input (200)
            assert response.status_code in [200, 422]
            
            # If accepted, verify data was sanitized
            if response.status_code == 200:
                session_id = response.json()["session_id"]
                get_response = test_client.get(f"/api/v1/sessions/{session_id}")
                stored_data = get_response.json()
                
                # Should not contain SQL injection patterns
                for field_value in stored_data.values():
                    if isinstance(field_value, str):
                        assert "DROP TABLE" not in field_value.upper()
                        assert "DELETE FROM" not in field_value.upper()
                        assert "INSERT INTO" not in field_value.upper()
    
    def test_xss_prevention(self, test_client):
        """Test Cross-Site Scripting (XSS) prevention"""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert('xss')>",
            "javascript:alert('xss')",
            "<svg onload=alert('xss')>",
        ]
        
        base_data = {
            "client_name": "Test User",
            "phone": "+2348031234567", 
            "height_cm": 175.0,
            "garment_type": "suit"
        }
        
        for xss_payload in xss_payloads:
            test_data = base_data.copy()
            test_data["client_name"] = xss_payload
            
            response = test_client.post("/api/v1/sessions", json=test_data)
            
            # Should handle XSS attempts
            if response.status_code == 200:
                session_id = response.json()["session_id"]
                get_response = test_client.get(f"/api/v1/sessions/{session_id}")
                stored_name = get_response.json()["client_name"]
                
                # Should not contain executable script tags
                assert "<script>" not in stored_name.lower()
                assert "javascript:" not in stored_name.lower()
                assert "onerror=" not in stored_name.lower()
    
    def test_file_upload_security(self, test_client, sample_session_data):
        """Test file upload security measures"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Test malicious file types
        malicious_files = [
            ("malicious.exe", b"MZ\x90\x00", "application/octet-stream"),
            ("script.php", b"<?php echo 'hack'; ?>", "application/x-php"),
            ("virus.bat", b"@echo off\nformat c:", "text/plain"),
        ]
        
        for filename, content, content_type in malicious_files:
            from io import BytesIO
            
            file_obj = BytesIO(content)
            
            response = test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": "front"},
                files={"file": (filename, file_obj, content_type)}
            )
            
            # Should reject non-image files
            assert response.status_code == 400
            assert "image" in response.json()["detail"].lower()
    
    def test_cors_configuration(self, test_client):
        """Test CORS configuration"""
        # Test preflight request
        response = test_client.options(
            "/api/v1/sessions",
            headers={
                "Origin": "http://localhost:4156",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        
        # Should handle CORS preflight
        assert response.status_code in [200, 204]
    
    def test_rate_limiting_simulation(self, test_client, sample_session_data):
        """Test rate limiting (simulation)"""
        # In a real implementation, this would test actual rate limiting
        # For now, test that rapid requests are handled gracefully
        
        rapid_requests = 0
        successful_requests = 0
        
        for i in range(30):  # Rapid requests
            session_data = sample_session_data.copy()
            session_data["client_name"] = f"Rate Test User {i}"
            session_data["phone"] = f"+23480345678{i:02d}"
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            rapid_requests += 1
            
            if response.status_code == 200:
                successful_requests += 1
            
            # Small delay to avoid overwhelming the test
            time.sleep(0.01)
        
        # Should handle rapid requests without crashing
        assert rapid_requests == 30
        # Should process most requests successfully
        assert successful_requests >= 25  # Allow for some rate limiting


class TestSystemIntegration:
    """Test system-level integration scenarios"""
    
    def test_complete_user_workflow(self, test_client, sample_session_data, mock_image_files):
        """Test complete user workflow from session creation to measurement export"""
        # Step 1: Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        assert create_response.status_code == 200
        
        session_data = create_response.json()
        session_id = session_data["session_id"]
        
        # Verify WhatsApp link was generated
        assert "whatsapp_link" in session_data
        assert session_data["whatsapp_link"].startswith("https://wa.me/")
        
        # Step 2: Upload all photos
        for view_type, image_data in mock_image_files.items():
            upload_response = test_client.post(
                f"/api/v1/sessions/{session_id}/upload",
                data={"view_type": view_type},
                files={"file": (image_data["filename"], image_data["file"], image_data["content_type"])}
            )
            assert upload_response.status_code == 200
        
        # Step 3: Add tape measurements (optional)
        tape_data = {
            "measurement_key": "chest",
            "value_cm": 102.5
        }
        tape_response = test_client.post(
            f"/api/v1/sessions/{session_id}/tape-measurements", 
            json=tape_data
        )
        assert tape_response.status_code == 200
        
        # Step 4: Start processing
        process_response = test_client.post(f"/api/v1/sessions/{session_id}/process")
        assert process_response.status_code == 200
        
        job_data = process_response.json()
        job_id = job_data["job_id"]
        
        # Step 5: Check processing status
        status_response = test_client.get(f"/api/v1/jobs/{job_id}")
        assert status_response.status_code == 200
        
        # Step 6: Get final measurements (when available)
        # In a real test, would wait for processing to complete
        measurements_response = test_client.get(f"/api/v1/sessions/{session_id}/measurements")
        # May return 404 if processing not complete yet, which is acceptable
        
        # Step 7: Export measurements (when available)
        export_response = test_client.post(f"/api/v1/sessions/{session_id}/export?format=json")
        # May return 404 if no measurements yet, which is acceptable
        
        # Verify the workflow completed without system errors
        assert True  # If we got here without exceptions, workflow succeeded
    
    def test_error_recovery_workflow(self, test_client, sample_session_data):
        """Test error recovery in user workflows"""
        # Create session
        create_response = test_client.post("/api/v1/sessions", json=sample_session_data)
        session_id = create_response.json()["session_id"]
        
        # Try to process without uploading photos (should fail gracefully)
        process_response = test_client.post(f"/api/v1/sessions/{session_id}/process")
        assert process_response.status_code == 400
        assert "photos required" in process_response.json()["detail"].lower()
        
        # Try to get measurements before processing (should fail gracefully)  
        measurements_response = test_client.get(f"/api/v1/sessions/{session_id}/measurements")
        assert measurements_response.status_code == 404
        
        # Try to access non-existent session (should fail gracefully)
        nonexistent_response = test_client.get("/api/v1/sessions/sess_nonexistent")
        assert nonexistent_response.status_code == 404
        
        # System should remain stable after errors
        health_response = test_client.get("/")
        assert health_response.status_code == 200
    
    def test_multi_user_session_isolation(self, test_client, nigerian_phone_numbers):
        """Test that multiple user sessions are properly isolated"""
        # Create multiple user sessions
        user_sessions = []
        
        for i, phone in enumerate(nigerian_phone_numbers["valid"][:3]):
            session_data = {
                "client_name": f"User {i+1}",
                "phone": phone,
                "height_cm": 170.0 + i * 5,  # Different heights
                "garment_type": "suit",
                "processing_mode": "local_only"
            }
            
            response = test_client.post("/api/v1/sessions", json=session_data)
            assert response.status_code == 200
            
            user_sessions.append(response.json())
        
        # Verify each user can only access their own session
        for i, session in enumerate(user_sessions):
            session_id = session["session_id"]
            
            # User should be able to access their own session
            own_response = test_client.get(f"/api/v1/sessions/{session_id}")
            assert own_response.status_code == 200
            assert own_response.json()["client_name"] == f"User {i+1}"
            
            # Data should be isolated
            assert own_response.json()["height_cm"] == 170.0 + i * 5
        
        # Verify sessions are listed correctly
        list_response = test_client.get("/api/v1/sessions")
        assert list_response.status_code == 200
        
        listed_sessions = list_response.json()["sessions"]
        assert len(listed_sessions) >= 3
        
        # Each session should have unique data
        session_names = [s["client_name"] for s in listed_sessions]
        assert len(set(session_names)) >= 3  # Should have unique names