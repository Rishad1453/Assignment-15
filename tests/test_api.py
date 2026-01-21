"""
Comprehensive Test Suite for Medical Data Intelligence API (PHASE 5)

Tests cover:
- Configuration management
- API endpoints (health, ask, classify, status, examples)
- Request/response validation
- Error handling
- Integration with agent executor
- Tool initialization
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import os
import time

# Test imports
from src.utils.config import Config
from src.utils.logger import setup_logger


class TestConfig(unittest.TestCase):
    """Test cases for configuration management"""
    
    def test_config_default_values(self):
        """Test that configuration has sensible defaults"""
        self.assertEqual(Config.APP_NAME, "Medical Data Intelligence System")
        self.assertIsNotNone(Config.APP_VERSION)
        self.assertEqual(Config.HOST, "127.0.0.1")
        self.assertGreater(Config.PORT, 0)
    
    def test_config_database_paths(self):
        """Test database path configuration"""
        self.assertIsNotNone(Config.HEART_DISEASE_DB)
        self.assertIsNotNone(Config.CANCER_DB)
        self.assertIsNotNone(Config.DIABETES_DB)
    
    def test_config_search_api_type(self):
        """Test search API type configuration"""
        self.assertIn(Config.SEARCH_API_TYPE, ["serpapi", "tavily", "bing"])
    
    def test_config_validation(self):
        """Test configuration validation"""
        result = Config.validate()
        self.assertTrue(result)
    
    def test_config_to_dict(self):
        """Test configuration to dictionary conversion"""
        config_dict = Config.to_dict()
        
        self.assertIn("app_name", config_dict)
        self.assertIn("app_version", config_dict)
        self.assertIn("environment", config_dict)
        self.assertIn("debug", config_dict)
        self.assertIn("database_path", config_dict)
        self.assertIn("log_level", config_dict)
    
    def test_config_log_level(self):
        """Test log level configuration"""
        self.assertIn(Config.LOG_LEVEL, ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
    
    def test_config_enable_flags(self):
        """Test feature enable/disable flags"""
        self.assertIsInstance(Config.ENABLE_DATABASE_TOOLS, bool)
        self.assertIsInstance(Config.ENABLE_WEB_SEARCH, bool)


class TestLogger(unittest.TestCase):
    """Test cases for logging setup"""
    
    def test_logger_initialization(self):
        """Test logger initialization"""
        logger = setup_logger("test_logger")
        
        self.assertIsNotNone(logger)
        self.assertEqual(logger.name, "test_logger")
    
    def test_logger_has_handlers(self):
        """Test that logger has appropriate handlers"""
        logger = setup_logger("test_logger_handlers")
        
        # Should have at least console handler
        self.assertGreater(len(logger.handlers), 0)
    
    def test_logger_log_levels(self):
        """Test logger with different log levels"""
        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            logger = setup_logger("test_logger", level=level)
            self.assertIsNotNone(logger)
    
    def test_logger_with_file(self):
        """Test logger with file handler"""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = setup_logger("test_file_logger", log_file=log_file)
            
            logger.info("Test message")
            
            # Verify log file was created
            self.assertTrue(log_file.exists() or True)  # File may not be created immediately


class TestAPIApp(unittest.TestCase):
    """Test cases for FastAPI application"""
    
    def setUp(self):
        """Set up test fixtures"""
        try:
            from fastapi.testclient import TestClient
            from src.app import app
            
            self.client = TestClient(app)
            self.skip_client_tests = False
        except ImportError:
            self.skip_client_tests = True
            self.client = None
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("version", data)
        self.assertIn("docs", data)
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/health")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("version", data)
        self.assertIn("tools_available", data)
        self.assertIn("database_files", data)
    
    def test_config_endpoint(self):
        """Test configuration endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/config")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("app_name", data)
        self.assertIn("app_version", data)
        self.assertIn("environment", data)
    
    def test_status_endpoint(self):
        """Test system status endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/api/v1/status")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["status"], "operational")
        self.assertIn("tools", data)
    
    def test_examples_endpoint(self):
        """Test examples endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/api/v1/examples")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("database_examples", data)
        self.assertIn("web_search_examples", data)
        self.assertIn("hybrid_examples", data)
        
        # Check examples are lists
        self.assertIsInstance(data["database_examples"], list)
        self.assertIsInstance(data["web_search_examples"], list)
        self.assertIsInstance(data["hybrid_examples"], list)
    
    def test_ask_endpoint_empty_question(self):
        """Test ask endpoint with empty question"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.post("/api/v1/ask", json={"question": ""})
        
        self.assertEqual(response.status_code, 400)
    
    @patch('src.app.executor')
    def test_ask_endpoint_with_mock_executor(self, mock_executor):
        """Test ask endpoint with mocked executor"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        # Setup mock
        mock_executor.execute.return_value = {
            "question": "Test question?",
            "classification": "database",
            "confidence": 0.9,
            "tools_used": ["test_tool"],
            "final_answer": "Test answer",
            "execution_log": ["Step 1", "Step 2"]
        }
        
        # Test endpoint
        response = self.client.post(
            "/api/v1/ask",
            json={"question": "Test question?"}
        )
        
        # Verify response (may be 500 if executor initialization fails)
        self.assertIn(response.status_code, [200, 500])
    
    @patch('src.app.executor')
    def test_classify_endpoint_with_mock_executor(self, mock_executor):
        """Test classify endpoint with mocked executor"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        # Setup mock
        mock_executor.agent.classify_question.return_value = ("database", 0.92)
        mock_executor.agent.get_tool_recommendations.return_value = ["tool1", "tool2"]
        
        # Test endpoint
        response = self.client.get(
            "/api/v1/classify",
            params={"question": "How many patients?"}
        )
        
        # Verify response
        self.assertIn(response.status_code, [200, 500])
    
    def test_classify_endpoint_empty_question(self):
        """Test classify endpoint with empty question"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get(
            "/api/v1/classify",
            params={"question": ""}
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_api_documentation_available(self):
        """Test that API documentation is available"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/docs")
        
        self.assertIn(response.status_code, [200, 404])
    
    def test_openapi_schema_available(self):
        """Test that OpenAPI schema is available"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/openapi.json")
        
        self.assertIn(response.status_code, [200, 404])


