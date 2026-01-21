"""
Medical Web Search Tool
Provides natural language interface to search for general medical knowledge.
Uses web search APIs to find information about symptoms, treatments, definitions, etc.
"""

import logging
import requests
from typing import List, Dict, Any
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class MedicalWebSearchTool:
    """
    Tool for searching medical knowledge from the web.
    Supports queries about definitions, symptoms, treatments, and general medical info.
    """

    def __init__(self, api_type: str = "serpapi", api_key: str = None):
        """
        Initialize MedicalWebSearchTool.

        Args:
            api_type: Type of search API to use ("serpapi", "tavily", or "bing")
            api_key: API key for the selected service
        """
        self.api_type = api_type.lower()
        self.api_key = api_key
        self.search_results_cache = {}

        if not self.api_key:
            self._load_api_key()

        self._validate_api_configuration()

    def _load_api_key(self) -> None:
        """Load API key from environment variables."""
        import os
        from dotenv import load_dotenv

        load_dotenv()

        if self.api_type == "serpapi":
            self.api_key = os.getenv("SERPAPI_KEY") or os.getenv("SEARCH_API_KEY")
        elif self.api_type == "tavily":
            self.api_key = os.getenv("TAVILY_API_KEY") or os.getenv("SEARCH_API_KEY")
        elif self.api_type == "bing":
            self.api_key = os.getenv("BING_SEARCH_KEY") or os.getenv("SEARCH_API_KEY")

        if not self.api_key:
            logger.warning(f"No API key found for {self.api_type}. Search functionality may be limited.")

    def _validate_api_configuration(self) -> None:
        """Validate that API is properly configured."""
        if not self.api_key:
            logger.warning(f"MedicalWebSearchTool initialized without API key for {self.api_type}")

    def search(self, query: str) -> str:
        """
        Search for medical information.

        Args:
            query: Medical query or question

        Returns:
            Natural language response with search results
        """
        logger.info(f"Searching for medical information: {query}")

        # Check cache first
        if query in self.search_results_cache:
            logger.debug(f"Returning cached result for: {query}")
            return self.search_results_cache[query]

        # Sanitize query for medical search
        sanitized_query = self._sanitize_query(query)

        # Perform search based on API type
        if self.api_type == "serpapi":
            result = self._search_serpapi(sanitized_query)
        elif self.api_type == "tavily":
            result = self._search_tavily(sanitized_query)
        elif self.api_type == "bing":
            result = self._search_bing(sanitized_query)
        else:
            result = self._get_fallback_response(query)

        # Cache result
        self.search_results_cache[query] = result

        return result

    def _sanitize_query(self, query: str) -> str:
        """
        Sanitize and enhance query for medical search.

        Args:
            query: Original query

        Returns:
            Enhanced query
        """
        # Remove common question words
        question_words = ["what", "which", "how", "why", "when", "where", "is", "are"]
        words = query.lower().split()
        words = [w for w in words if w not in question_words]

        # Add medical context if not present
        medical_terms = ["disease", "condition", "treatment", "symptom", "cause", "cure"]
        has_medical_context = any(term in query.lower() for term in medical_terms)

        sanitized = " ".join(words).strip()

        if not has_medical_context and sanitized:
            sanitized = f"{sanitized} medical"

        return sanitized if sanitized else query

    def _search_serpapi(self, query: str) -> str:
        """
        Search using SerpAPI.

        Args:
            query: Search query

        Returns:
            Formatted search results
        """
        if not self.api_key:
            return self._get_fallback_response(query)

        try:
            params = {
                "q": query,
                "api_key": self.api_key,
                "num": 5,
                "engine": "google"
            }

            response = requests.get("https://serpapi.com/search", params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            results = data.get("organic_results", [])

            return self._format_search_results(results, query)

        except requests.exceptions.RequestException as e:
            logger.error(f"SerpAPI search failed: {e}")
            return self._get_fallback_response(query)

    def _search_tavily(self, query: str) -> str:
        """
        Search using Tavily API.

        Args:
            query: Search query

        Returns:
            Formatted search results
        """
        if not self.api_key:
            return self._get_fallback_response(query)

        try:
            headers = {"Content-Type": "application/json"}
            payload = {
                "api_key": self.api_key,
                "query": query,
                "max_results": 5,
                "include_answer": True
            }

            response = requests.post(
                "https://api.tavily.com/search",
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = data.get("results", [])

            return self._format_tavily_results(results, query)

        except requests.exceptions.RequestException as e:
            logger.error(f"Tavily search failed: {e}")
            return self._get_fallback_response(query)

    def _search_bing(self, query: str) -> str:
        """
        Search using Bing Search API.

        Args:
            query: Search query

        Returns:
            Formatted search results
        """
        if not self.api_key:
            return self._get_fallback_response(query)

        try:
            headers = {"Ocp-Apim-Subscription-Key": self.api_key}
            params = {
                "q": query,
                "count": 5,
                "mkt": "en-US"
            }

            response = requests.get(
                "https://api.bing.microsoft.com/v7.0/search",
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data = response.json()
            results = data.get("webPages", {}).get("value", [])

            return self._format_search_results(results, query)

        except requests.exceptions.RequestException as e:
            logger.error(f"Bing search failed: {e}")
            return self._get_fallback_response(query)

    def _format_search_results(self, results: List[Dict[str, Any]], query: str) -> str:
        """
        Format search results into natural language response.

        Args:
            results: List of search results
            query: Original query

        Returns:
            Formatted response
        """
        if not results:
            return self._get_fallback_response(query)

        response = f"Based on web search for '{query}':\n\n"

        for i, result in enumerate(results[:5], 1):
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            url = result.get("link", "") or result.get("url", "")

            if title or snippet:
                response += f"{i}. {title}\n"
                if snippet:
                    response += f"   {snippet}\n"
                if url:
                    response += f"   Source: {url}\n"
                response += "\n"

        return response.strip() if response.strip() != f"Based on web search for '{query}':\n\n" else self._get_fallback_response(query)

    def _format_tavily_results(self, results: List[Dict[str, Any]], query: str) -> str:
        """
        Format Tavily search results into natural language response.

        Args:
            results: List of Tavily search results
            query: Original query

        Returns:
            Formatted response
        """
        if not results:
            return self._get_fallback_response(query)

        response = f"Based on web search for '{query}':\n\n"

        for i, result in enumerate(results[:5], 1):
            title = result.get("title", "")
            content = result.get("content", "")
            url = result.get("url", "")

            if title or content:
                response += f"{i}. {title}\n"
                if content:
                    response += f"   {content}\n"
                if url:
                    response += f"   Source: {url}\n"
                response += "\n"

        return response.strip() if response.strip() != f"Based on web search for '{query}':\n\n" else self._get_fallback_response(query)

    def _get_fallback_response(self, query: str) -> str:
        """
        Provide fallback response when API is not available.

        Args:
            query: Original query

        Returns:
            Fallback response
        """
        logger.warning(f"Using fallback response for query: {query}")

        # Provide helpful guidance
        response = f"I can search for information about '{query}' using web search APIs. "
        response += "To enable web search functionality, please configure one of the following:\n"
        response += "  - SerpAPI (SERPAPI_KEY environment variable)\n"
        response += "  - Tavily API (TAVILY_API_KEY environment variable)\n"
        response += "  - Bing Search (BING_SEARCH_KEY environment variable)\n\n"

        # Provide general medical guidance based on keywords
        response += self._get_general_medical_guidance(query)

        return response

    def _get_general_medical_guidance(self, query: str) -> str:
        """
        Provide general medical guidance based on query keywords.

        Args:
            query: Search query

        Returns:
            General guidance
        """
        query_lower = query.lower()

        guidance_map = {
            "symptom": "For any concerning symptoms, consult a healthcare professional for proper diagnosis.",
            "treatment": "Treatment options should be discussed with a qualified healthcare provider.",
            "disease": "For detailed information about any disease, consult medical resources or healthcare providers.",
            "cure": "Cures depend on the specific condition. Always consult with a healthcare professional.",
            "cause": "Various factors can contribute to medical conditions. A healthcare provider can help identify the cause.",
            "prevent": "Prevention strategies vary by condition. Consult healthcare resources for specific advice.",
        }

        for keyword, guidance in guidance_map.items():
            if keyword in query_lower:
                return guidance

        return "For medical information and advice, please consult with a qualified healthcare professional."

    def close(self) -> None:
        """Close and cleanup resources."""
        self.search_results_cache.clear()
        logger.info("MedicalWebSearchTool closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
