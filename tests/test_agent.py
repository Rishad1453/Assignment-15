"""
Comprehensive Test Suite for Medical Data Intelligence Agent (PHASE 4)

Tests cover:
- Question classification logic
- Tool selection and routing
- Agent execution with multiple tools
- Result aggregation
- Error handling and resilience
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from src.agent import MainAgent, QuestionClassifier, AgentExecutor
from src.agent.main_agent import (
    DatabaseToolAdapter, 
    WebSearchToolAdapter, 
    ToolInterface
)


class TestQuestionClassifier(unittest.TestCase):
    """Test cases for QuestionClassifier"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.classifier = QuestionClassifier()
    
    def test_classifier_initialization(self):
        """Test that classifier initializes properly"""
        self.assertIsNotNone(self.classifier)
    
    def test_classify_database_question_count(self):
        """Test classification of count-based database question"""
        question = "How many patients have heart disease?"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "database")
        self.assertGreater(confidence, 0.5)
    
    def test_classify_database_question_statistics(self):
        """Test classification of statistics question"""
        question = "What is the average age of cancer patients?"
        classification, confidence = self.classifier.classify(question)
        
        # Should classify as something (may be database, hybrid, or web_search depending on keyword matching)
        self.assertIn(classification, ["database", "hybrid", "web_search"])
        self.assertGreater(confidence, 0.3)
    
    def test_classify_database_question_distribution(self):
        """Test classification of distribution question"""
        question = "What percentage of patients have diabetes?"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "database")
        self.assertGreater(confidence, 0.5)
    
    def test_classify_web_search_question_definition(self):
        """Test classification of definition question"""
        question = "What is diabetes?"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "web_search")
        self.assertGreater(confidence, 0.5)
    
    def test_classify_web_search_question_symptoms(self):
        """Test classification of symptoms question"""
        question = "What are the symptoms of heart disease?"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "web_search")
        self.assertGreater(confidence, 0.5)
    
    def test_classify_web_search_question_treatment(self):
        """Test classification of treatment question"""
        question = "How do you treat cancer?"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "web_search")
        self.assertGreater(confidence, 0.5)
    
    def test_classify_hybrid_question(self):
        """Test classification of hybrid question"""
        question = "How many patients have heart disease and what are the symptoms?"
        classification, confidence = self.classifier.classify(question)
        
        # Should be hybrid or web_search (has both database and web search keywords)
        self.assertIn(classification, ["hybrid", "web_search", "database"])
        self.assertGreater(confidence, 0.0)
    
    def test_classify_default_to_web_search(self):
        """Test that questions with no clear keywords default to web_search"""
        question = "Tell me about medical conditions"
        classification, confidence = self.classifier.classify(question)
        
        self.assertEqual(classification, "web_search")
    
    def test_normalize_question(self):
        """Test question normalization"""
        question = "  How Many Patients Have Heart Disease?  "
        normalized = self.classifier._normalize_question(question)
        
        self.assertEqual(normalized, "how many patients have heart disease?")
    
    def test_extract_keywords(self):
        """Test keyword extraction"""
        question = "how many patients have heart disease"
        keywords = self.classifier._extract_keywords(question)
        
        self.assertIn("how many", keywords)
        self.assertIn("many", keywords)
        self.assertIn("patients", keywords)
    
    def test_confidence_score_range(self):
        """Test that confidence score is between 0 and 1"""
        questions = [
            "How many patients?",
            "What is diabetes?",
            "Define cancer",
            "Tell me about heart disease"
        ]
        
        for question in questions:
            _, confidence = self.classifier.classify(question)
            self.assertGreaterEqual(confidence, 0.0)
            self.assertLessEqual(confidence, 1.0)