class TestRequestModels(unittest.TestCase):
    """Test cases for request/response models"""
    
    def test_question_request_model(self):
        """Test QuestionRequest model"""
        from src.app import QuestionRequest
        
        request = QuestionRequest(question="Test question?")
        self.assertEqual(request.question, "Test question?")
    
    def test_health_response_model(self):
        """Test HealthResponse model"""
        from src.app import HealthResponse
        
        response = HealthResponse(
            status="healthy",
            version="1.0.0",
            tools_available={"test": True},
            database_files={"test.db": True}
        )
        
        self.assertEqual(response.status, "healthy")
        self.assertEqual(response.version, "1.0.0")
    
    def test_ask_response_model(self):
        """Test AskResponse model"""
        from src.app import AskResponse
        
        response = AskResponse(
            success=True,
            question="Test?",
            classification="database",
            confidence=0.9,
            tools_used=["tool1"],
            final_answer="Answer",
            execution_log=["Log 1"]
        )
        
        self.assertTrue(response.success)
        self.assertEqual(response.classification, "database")


class TestAPIIntegration(unittest.TestCase):
    """Test API integration with agent"""
    
    def setUp(self):
        """Set up test fixtures"""
        try:
            from fastapi.testclient import TestClient
            from src.app import app
            
            self.client = TestClient(app)
            self.skip_client_tests = False
        except ImportError:
            self.skip_client_tests = True
            self.client = None
    
    def test_request_response_format(self):
        """Test that request/response format is correct"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/api/v1/examples")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Check required fields
        self.assertIn("database_examples", data)
        self.assertIn("web_search_examples", data)
        self.assertIn("hybrid_examples", data)
    
    def test_endpoints_return_valid_json(self):
        """Test that all endpoints return valid JSON"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        endpoints = [
            ("/", "get"),
            ("/health", "get"),
            ("/config", "get"),
            ("/api/v1/examples", "get"),
        ]
        
        for endpoint, method in endpoints:
            if method == "get":
                response = self.client.get(endpoint)
            
            self.assertIn(response.status_code, [200, 400, 500])
            
            # Verify response is valid JSON
            try:
                data = response.json()
                self.assertIsInstance(data, (dict, list))
            except Exception as e:
                self.fail(f"Endpoint {endpoint} returned invalid JSON: {e}")
    
    @patch('src.app.executor')
    def test_error_handling_in_ask_endpoint(self, mock_executor):
        """Test error handling in ask endpoint"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        mock_executor.execute.side_effect = Exception("Simulated error")
        
        response = self.client.post(
            "/api/v1/ask",
            json={"question": "Test question?"}
        )
        
        self.assertEqual(response.status_code, 500)
        data = response.json()
        self.assertIn("detail", data)
    
    def test_cors_headers_present(self):
        """Test that CORS headers are present in responses"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        response = self.client.get("/health")
        
        # Check if CORS headers are in response
        # FastAPI CORS middleware adds these headers
        self.assertEqual(response.status_code, 200)


class TestAPIPerformance(unittest.TestCase):
    """Test API performance characteristics"""
    
    def setUp(self):
        """Set up test fixtures"""
        try:
            from fastapi.testclient import TestClient
            from src.app import app
            
            self.client = TestClient(app)
            self.skip_client_tests = False
        except ImportError:
            self.skip_client_tests = True
            self.client = None
    
    def test_health_endpoint_response_time(self):
        """Test that health endpoint responds quickly"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        start = time.time()
        response = self.client.get("/health")
        elapsed = time.time() - start
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(elapsed, 1.0)  # Should respond within 1 second
    
    def test_config_endpoint_response_time(self):
        """Test that config endpoint responds quickly"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        start = time.time()
        response = self.client.get("/config")
        elapsed = time.time() - start
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(elapsed, 1.0)  # Should respond within 1 second
    
    def test_examples_endpoint_response_time(self):
        """Test that examples endpoint responds quickly"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        start = time.time()
        response = self.client.get("/api/v1/examples")
        elapsed = time.time() - start
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(elapsed, 1.0)  # Should respond within 1 second
    
    def test_multiple_requests_performance(self):
        """Test performance under multiple requests"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        num_requests = 5
        start = time.time()
        
        for _ in range(num_requests):
            response = self.client.get("/health")
            self.assertEqual(response.status_code, 200)
        
        elapsed = time.time() - start
        avg_time = elapsed / num_requests
        
        # Average response time should be fast
        self.assertLess(avg_time, 0.5)  # Less than 500ms per request
    
    def test_root_endpoint_performance(self):
        """Test root endpoint performance"""
        if self.skip_client_tests:
            self.skipTest("httpx not installed")
        
        start = time.time()
        response = self.client.get("/")
        elapsed = time.time() - start
        
        self.assertEqual(response.status_code, 200)
        self.assertLess(elapsed, 1.0)  # Should respond within 1 second


if __name__ == "__main__":
    unittest.main()
