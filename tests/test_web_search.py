"""
Tests for Web Search Tool
Validates functionality of MedicalWebSearchTool
"""

import unittest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tools import MedicalWebSearchTool


class TestMedicalWebSearchTool(unittest.TestCase):
    """Test cases for MedicalWebSearchTool"""

    def setUp(self):
        """Initialize tool for each test"""
        self.tool = MedicalWebSearchTool(api_type="serpapi", api_key="test_key")

    def tearDown(self):
        """Cleanup after each test"""
        self.tool.close()

    def test_tool_initialization(self):
        """Test that tool initializes properly"""
        self.assertIsNotNone(self.tool)
        self.assertEqual(self.tool.api_type, "serpapi")
        self.assertEqual(self.tool.api_key, "test_key")

    def test_api_type_normalization(self):
        """Test that API type is normalized to lowercase"""
        tool = MedicalWebSearchTool(api_type="SERPAPI", api_key="test_key")
        self.assertEqual(tool.api_type, "serpapi")
        tool.close()

    def test_sanitize_query(self):
        """Test query sanitization"""
        result = self.tool._sanitize_query("What is diabetes?")
        self.assertNotIn("what", result.lower())
        self.assertIn("diabetes", result.lower())

    def test_sanitize_query_adds_medical_context(self):
        """Test that medical context is added to queries"""
        result = self.tool._sanitize_query("cure for fever")
        self.assertTrue("medical" in result.lower() or "cure" in result.lower())

    def test_cache_functionality(self):
        """Test that search results are cached"""
        query = "What is diabetes?"

        # First search (would normally call API)
        self.tool.search_results_cache[query] = "Cached result"

        # Second search should return cached result
        result = self.tool.search(query)
        self.assertEqual(result, "Cached result")

    def test_fallback_response(self):
        """Test fallback response when API not available"""
        tool = MedicalWebSearchTool(api_type="serpapi", api_key=None)
        result = tool._get_fallback_response("What is diabetes?")

        self.assertGreater(len(result), 0)
        self.assertIn("diabetes", result.lower())
        tool.close()

    def test_general_medical_guidance_symptom(self):
        """Test medical guidance for symptom queries"""
        guidance = self.tool._get_general_medical_guidance("What are symptoms of flu?")
        self.assertIn("symptom", guidance.lower())

    def test_general_medical_guidance_treatment(self):
        """Test medical guidance for treatment queries"""
        guidance = self.tool._get_general_medical_guidance("treatment for diabetes")
        self.assertTrue("treatment" in guidance.lower() or "consult" in guidance.lower())

    def test_general_medical_guidance_disease(self):
        """Test medical guidance for disease queries"""
        guidance = self.tool._get_general_medical_guidance("Tell me about heart disease")
        self.assertIn("disease", guidance.lower())

    def test_context_manager(self):
        """Test context manager support"""
        with MedicalWebSearchTool(api_type="serpapi", api_key="test_key") as tool:
            self.assertIsNotNone(tool)
            self.assertEqual(tool.api_key, "test_key")

    def test_close_clears_cache(self):
        """Test that close clears the cache"""
        self.tool.search_results_cache["test"] = "result"
        self.assertEqual(len(self.tool.search_results_cache), 1)

        self.tool.close()
        self.assertEqual(len(self.tool.search_results_cache), 0)

    def test_different_api_types(self):
        """Test initialization with different API types"""
        for api_type in ["serpapi", "tavily", "bing"]:
            tool = MedicalWebSearchTool(api_type=api_type, api_key="test_key")
            self.assertEqual(tool.api_type, api_type)
            tool.close()

    def test_search_returns_string(self):
        """Test that search returns a string"""
        result = self.tool.search("What is diabetes?")
        self.assertIsInstance(result, str)

    def test_search_with_empty_query(self):
        """Test search with empty query"""
        result = self.tool.search("")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    @patch('requests.get')
    def test_serpapi_search_success(self, mock_get):
        """Test successful SerpAPI search"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "organic_results": [
                {
                    "title": "Diabetes Information",
                    "snippet": "Diabetes is a chronic disease...",
                    "link": "https://example.com"
                }
            ]
        }
        mock_get.return_value = mock_response

        tool = MedicalWebSearchTool(api_type="serpapi", api_key="test_key")
        result = tool.search("What is diabetes?")

        self.assertIn("Diabetes", result)
        tool.close()

    @patch('requests.get')
    def test_serpapi_search_failure(self, mock_get):
        """Test SerpAPI search failure handling"""
        import requests
        mock_get.side_effect = requests.exceptions.RequestException("API Error")

        tool = MedicalWebSearchTool(api_type="serpapi", api_key="test_key")
        result = tool.search("What is diabetes?")

        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        tool.close()

    @patch('requests.post')
    def test_tavily_search_success(self, mock_post):
        """Test successful Tavily search"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "results": [
                {
                    "title": "Diabetes Information",
                    "content": "Diabetes is a chronic disease...",
                    "url": "https://example.com"
                }
            ]
        }
        mock_post.return_value = mock_response

        tool = MedicalWebSearchTool(api_type="tavily", api_key="test_key")
        result = tool.search("What is diabetes?")

        self.assertIn("Diabetes", result)
        tool.close()

    @patch('requests.post')
    def test_tavily_search_failure(self, mock_post):
        """Test Tavily search failure handling"""
        import requests
        mock_post.side_effect = requests.exceptions.RequestException("API Error")

        tool = MedicalWebSearchTool(api_type="tavily", api_key="test_key")
        result = tool.search("What is diabetes?")

        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        tool.close()

    @patch('requests.get')
    def test_bing_search_success(self, mock_get):
        """Test successful Bing search"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "webPages": {
                "value": [
                    {
                        "name": "Diabetes Information",
                        "snippet": "Diabetes is a chronic disease...",
                        "url": "https://example.com"
                    }
                ]
            }
        }
        mock_get.return_value = mock_response

        tool = MedicalWebSearchTool(api_type="bing", api_key="test_key")
        result = tool.search("What is diabetes?")

        self.assertIsInstance(result, str)
        tool.close()

    def test_format_search_results_empty(self):
        """Test formatting of empty search results"""
        result = self.tool._format_search_results([], "What is diabetes?")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_format_search_results_with_data(self):
        """Test formatting of search results with data"""
        results = [
            {
                "title": "Diabetes",
                "snippet": "Diabetes is a disease",
                "link": "https://example.com"
            }
        ]
        result = self.tool._format_search_results(results, "diabetes")
        self.assertIn("Diabetes", result)

    def test_format_tavily_results_empty(self):
        """Test formatting of empty Tavily results"""
        result = self.tool._format_tavily_results([], "What is diabetes?")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_format_tavily_results_with_data(self):
        """Test formatting of Tavily results with data"""
        results = [
            {
                "title": "Diabetes",
                "content": "Diabetes is a disease",
                "url": "https://example.com"
            }
        ]
        result = self.tool._format_tavily_results(results, "diabetes")
        self.assertIn("Diabetes", result)


class TestWebSearchToolIntegration(unittest.TestCase):
    """Integration tests for web search tool"""

    def test_multiple_api_types(self):
        """Test that all API types can be initialized"""
        api_types = ["serpapi", "tavily", "bing"]

        for api_type in api_types:
            tool = MedicalWebSearchTool(api_type=api_type, api_key="test_key")
            self.assertEqual(tool.api_type, api_type)
            tool.close()

    def test_tool_search_returns_consistent_format(self):
        """Test that search returns consistent format"""
        tool = MedicalWebSearchTool(api_type="serpapi", api_key="test_key")

        queries = [
            "What is diabetes?",
            "How is cancer treated?",
            "Symptoms of heart disease"
        ]

        for query in queries:
            result = tool.search(query)
            self.assertIsInstance(result, str)
            self.assertGreater(len(result), 0)

        tool.close()

    def test_cache_improves_performance(self):
        """Test that caching works"""
        tool = MedicalWebSearchTool(api_type="serpapi", api_key="test_key")

        query = "What is diabetes?"
        expected_result = "Test cached result"

        # Add to cache
        tool.search_results_cache[query] = expected_result

        # Should return cached result
        result = tool.search(query)
        self.assertEqual(result, expected_result)

        tool.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