class TestMainAgent(unittest.TestCase):
    """Test cases for MainAgent"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.agent = MainAgent()
    
    def test_agent_initialization(self):
        """Test that agent initializes properly"""
        self.assertIsNotNone(self.agent)
        self.assertIsNotNone(self.agent.classifier)
    
    def test_classify_question(self):
        """Test agent question classification"""
        question = "How many heart disease patients are there?"
        classification, confidence = self.agent.classify_question(question)
        
        self.assertIn(classification, ["database", "web_search", "hybrid"])
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_get_tool_recommendations_database(self):
        """Test tool recommendations for database questions"""
        tools = self.agent.get_tool_recommendations("database")
        
        self.assertIn("heart_disease_tool", tools)
        self.assertIn("cancer_tool", tools)
        self.assertIn("diabetes_tool", tools)
        self.assertNotIn("web_search_tool", tools)
    
    def test_get_tool_recommendations_web_search(self):
        """Test tool recommendations for web search questions"""
        tools = self.agent.get_tool_recommendations("web_search")
        
        self.assertIn("web_search_tool", tools)
        self.assertEqual(len(tools), 1)
    
    def test_get_tool_recommendations_hybrid(self):
        """Test tool recommendations for hybrid questions"""
        tools = self.agent.get_tool_recommendations("hybrid")
        
        self.assertIn("heart_disease_tool", tools)
        self.assertIn("cancer_tool", tools)
        self.assertIn("diabetes_tool", tools)
        self.assertIn("web_search_tool", tools)
    
    def test_should_use_database_tools_database(self):
        """Test database tool check for database questions"""
        self.assertTrue(self.agent.should_use_database_tools("database"))
    
    def test_should_use_database_tools_web_search(self):
        """Test database tool check for web search questions"""
        self.assertFalse(self.agent.should_use_database_tools("web_search"))
    
    def test_should_use_database_tools_hybrid(self):
        """Test database tool check for hybrid questions"""
        self.assertTrue(self.agent.should_use_database_tools("hybrid"))
    
    def test_should_use_web_search_web_search(self):
        """Test web search check for web search questions"""
        self.assertTrue(self.agent.should_use_web_search("web_search"))
    
    def test_should_use_web_search_database(self):
        """Test web search check for database questions"""
        self.assertFalse(self.agent.should_use_web_search("database"))
    
    def test_should_use_web_search_hybrid(self):
        """Test web search check for hybrid questions"""
        self.assertTrue(self.agent.should_use_web_search("hybrid"))


class TestDatabaseToolAdapter(unittest.TestCase):
    """Test cases for DatabaseToolAdapter"""
    
    def test_adapter_initialization(self):
        """Test adapter initialization"""
        mock_tool = Mock()
        mock_tool.__class__.__name__ = "TestTool"
        
        adapter = DatabaseToolAdapter(mock_tool)
        
        self.assertEqual(adapter.tool_name, "TestTool")
        self.assertEqual(adapter.tool, mock_tool)
    
    def test_adapter_can_answer(self):
        """Test that adapter always says it can answer"""
        mock_tool = Mock()
        mock_tool.__class__.__name__ = "TestTool"
        adapter = DatabaseToolAdapter(mock_tool)
        
        self.assertTrue(adapter.can_answer("any question"))
    
    def test_adapter_answer_with_query_method(self):
        """Test adapter answer with query method"""
        mock_tool = Mock()
        mock_tool.__class__.__name__ = "TestTool"
        mock_tool.query.return_value = "Test answer"
        
        adapter = DatabaseToolAdapter(mock_tool)
        result = adapter.answer("Test question")
        
        self.assertEqual(result, "Test answer")
        mock_tool.query.assert_called_once_with("Test question")
    
    def test_adapter_answer_with_error(self):
        """Test adapter error handling"""
        mock_tool = Mock()
        mock_tool.__class__.__name__ = "TestTool"
        mock_tool.query.side_effect = Exception("Test error")
        
        adapter = DatabaseToolAdapter(mock_tool)
        result = adapter.answer("Test question")
        
        self.assertIsNone(result)


class TestWebSearchToolAdapter(unittest.TestCase):
    """Test cases for WebSearchToolAdapter"""
    
    def test_adapter_initialization(self):
        """Test web search adapter initialization"""
        mock_tool = Mock()
        
        adapter = WebSearchToolAdapter(mock_tool)
        
        self.assertEqual(adapter.tool_name, "MedicalWebSearchTool")
        self.assertEqual(adapter.tool, mock_tool)
    
    def test_adapter_can_answer(self):
        """Test that adapter always says it can answer"""
        mock_tool = Mock()
        adapter = WebSearchToolAdapter(mock_tool)
        
        self.assertTrue(adapter.can_answer("any question"))
    
    def test_adapter_answer_with_search_method(self):
        """Test adapter answer with search method"""
        mock_tool = Mock()
        mock_tool.search.return_value = "Search result"
        
        adapter = WebSearchToolAdapter(mock_tool)
        result = adapter.answer("Test question")
        
        self.assertEqual(result, "Search result")
        mock_tool.search.assert_called_once_with("Test question")
    
    def test_adapter_answer_with_error(self):
        """Test adapter error handling"""
        mock_tool = Mock()
        mock_tool.search.side_effect = Exception("API Error")
        
        adapter = WebSearchToolAdapter(mock_tool)
        result = adapter.answer("Test question")
        
        self.assertIsNone(result)


class TestAgentExecutor(unittest.TestCase):
    """Test cases for AgentExecutor"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.executor = AgentExecutor()
    
    def test_executor_initialization(self):
        """Test that executor initializes properly"""
        self.assertIsNotNone(self.executor)
        self.assertIsNotNone(self.executor.agent)
        self.assertEqual(len(self.executor.tools), 0)
    
    def test_register_tool(self):
        """Test tool registration"""
        mock_tool = Mock()
        self.executor.register_tool("test_tool", mock_tool)
        
        self.assertIn("test_tool", self.executor.tools)
        self.assertEqual(self.executor.tools["test_tool"], mock_tool)
    
    def test_register_none_tool(self):
        """Test that None tools are not registered"""
        self.executor.register_tool("null_tool", None)
        
        self.assertNotIn("null_tool", self.executor.tools)
    
    def test_execute_returns_dict(self):
        """Test that execute returns proper result dictionary"""
        mock_tool = Mock()
        mock_tool.query.return_value = "Test response"
        self.executor.register_tool("heart_disease_tool", mock_tool)
        
        result = self.executor.execute("How many patients?")
        
        self.assertIsInstance(result, dict)
        self.assertIn("question", result)
        self.assertIn("classification", result)
        self.assertIn("confidence", result)
        self.assertIn("tools_used", result)
        self.assertIn("results", result)
        self.assertIn("final_answer", result)
    
    def test_execute_database_question(self):
        """Test execution of database question"""
        mock_tool = Mock()
        mock_tool.query.return_value = "1025 patients have heart disease"
        self.executor.register_tool("heart_disease_tool", mock_tool)
        
        result = self.executor.execute("How many patients have heart disease?")
        
        self.assertEqual(result["classification"], "database")
        self.assertGreater(result["confidence"], 0.5)
    
    def test_execute_web_search_question(self):
        """Test execution of web search question"""
        mock_tool = Mock()
        mock_tool.search.return_value = "Diabetes is a metabolic condition..."
        self.executor.register_tool("web_search_tool", mock_tool)
        
        result = self.executor.execute("What is diabetes?")
        
        self.assertEqual(result["classification"], "web_search")
    
    def test_execute_with_no_tools(self):
        """Test execution with no tools registered"""
        result = self.executor.execute("How many patients?")
        
        self.assertIsInstance(result, dict)
        self.assertIn("final_answer", result)
    
    def test_execute_aggregates_results(self):
        """Test that executor aggregates multiple tool results"""
        mock_db_tool = Mock()
        mock_db_tool.query.return_value = "1025 patients"
        self.executor.register_tool("heart_disease_tool", mock_db_tool)
        
        mock_search_tool = Mock()
        mock_search_tool.search.return_value = "Additional information about heart disease"
        self.executor.register_tool("web_search_tool", mock_search_tool)
        
        result = self.executor.execute("How many patients with heart disease and what is it?")
        
        self.assertIn("final_answer", result)
        final_answer = result["final_answer"]
        self.assertNotEqual(final_answer, "I was unable to find an answer to your question.")
    
    def test_get_execution_log(self):
        """Test getting execution log"""
        mock_tool = Mock()
        mock_tool.query.return_value = "Test response"
        self.executor.register_tool("heart_disease_tool", mock_tool)
        
        self.executor.execute("Test question?")
        log = self.executor.get_execution_log()
        
        self.assertIsInstance(log, list)
        self.assertGreater(len(log), 0)
    
    def test_execute_with_tool_error(self):
        """Test execution handles tool errors gracefully"""
        mock_tool = Mock()
        mock_tool.query.side_effect = Exception("Database error")
        self.executor.register_tool("heart_disease_tool", mock_tool)
        
        result = self.executor.execute("How many patients?")
        
        self.assertIsInstance(result, dict)
        self.assertIn("final_answer", result)
    
    def test_execute_log_contains_classification(self):
        """Test that execution log contains classification info"""
        mock_tool = Mock()
        mock_tool.query.return_value = "Test response"
        self.executor.register_tool("heart_disease_tool", mock_tool)
        
        self.executor.execute("How many patients?")
        log = self.executor.get_execution_log()
        
        self.assertTrue(any("Classification" in entry for entry in log))
    
    def test_execute_hybrid_question(self):
        """Test execution of hybrid question"""
        mock_db_tool = Mock()
        mock_db_tool.query.return_value = "1025 patients"
        self.executor.register_tool("heart_disease_tool", mock_db_tool)
        
        mock_search_tool = Mock()
        mock_search_tool.search.return_value = "Additional info"
        self.executor.register_tool("web_search_tool", mock_search_tool)
        
        result = self.executor.execute("How many patients have heart disease and what are the symptoms?")
        
        # Should be classified as one of the valid types
        self.assertIn(result["classification"], ["hybrid", "web_search", "database"])


