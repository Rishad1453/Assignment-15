"""
Main Agent and Question Classifier for Medical Data Intelligence System

This module implements the core question classification and routing logic
that determines whether a question should be answered using database tools
(for statistical queries) or web search tools (for knowledge queries).
"""

import logging
from typing import Tuple, Literal
from abc import ABC, abstractmethod

# Configure logging
logger = logging.getLogger(__name__)


class QuestionClassifier:
    """
    Classifies medical questions to determine the appropriate tool for answering.
    
    Classification Categories:
    - "database": Questions about statistics, counts, averages, distributions
    - "web_search": Questions about definitions, symptoms, treatments, causes
    - "hybrid": Questions requiring both database data and web knowledge
    """
    
    # Keywords for database tool queries
    DATABASE_KEYWORDS = {
        # Count/statistics questions
        "how many", "count", "total", "number of", "percentage",
        "how many patients", "how much", "how often",
        # Average/aggregation questions
        "average", "mean", "median", "typical", "normal range",
        # Distribution questions
        "distribution", "breakdown", "how many have", "prevalence",
        # Statistics questions
        "statistics", "statistical", "analysis", "pattern", "trend",
        "most common", "most frequent", "least common"
    }
    
    # Keywords for web search tool queries
    WEB_SEARCH_KEYWORDS = {
        # Definition/explanation questions
        "what is", "define", "definition", "explain", "explain what",
        # Symptom questions
        "symptoms", "symptom", "signs", "presentation", "manifests",
        # Cause/risk questions
        "cause", "causes", "caused by", "risk factor", "what causes",
        # Treatment questions
        "treat", "treatment", "cure", "remedy", "therapy", "medication",
        "how to treat", "how is treated", "how do you treat",
        # Diagnosis questions
        "diagnose", "diagnosis", "diagnosed", "diagnostic",
        # Prevention questions
        "prevent", "prevention", "prevent", "avoid", "reduce risk",
        # General knowledge
        "what are", "what does", "tell me", "information about",
        "background on", "about", "overview"
    }
    
    # Keywords that indicate hybrid queries (need both sources)
    HYBRID_KEYWORDS = {
        "compare", "difference", "similar", "different",
        "more common", "less common", "how many have", "percentage have",
        "who gets", "who is affected"
    }
    
    def __init__(self):
        """Initialize the question classifier."""
        logger.info("QuestionClassifier initialized")
    
    @staticmethod
    def _normalize_question(question: str) -> str:
        """
        Normalize question for consistent processing.
        
        Args:
            question: Raw question text
            
        Returns:
            Normalized question in lowercase
        """
        return question.lower().strip()
    
    @staticmethod
    def _extract_keywords(question: str) -> list:
        """
        Extract relevant keywords from question.
        
        Args:
            question: Normalized question text
            
        Returns:
            List of keywords found in question
        """
        words = question.split()
        keywords = []
        
        # Check for multi-word phrases (2 and 3 word phrases)
        for i in range(len(words) - 1):
            # 2-word phrases
            phrase2 = f"{words[i]} {words[i + 1]}"
            keywords.append(phrase2)
            
            # 3-word phrases
            if i < len(words) - 2:
                phrase3 = f"{words[i]} {words[i + 1]} {words[i + 2]}"
                keywords.append(phrase3)
        
        # Add individual words
        keywords.extend(words)
        
        return keywords
    
    def classify(self, question: str) -> Tuple[Literal["database", "web_search", "hybrid"], float]:
        """
        Classify a medical question to determine appropriate tools.
        
        Args:
            question: Medical question to classify
            
        Returns:
            Tuple of (classification, confidence)
            - classification: "database", "web_search", or "hybrid"
            - confidence: Score from 0.0 to 1.0
        """
        normalized = self._normalize_question(question)
        keywords = self._extract_keywords(normalized)
        
        logger.debug(f"Classifying question: {question}")
        logger.debug(f"Extracted keywords: {keywords}")
        
        # Count keyword matches
        database_matches = sum(1 for kw in keywords if kw in self.DATABASE_KEYWORDS)
        web_search_matches = sum(1 for kw in keywords if kw in self.WEB_SEARCH_KEYWORDS)
        hybrid_matches = sum(1 for kw in keywords if kw in self.HYBRID_KEYWORDS)
        
        logger.debug(f"DB matches: {database_matches}, Web matches: {web_search_matches}, Hybrid: {hybrid_matches}")
        
        # Hybrid takes priority if detected
        if hybrid_matches > 0:
            total_matches = database_matches + web_search_matches + hybrid_matches
            confidence = min(1.0, (database_matches + web_search_matches) / max(1, total_matches))
            logger.info(f"Classification: hybrid (confidence: {confidence:.2f})")
            return "hybrid", confidence
        
        # Check which type has more matches
        if database_matches > web_search_matches:
            total_matches = max(1, database_matches + web_search_matches)
            confidence = database_matches / total_matches
            logger.info(f"Classification: database (confidence: {confidence:.2f})")
            return "database", confidence
        elif web_search_matches > database_matches:
            total_matches = max(1, database_matches + web_search_matches)
            confidence = web_search_matches / total_matches
            logger.info(f"Classification: web_search (confidence: {confidence:.2f})")
            return "web_search", confidence
        else:
            # Default to web_search if no clear match (safer for knowledge queries)
            logger.info("Classification: web_search (default - no clear keywords)")
            return "web_search", 0.5


