"""
LLM service layer for SQL query generation.
Handles all interactions with the Groq API and implements business logic
for converting natural language to SQL queries.
"""
# import google.generativeai as genai

import json
import requests
from typing import Optional, Dict, Any
from requests.exceptions import RequestException, Timeout

from Backend.core.config import get_settings
from Backend.utils.prompt_loader import PromptLoader


class LLMServiceError(Exception):
    """Custom exception for LLM service errors."""
    pass


class LLMService:
    """
    Service class for LLM-based SQL query generation.
    Encapsulates all LLM interaction logic with proper error handling.
    """
    
    def __init__(self):
        """Initialize LLM service with settings and prompt loader."""
        self.settings = get_settings()
        self.prompt_loader = PromptLoader()
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json"
        }
    

# def __init__(self):
#     """Initialize LLM service with Gemini."""
#     self.settings = get_settings()
#     self.prompt_loader = PromptLoader()

#     # Configure Gemini
#     genai.configure(api_key=self.settings.gemini_api_key)

#     # Load Gemini model
#     self.model = genai.GenerativeModel(self.settings.llm_model)



    def generate_sql_query(
        self, 
        schema: str, 
        question: str
    ) -> str:
        """
        Generate SQL query from schema and natural language question.
        
        Args:
            schema: Database schema definition
            question: Natural language question
        
        Returns:
            str: Generated SQL query
        
        Raises:
            LLMServiceError: If query generation fails
        """
        try:
            # Load and format prompt
            prompt = self._prepare_prompt(schema, question)
            
            # Call LLM API
            response = self._call_llm_api(prompt)
            
            # Extract and clean SQL from response
            sql_query = self._extract_sql(response)
            
            return sql_query
        
        except Exception as e:
            raise LLMServiceError(f"Failed to generate SQL query: {str(e)}")
    
    def _prepare_prompt(self, schema: str, question: str) -> str:
        """
        Prepare the prompt by loading template and substituting variables.
        
        Args:
            schema: Database schema
            question: Natural language question
        
        Returns:
            str: Formatted prompt
        """
        try:
            prompt = self.prompt_loader.format_prompt(
                "sql_prompt.txt",
                {
                    "schema": schema,
                    "question": question
                }
            )
            return prompt
        except Exception as e:
            raise LLMServiceError(f"Failed to prepare prompt: {str(e)}")
    
    def _call_llm_api(self, prompt: str) -> Dict[str, Any]:
        """
        Make API call to Groq LLM service.
        
        Args:
            prompt: Formatted prompt string
        
        Returns:
            dict: API response
        
        Raises:
            LLMServiceError: If API call fails
        """
        payload = {
            "model": self.settings.llm_model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert SQL query generator. Generate only valid MySQL queries without any explanations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_tokens
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=self.settings.llm_timeout
            )
            
            response.raise_for_status()
            return response.json()
        
        except Timeout:
            raise LLMServiceError("LLM API request timed out")
        
        except RequestException as e:
            if hasattr(e.response, 'text'):
                error_detail = e.response.text
            else:
                error_detail = str(e)
            raise LLMServiceError(f"LLM API request failed: {error_detail}")
    
    def _extract_sql(self, response: Dict[str, Any]) -> str:
        """
        Extract SQL query from LLM API response.
        
        Args:
            response: API response dictionary
        
        Returns:
            str: Cleaned SQL query
        
        Raises:
            LLMServiceError: If response format is invalid
        """
        try:
            content = response['choices'][0]['message']['content']
            
            # Clean the SQL query
            sql_query = self._clean_sql_response(content)
            
            return sql_query
        
        except (KeyError, IndexError) as e:
            raise LLMServiceError(f"Invalid API response format: {str(e)}")
    
    def _clean_sql_response(self, raw_sql: str) -> str:
        """
        Clean and format SQL query from LLM response.
        Removes markdown code blocks, extra whitespace, and explanations.
        
        Args:
            raw_sql: Raw SQL string from LLM
        
        Returns:
            str: Cleaned SQL query
        """
        # Remove markdown code blocks
        sql = raw_sql.strip()
        
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]
        
        if sql.endswith("```"):
            sql = sql[:-3]
        
        # Clean whitespace
        sql = sql.strip()
        
        # Remove any trailing explanations (text after semicolon)
        if ';' in sql:
            sql = sql.split(';')[0] + ';'
        
        return sql
    
    def validate_connection(self) -> bool:
        """
        Validate that the LLM service is accessible.
        
        Returns:
            bool: True if service is accessible, False otherwise
        """
        try:
            # Make a minimal test request
            test_payload = {
                "model": self.settings.llm_model,
                "messages": [{"role": "user", "content": "test"}],
                "max_tokens": 5
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=test_payload,
                timeout=5
            )
            
            return response.status_code == 200
        
        except Exception:
            return False