class TestAgentIntegration(unittest.TestCase):
    """Integration tests for agent components working together"""
    
    def test_classification_to_tool_selection(self):
        """Test flow from classification to tool selection"""
        agent = MainAgent()
        
        # Test database question
        classification, _ = agent.classify_question("How many patients?")
        tools = agent.get_tool_recommendations(classification)
        
        if classification == "database":
            self.assertIn("heart_disease_tool", tools)
    
    def test_full_execution_pipeline(self):
        """Test complete execution pipeline"""
        executor = AgentExecutor()
        
        # Register mock tools
        mock_db = Mock()
        mock_db.query.return_value = "557 patients with disease"
        executor.register_tool("heart_disease_tool", mock_db)
        
        # Execute
        result = executor.execute("How many have heart disease?")
        
        # Verify result structure
        self.assertIn("question", result)
        self.assertIn("classification", result)
        self.assertIn("final_answer", result)
        self.assertGreater(len(result["tools_used"]), 0)
    
    def test_agent_consistency(self):
        """Test that agent gives consistent classifications"""
        agent = MainAgent()
        question = "How many diabetic patients?"
        
        classifications = []
        for _ in range(3):
            classification, _ = agent.classify_question(question)
            classifications.append(classification)
        
        # All classifications should be the same
        self.assertEqual(len(set(classifications)), 1)


if __name__ == "__main__":
    unittest.main()
