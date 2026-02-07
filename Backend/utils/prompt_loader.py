"""
Utility module for loading and formatting prompt templates.
Provides centralized prompt management with template variable substitution.
"""

import os
from pathlib import Path
from typing import Dict, Any


class PromptLoader:
    """
    Handles loading and formatting of prompt templates from files.
    Supports variable substitution and caching.
    """
    
    def __init__(self, prompts_dir: str = "prompts"):
        """
        Initialize the prompt loader.
        
        Args:
            prompts_dir: Directory containing prompt template files
        """
        self.prompts_dir = Path(__file__).parent.parent / prompts_dir
        self._cache: Dict[str, str] = {}
    
    def load_prompt(self, filename: str, use_cache: bool = True) -> str:
        """
        Load a prompt template from file.
        
        Args:
            filename: Name of the prompt file
            use_cache: Whether to use cached version if available
        
        Returns:
            str: Prompt template content
        
        Raises:
            FileNotFoundError: If prompt file doesn't exist
            IOError: If file cannot be read
        """
        if use_cache and filename in self._cache:
            return self._cache[filename]
        
        file_path = self.prompts_dir / filename
        
        if not file_path.exists():
            raise FileNotFoundError(
                f"Prompt file not found: {file_path}"
            )
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if use_cache:
                self._cache[filename] = content
            
            return content
        
        except IOError as e:
            raise IOError(f"Failed to read prompt file {filename}: {str(e)}")
    
    def format_prompt(
        self, 
        filename: str, 
        variables: Dict[str, Any]
    ) -> str:
        """
        Load and format a prompt template with provided variables.
        
        Args:
            filename: Name of the prompt file
            variables: Dictionary of variables to substitute in template
        
        Returns:
            str: Formatted prompt with variables substituted
        
        Example:
            >>> loader = PromptLoader()
            >>> prompt = loader.format_prompt(
            ...     "sql_prompt.txt",
            ...     {"schema": "CREATE TABLE...", "question": "Get all users"}
            ... )
        """
        template = self.load_prompt(filename)
        
        try:
            formatted = template.format(**variables)
            return formatted
        except KeyError as e:
            raise ValueError(
                f"Missing required variable in prompt template: {str(e)}"
            )
    
    def clear_cache(self) -> None:
        """Clear the prompt cache."""
        self._cache.clear()