"""
Medical Data Intelligence System - FastAPI Application

Main application entry point with REST API endpoints.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
from pathlib import Path

from src.utils.config import Config
from src.utils.logger import setup_logger
from src.agent import AgentExecutor, MainAgent
from src.tools import (
    HeartDiseaseDBTool,
    CancerDBTool,
    DiabetesDBTool,
    MedicalWebSearchTool
)

# Setup logging
logger = setup_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=Config.APP_NAME,
    version=Config.APP_VERSION,
    description="Intelligent Medical Data Intelligence System with agent routing",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# GLOBAL STATE
# ============================================================================

# Initialize executor and tools
executor: Optional[AgentExecutor] = None
tools_initialized: bool = False


def initialize_agent():
    """Initialize the agent executor with all available tools."""
    global executor, tools_initialized
    
    if tools_initialized and executor is not None:
        return executor
    
    try:
        logger.info("Initializing agent executor...")
        executor = AgentExecutor()
        
        # Register database tools if enabled
        if Config.ENABLE_DATABASE_TOOLS:
            logger.info("Registering database tools...")
            
            if Config.HEART_DISEASE_DB.exists():
                executor.register_tool("heart_disease_tool", HeartDiseaseDBTool())
                logger.info("Registered HeartDiseaseDBTool")
            
            if Config.CANCER_DB.exists():
                executor.register_tool("cancer_tool", CancerDBTool())
                logger.info("Registered CancerDBTool")
            
            if Config.DIABETES_DB.exists():
                executor.register_tool("diabetes_tool", DiabetesDBTool())
                logger.info("Registered DiabetesDBTool")
        
        # Register web search tool if enabled
        if Config.ENABLE_WEB_SEARCH:
            logger.info("Registering web search tool...")
            
            # Get appropriate API key
            api_key = {
                "serpapi": Config.SERPAPI_KEY,
                "tavily": Config.TAVILY_API_KEY,
                "bing": Config.BING_SEARCH_KEY
            }.get(Config.SEARCH_API_TYPE)
            
            web_search = MedicalWebSearchTool(
                api_type=Config.SEARCH_API_TYPE,
                api_key=api_key
            )
            executor.register_tool("web_search_tool", web_search)
            logger.info(f"Registered MedicalWebSearchTool ({Config.SEARCH_API_TYPE})")
        
        tools_initialized = True
        logger.info("Agent executor initialized successfully")
        return executor
    
    except Exception as e:
        logger.error(f"Failed to initialize agent executor: {str(e)}")
        raise


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class QuestionRequest(BaseModel):
    """Request model for asking a question"""
    question: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "How many patients have heart disease?"
            }
        }


class ExecutionLogEntry(BaseModel):
    """Model for execution log entries"""
    step: int
    message: str


class AskResponse(BaseModel):
    """Response model for question answering"""
    success: bool
    question: str
    classification: Optional[str]
    confidence: Optional[float]
    tools_used: List[str]
    final_answer: str
    execution_log: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "question": "How many patients have heart disease?",
                "classification": "database",
                "confidence": 0.92,
                "tools_used": ["heart_disease_tool"],
                "final_answer": "557 patients (54.3%) have heart disease.",
                "execution_log": [
                    "Classification: database (0.92)",
                    "Recommended tools: ['heart_disease_tool', 'cancer_tool', 'diabetes_tool']"
                ]
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    version: str
    tools_available: Dict[str, bool]
    database_files: Dict[str, bool]


class ConfigResponse(BaseModel):
    """Response model for configuration endpoint"""
    app_name: str
    app_version: str
    environment: str
    debug: bool
    database_path: str
    log_level: str
    search_api_type: str
    enable_database_tools: bool
    enable_web_search: bool


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize agent on application startup"""
    logger.info("Medical Data Intelligence System starting up...")
    try:
        initialize_agent()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Application startup failed: {str(e)}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Medical Data Intelligence System shutting down...")
    global executor
    if executor:
        executor = None
    logger.info("Application shutdown complete")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Medical Data Intelligence System API",
        "version": Config.APP_VERSION,
        "docs": "/api/docs",
        "health": "/health",
        "ask": "/api/v1/ask"
    }


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint.
    
    Returns system status and available tools.
    """
    logger.debug("Health check requested")
    
    tools_available = {
        "heart_disease_tool": Config.HEART_DISEASE_DB.exists(),
        "cancer_tool": Config.CANCER_DB.exists(),
        "diabetes_tool": Config.DIABETES_DB.exists(),
        "web_search_tool": Config.ENABLE_WEB_SEARCH
    }
    
    database_files = {
        "heart_disease.db": Config.HEART_DISEASE_DB.exists(),
        "cancer.db": Config.CANCER_DB.exists(),
        "diabetes.db": Config.DIABETES_DB.exists()
    }
    
    return HealthResponse(
        status="healthy" if tools_available["heart_disease_tool"] or tools_available["cancer_tool"] else "degraded",
        version=Config.APP_VERSION,
        tools_available=tools_available,
        database_files=database_files
    )


@app.get("/config", response_model=ConfigResponse, tags=["System"])
async def get_config() -> ConfigResponse:
    """
    Get current configuration.
    
    Returns:
        Current system configuration
    """
    logger.debug("Configuration requested")
    return ConfigResponse(**Config.to_dict())


@app.post(f"{Config.API_PREFIX}/ask", response_model=AskResponse, tags=["Questions"])
async def ask_question(request: QuestionRequest) -> AskResponse:
    """
    Ask a medical question to the intelligent agent.
    
    The agent will:
    1. Classify the question (database/web_search/hybrid)
    2. Route to appropriate tools
    3. Execute the query
    4. Aggregate results
    5. Return comprehensive answer
    
    Args:
        request: Question request with question text
        
    Returns:
        AskResponse with classification, tools used, and final answer
    """
    try:
        logger.info(f"Processing question: {request.question}")
        
        # Validate question
        if not request.question.strip():
            logger.warning("Empty question received")
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )
        
        # Initialize executor if needed
        if executor is None:
            initialize_agent()
        
        # Execute question
        logger.debug(f"Executing question with agent executor")
        result = executor.execute(request.question)
        
        logger.info(f"Question processed successfully. Classification: {result['classification']}")
        
        return AskResponse(
            success=True,
            question=result["question"],
            classification=result["classification"],
            confidence=result["confidence"],
            tools_used=result["tools_used"],
            final_answer=result["final_answer"],
            execution_log=result["execution_log"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@app.get(f"{Config.API_PREFIX}/classify", tags=["Questions"])
async def classify_question(
    question: str = Query(..., description="Medical question to classify")
) -> Dict[str, Any]:
    """
    Classify a medical question without executing it.
    
    Args:
        question: Medical question to classify
        
    Returns:
        Classification and confidence score
    """
    try:
        logger.info(f"Classifying question: {question}")
        
        if not question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )
        
        # Initialize executor if needed
        if executor is None:
            initialize_agent()
        
        # Classify question
        classification, confidence = executor.agent.classify_question(question)
        
        logger.debug(f"Classification result: {classification} ({confidence:.2f})")
        
        return {
            "success": True,
            "question": question,
            "classification": classification,
            "confidence": confidence,
            "tools_recommended": executor.agent.get_tool_recommendations(classification)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error classifying question: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error classifying question: {str(e)}"
        )


@app.get(f"{Config.API_PREFIX}/status", tags=["System"])
async def system_status() -> Dict[str, Any]:
    """
    Get detailed system status and statistics.
    
    Returns:
        System status, tool availability, and statistics
    """
    logger.debug("System status requested")
    
    tools_info = {
        "heart_disease_tool": {
            "available": Config.HEART_DISEASE_DB.exists(),
            "database": str(Config.HEART_DISEASE_DB),
            "enabled": Config.ENABLE_DATABASE_TOOLS
        },
        "cancer_tool": {
            "available": Config.CANCER_DB.exists(),
            "database": str(Config.CANCER_DB),
            "enabled": Config.ENABLE_DATABASE_TOOLS
        },
        "diabetes_tool": {
            "available": Config.DIABETES_DB.exists(),
            "database": str(Config.DIABETES_DB),
            "enabled": Config.ENABLE_DATABASE_TOOLS
        },
        "web_search_tool": {
            "available": Config.ENABLE_WEB_SEARCH,
            "api_type": Config.SEARCH_API_TYPE,
            "enabled": Config.ENABLE_WEB_SEARCH
        }
    }
    
    return {
        "success": True,
        "status": "operational",
        "version": Config.APP_VERSION,
        "environment": Config.ENVIRONMENT,
        "debug": Config.DEBUG,
        "tools": tools_info,
        "configuration": Config.to_dict()
    }


@app.get(f"{Config.API_PREFIX}/examples", tags=["Help"])
async def get_examples() -> Dict[str, Any]:
    """
    Get example questions for each query type.
    
    Returns:
        Example questions for database, web search, and hybrid queries
    """
    return {
        "database_examples": [
            "How many patients have heart disease?",
            "What is the average age of cancer patients?",
            "What percentage of patients have diabetes?",
            "How many diabetic patients are in the database?",
            "What's the distribution of male vs female diabetic patients?"
        ],
        "web_search_examples": [
            "What is diabetes?",
            "What are the symptoms of heart disease?",
            "How is cancer treated?",
            "What causes hypertension?",
            "Tell me about the prevention of heart disease"
        ],
        "hybrid_examples": [
            "How many heart disease patients are there and what are the symptoms?",
            "Compare cancer statistics and explain the disease",
            "What percentage have diabetes and what's the treatment?",
            "Show me how many patients with heart disease and what factors increase risk?"
        ]
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.error(f"HTTP exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "status_code": 500
        }
    )


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting {Config.APP_NAME} on {Config.HOST}:{Config.PORT}")
    
    uvicorn.run(
        "src.app:app",
        host=Config.HOST,
        port=Config.PORT,
        workers=Config.WORKERS,
        reload=Config.RELOAD,
        log_level=Config.LOG_LEVEL.lower()
    )
