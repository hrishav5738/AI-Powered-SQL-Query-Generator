"""
FastAPI application entry point.
Implements REST API endpoints for SQL query generation.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import logging

from Backend.core.config import get_settings
from Backend.models.request_models import (
    SQLGenerationRequest,
    SQLGenerationResponse,
    HealthCheckResponse
)
from Backend.services.llm_service import LLMService, LLMServiceError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.app_name}")
    logger.info(f"Using LLM model: {settings.llm_model}")
    
    # Validate LLM service connection
    llm_service = LLMService()
    if llm_service.validate_connection():
        logger.info("LLM service connection validated successfully")
    else:
        logger.warning("Could not validate LLM service connection")
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.app_name}")


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="AI-powered SQL query generator using natural language",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LLM service (singleton pattern)
llm_service = LLMService()


@app.get(
    "/",
    response_model=HealthCheckResponse,
    tags=["Health"],
    summary="Health check endpoint"
)
async def health_check() -> HealthCheckResponse:
    """
    Health check endpoint to verify service is running.
    
    Returns:
        HealthCheckResponse: Service status information
    """
    return HealthCheckResponse(
        status="healthy",
        app_name=settings.app_name,
        version="1.0.0"
    )


@app.post(
    "/generate-sql",
    response_model=SQLGenerationResponse,
    tags=["SQL Generation"],
    summary="Generate SQL query from natural language",
    status_code=status.HTTP_200_OK
)
async def generate_sql(
    request: SQLGenerationRequest
) -> SQLGenerationResponse:
    """
    Generate MySQL query from database schema and natural language question.
    
    Args:
        request: SQL generation request containing schema and question
    
    Returns:
        SQLGenerationResponse: Generated SQL query or error details
    
    Raises:
        HTTPException: If query generation fails
    """
    try:
        logger.info(f"Received SQL generation request: {request.question[:50]}...")
        
        # Generate SQL query using LLM service
        sql_query = llm_service.generate_sql_query(
            schema=request.schema,
            question=request.question
        )
        
        logger.info("SQL query generated successfully")
        
        return SQLGenerationResponse(
            sql_query=sql_query,
            success=True,
            error=None
        )
    
    except LLMServiceError as e:
        logger.error(f"LLM service error: {str(e)}")
        return SQLGenerationResponse(
            sql_query=None,
            success=False,
            error=f"Failed to generate SQL query: {str(e)}"
        )
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    """
    Run the FastAPI application using uvicorn.
    """
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level="info"
    )