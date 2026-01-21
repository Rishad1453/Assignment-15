"""
Agent Executor for Medical Data Intelligence System

Handles execution of classified questions using appropriate tools
and aggregating results from multiple sources.
"""

import logging
from typing import Dict, List, Optional, Tuple
from .main_agent import MainAgent, DatabaseToolAdapter, WebSearchToolAdapter

# Configure logging
logger = logging.getLogger(__name__)


class AgentExecutor:
    """
    Executes medical questions using the appropriate tools based on classification.
    
    Responsibilities:
    - Accept a medical question
    - Use MainAgent to classify the question
    - Select and execute appropriate tools
    - Aggregate results into a comprehensive response
    """
    
    def __init__(self):
        """Initialize the agent executor."""
        self.agent = MainAgent()
        self.tools: Dict[str, object] = {}
        self.execution_log = []
        logger.info("AgentExecutor initialized")
    
    def register_tool(self, tool_name: str, tool_instance) -> None:
        """
        Register a tool with the executor.
        
        Args:
            tool_name: Name of the tool (e.g., "heart_disease_tool")
            tool_instance: Instance of the tool
        """
        if tool_instance is None:
            logger.warning(f"Tool {tool_name} is None, skipping registration")
            return
        
        self.tools[tool_name] = tool_instance
        logger.info(f"Tool registered: {tool_name}")
    
    def execute(self, question: str) -> Dict:
        """
        Execute a medical question using appropriate tools.
        
        Args:
            question: Medical question to answer
            
        Returns:
            Dictionary with keys:
            - 'question': Original question
            - 'classification': Question type (database/web_search/hybrid)
            - 'confidence': Classification confidence (0.0-1.0)
            - 'tools_used': List of tools that were used
            - 'results': Dictionary of tool results
            - 'final_answer': Aggregated response
        """
        logger.info(f"Executing question: {question}")
        
        # Clear execution log
        self.execution_log = []
        
        # Step 1: Classify the question
        classification, confidence = self.agent.classify_question(question)
        logger.info(f"Question classified as: {classification} (confidence: {confidence:.2f})")
        self.execution_log.append(f"Classification: {classification} ({confidence:.2f})")
        
        # Step 2: Get tool recommendations
        recommended_tools = self.agent.get_tool_recommendations(classification)
        logger.debug(f"Recommended tools: {recommended_tools}")
        self.execution_log.append(f"Recommended tools: {recommended_tools}")
        
        # Step 3: Execute available tools
        results = {}
        tools_used = []
        
        # Execute database tools if needed
        if self.agent.should_use_database_tools(classification):
            db_results = self._execute_database_tools(question)
            results['database'] = db_results
            tools_used.extend(db_results.keys())
        
        # Execute web search if needed
        if self.agent.should_use_web_search(classification):
            ws_result = self._execute_web_search(question)
            if ws_result:
                results['web_search'] = ws_result
                tools_used.append('web_search_tool')
        
        # Step 4: Aggregate results
        final_answer = self._aggregate_results(
            question, 
            classification, 
            results
        )
        
        self.execution_log.append(f"Final answer generated")
        
        return {
            'question': question,
            'classification': classification,
            'confidence': confidence,
            'tools_used': tools_used,
            'results': results,
            'final_answer': final_answer,
            'execution_log': self.execution_log
        }
    
    def _execute_database_tools(self, question: str) -> Dict[str, Optional[str]]:
        """
        Execute database tools for the question.
        
        Args:
            question: Question to answer using database tools
            
        Returns:
            Dictionary mapping tool names to their results
        """
        logger.info("Executing database tools...")
        results = {}
        
        database_tools = [
            'heart_disease_tool',
            'cancer_tool',
            'diabetes_tool'
        ]
        
        for tool_name in database_tools:
            if tool_name not in self.tools:
                logger.debug(f"Tool {tool_name} not registered, skipping")
                continue
            
            try:
                tool = self.tools[tool_name]
                
                # Check if tool has a query method (old interface) or answer method (new interface)
                if hasattr(tool, 'query'):
                    result = tool.query(question)
                elif hasattr(tool, 'answer'):
                    result = tool.answer(question)
                else:
                    logger.warning(f"Tool {tool_name} has no query or answer method")
                    result = None
                
                if result:
                    results[tool_name] = result
                    logger.debug(f"{tool_name} returned: {result[:100]}...")
                    self.execution_log.append(f"{tool_name}: {result[:80]}...")
            except Exception as e:
                logger.error(f"Error executing {tool_name}: {str(e)}")
                self.execution_log.append(f"Error in {tool_name}: {str(e)}")
        
        return results
    
    def _execute_web_search(self, question: str) -> Optional[str]:
        """
        Execute web search tool for the question.
        
        Args:
            question: Question to answer using web search
            
        Returns:
            Web search result or None if tool not available
        """
        logger.info("Executing web search tool...")
        
        if 'web_search_tool' not in self.tools:
            logger.debug("Web search tool not registered, skipping")
            return None
        
        try:
            tool = self.tools['web_search_tool']
            
            # Check if tool has a search method (search interface) or answer method (adapter interface)
            if hasattr(tool, 'search'):
                result = tool.search(question)
            elif hasattr(tool, 'answer'):
                result = tool.answer(question)
            else:
                logger.warning("Web search tool has no search or answer method")
                return None
            
            if result:
                logger.debug(f"Web search returned: {result[:100]}...")
                self.execution_log.append(f"web_search_tool: {result[:80]}...")
                return result
        except Exception as e:
            logger.error(f"Error executing web search tool: {str(e)}")
            self.execution_log.append(f"Error in web_search_tool: {str(e)}")
        
        return None
    
    def _aggregate_results(self, question: str, classification: str, results: Dict) -> str:
        """
        Aggregate results from multiple tools into a comprehensive answer.
        
        Args:
            question: Original question
            classification: Question classification type
            results: Results from tools
            
        Returns:
            Aggregated answer string
        """
        logger.info("Aggregating results...")
        
        if not results:
            logger.warning("No results to aggregate")
            return "I was unable to find an answer to your question. Please try rephrasing your question."
        
        answer_parts = []
        
        # Add database results
        if 'database' in results:
            db_results = results['database']
            if db_results:
                answer_parts.append("From medical database:\n")
                for tool_name, result in db_results.items():
                    if result:
                        answer_parts.append(f"• {result}")
        
        # Add web search results
        if 'web_search' in results:
            ws_result = results['web_search']
            if ws_result:
                answer_parts.append("\nAdditional information:\n" + ws_result)
        
        if not answer_parts:
            return "I was unable to find an answer to your question."
        
        final_answer = "\n".join(answer_parts)
        logger.debug(f"Aggregated answer: {final_answer[:100]}...")
        
        return final_answer
    
    def get_execution_log(self) -> List[str]:
        """
        Get the execution log from the last query execution.
        
        Returns:
            List of log entries
        """
        return self.execution_log
    
    def print_execution_log(self) -> None:
        """Print the execution log in a readable format."""
        print("\n=== Execution Log ===")
        for i, log_entry in enumerate(self.execution_log, 1):
            print(f"{i}. {log_entry}")
        print("===================\n")