class MainAgent:
    """
    Main agent for the Medical Data Intelligence System.
    
    Coordinates question classification, tool selection, and response generation.
    Serves as the primary interface for answering medical questions.
    """
    
    def __init__(self):
        """Initialize the main agent."""
        self.classifier = QuestionClassifier()
        logger.info("MainAgent initialized")
    
    def classify_question(self, question: str) -> Tuple[Literal["database", "web_search", "hybrid"], float]:
        """
        Classify a medical question.
        
        Args:
            question: Medical question to classify
            
        Returns:
            Tuple of (classification, confidence)
        """
        return self.classifier.classify(question)
    
    def get_tool_recommendations(self, classification: str) -> list:
        """
        Get recommended tools for a given question classification.
        
        Args:
            classification: Question classification ("database", "web_search", or "hybrid")
            
        Returns:
            List of recommended tool names
        """
        recommendations = {
            "database": ["heart_disease_tool", "cancer_tool", "diabetes_tool"],
            "web_search": ["web_search_tool"],
            "hybrid": ["heart_disease_tool", "cancer_tool", "diabetes_tool", "web_search_tool"]
        }
        
        tools = recommendations.get(classification, ["web_search_tool"])
        logger.debug(f"Tool recommendations for {classification}: {tools}")
        return tools
    
    def should_use_database_tools(self, classification: str) -> bool:
        """
        Check if database tools should be used.
        
        Args:
            classification: Question classification
            
        Returns:
            True if database tools should be used, False otherwise
        """
        return classification in ["database", "hybrid"]
    
    def should_use_web_search(self, classification: str) -> bool:
        """
        Check if web search tool should be used.
        
        Args:
            classification: Question classification
            
        Returns:
            True if web search tool should be used, False otherwise
        """
        return classification in ["web_search", "hybrid"]


class ToolInterface(ABC):
    """
    Abstract base class for tool interfaces.
    Defines the contract that all tools must implement.
    """
    
    @abstractmethod
    def can_answer(self, question: str) -> bool:
        """
        Check if this tool can answer the question.
        
        Args:
            question: Question to check
            
        Returns:
            True if tool can answer, False otherwise
        """
        pass
    
    @abstractmethod
    def answer(self, question: str) -> str:
        """
        Answer the given question.
        
        Args:
            question: Question to answer
            
        Returns:
            Answer string
        """
        pass


class DatabaseToolAdapter(ToolInterface):
    """
    Adapter for database tools to conform to ToolInterface.
    Wraps database query tools for unified interface.
    """
    
    def __init__(self, tool):
        """
        Initialize database tool adapter.
        
        Args:
            tool: Database tool instance (HeartDiseaseDBTool, CancerDBTool, or DiabetesDBTool)
        """
        self.tool = tool
        self.tool_name = tool.__class__.__name__
    
    def can_answer(self, question: str) -> bool:
        """
        Check if database tool can answer (always True for database tools).
        
        Args:
            question: Question to check
            
        Returns:
            True (database tools can attempt to answer any question)
        """
        return True
    
    def answer(self, question: str) -> str:
        """
        Answer using the database tool.
        
        Args:
            question: Question to answer
            
        Returns:
            Answer from database tool
        """
        try:
            result = self.tool.query(question)
            return result
        except Exception as e:
            logger.warning(f"Error in {self.tool_name}: {str(e)}")
            return None


class WebSearchToolAdapter(ToolInterface):
    """
    Adapter for web search tool to conform to ToolInterface.
    Wraps web search tool for unified interface.
    """
    
    def __init__(self, tool):
        """
        Initialize web search tool adapter.
        
        Args:
            tool: MedicalWebSearchTool instance
        """
        self.tool = tool
        self.tool_name = "MedicalWebSearchTool"
    
    def can_answer(self, question: str) -> bool:
        """
        Check if web search tool can answer (always True for search).
        
        Args:
            question: Question to check
            
        Returns:
            True (web search can attempt to answer any question)
        """
        return True
    
    def answer(self, question: str) -> str:
        """
        Answer using the web search tool.
        
        Args:
            question: Question to answer
            
        Returns:
            Answer from web search tool
        """
        try:
            result = self.tool.search(question)
            return result
        except Exception as e:
            logger.warning(f"Error in {self.tool_name}: {str(e)}")
            return None
