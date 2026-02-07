"""
Pydantic models for API request and response validation.
Enforces type safety and automatic validation at API boundaries.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional


class SQLGenerationRequest(BaseModel):
    """
    Request model for SQL query generation endpoint.
    
    Attributes:
        schema: Database schema definition (CREATE TABLE statements)
        question: Natural language question to convert to SQL
    """
    
    schema: str = Field(
        ...,
        min_length=10,
        description="MySQL database schema (CREATE TABLE statements)",
        example="""
        CREATE TABLE employees (
            id INT PRIMARY KEY,
            name VARCHAR(100),
            department VARCHAR(50),
            salary DECIMAL(10, 2)
        );
        """
    )
    
    question: str = Field(
        ...,
        min_length=5,
        description="Natural language question about the data",
        example="What are the top 5 highest paid employees?"
    )
    
    @validator('schema')
    def validate_schema(cls, v: str) -> str:
        """Validate schema is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError("Schema cannot be empty")
        return v.strip()
    
    @validator('question')
    def validate_question(cls, v: str) -> str:
        """Validate question is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v.strip()
    
    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "schema": "CREATE TABLE users (id INT, name VARCHAR(100), age INT);",
                "question": "Get all users older than 25"
            }
        }


class SQLGenerationResponse(BaseModel):
    """
    Response model for SQL query generation endpoint.
    
    Attributes:
        sql_query: Generated MySQL query
        success: Whether generation was successful
        error: Error message if generation failed
    """
    
    sql_query: Optional[str] = Field(
        None,
        description="Generated MySQL query"
    )
    
    success: bool = Field(
        ...,
        description="Whether the query was successfully generated"
    )
    
    error: Optional[str] = Field(
        None,
        description="Error message if generation failed"
    )
    
    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "sql_query": "SELECT * FROM users WHERE age > 25;",
                "success": True,
                "error": None
            }
        }


class HealthCheckResponse(BaseModel):
    """
    Response model for health check endpoint.
    
    Attributes:
        status: Service health status
        app_name: Application name
        version: API version
    """
    
    status: str = Field(..., description="Service health status")
    app_name: str = Field(..., description="Application name")
    version: str = Field(default="1.0.0", description="API version")