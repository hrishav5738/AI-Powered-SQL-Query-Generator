"""
Streamlit frontend application for AI-Powered SQL Query Generator.
Provides an intuitive UI for generating SQL queries from natural language.
"""

import streamlit as st
import requests
from typing import Optional
import json

# Page configuration
st.set_page_config(
    page_title="AI SQL Query Generator",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Constants
BACKEND_URL = "http://localhost:8000"
DEFAULT_SCHEMA = """CREATE TABLE employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50),
    salary DECIMAL(10, 2),
    hire_date DATE,
    manager_id INT,
    FOREIGN KEY (manager_id) REFERENCES employees(id)
);

CREATE TABLE departments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    budget DECIMAL(12, 2)
);"""

DEFAULT_QUESTION = "Get the top 5 highest paid employees with their department names"


def check_backend_health() -> bool:
    """
    Check if backend service is available.
    
    Returns:
        bool: True if backend is healthy, False otherwise
    """
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        return response.status_code == 200
    except Exception:
        return False


def generate_sql_query(schema: str, question: str) -> dict:
    """
    Call backend API to generate SQL query.
    
    Args:
        schema: Database schema definition
        question: Natural language question
    
    Returns:
        dict: API response containing SQL query or error
    """
    try:
        response = requests.post(
            f"{BACKEND_URL}/generate-sql",
            json={
                "schema": schema,
                "question": question
            },
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {
                "success": False,
                "error": f"API returned status code {response.status_code}"
            }
    
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timed out. Please try again."
        }
    
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Cannot connect to backend service. Please ensure it's running."
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }


def main():
    """Main application function."""
    
    # Header
    st.title("🔍 AI-Powered SQL Query Generator")
    st.markdown(
        "Generate MySQL queries from natural language using AI. "
        "Powered by Groq LLM."
    )
    
    # Check backend health
    with st.spinner("Checking backend service..."):
        backend_healthy = check_backend_health()
    
    if not backend_healthy:
        st.error(
            "⚠️ Backend service is not available. "
            "Please start the FastAPI server first."
        )
        st.code("cd Backend && python main.py", language="bash")
        st.stop()
    
    st.success("✅ Backend service is running")
    
    # Divider
    st.divider()
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📋 Database Schema")
        schema = st.text_area(
            "Enter your MySQL database schema (CREATE TABLE statements)",
            value=DEFAULT_SCHEMA,
            height=300,
            help="Paste your MySQL CREATE TABLE statements here"
        )
        
        # Schema validation
        if schema.strip():
            st.caption(f"✓ Schema contains {len(schema.splitlines())} lines")
        else:
            st.warning("⚠️ Schema cannot be empty")
    
    with col2:
        st.subheader("💬 Natural Language Question")
        question = st.text_area(
            "What do you want to know from your database?",
            value=DEFAULT_QUESTION,
            height=100,
            help="Ask your question in plain English"
        )
        
        # Question validation
        if question.strip():
            st.caption(f"✓ Question: {len(question.split())} words")
        else:
            st.warning("⚠️ Question cannot be empty")
        
        st.markdown("---")
        
        # Generate button
        generate_button = st.button(
            "🚀 Generate SQL Query",
            type="primary",
            use_container_width=True,
            disabled=not (schema.strip() and question.strip())
        )
    
    # Generation logic
    if generate_button:
        with st.spinner("🤖 Generating SQL query..."):
            result = generate_sql_query(schema, question)
        
        st.divider()
        
        if result.get("success"):
            st.subheader("✨ Generated SQL Query")
            
            # Display SQL with syntax highlighting
            sql_query = result.get("sql_query", "")
            st.code(sql_query, language="sql", line_numbers=True)
            
            # Copy button
            st.download_button(
                label="📥 Download Query",
                data=sql_query,
                file_name="generated_query.sql",
                mime="text/plain"
            )
            
            # Success metrics
            col_metric1, col_metric2 = st.columns(2)
            with col_metric1:
                st.metric("Query Length", f"{len(sql_query)} characters")
            with col_metric2:
                st.metric("Lines of Code", len(sql_query.splitlines()))
        
        else:
            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
            
            with st.expander("🔧 Troubleshooting Tips"):
                st.markdown("""
                - Ensure your schema is valid MySQL syntax
                - Make sure the question references tables/columns in the schema
                - Try simplifying your question
                - Check backend logs for detailed error information
                """)
    
    # Sidebar with information
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        This tool uses AI to convert natural language questions 
        into MySQL queries based on your database schema.
        
        **Features:**
        - 🎯 Accurate SQL generation
        - 🚀 Fast response times
        - 🔒 Secure API integration
        - 📝 Clean query output
        """)
        
        st.divider()
        
        st.header("📚 Example Schemas")
        
        example_schemas = {
            "E-commerce": """CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2),
    category VARCHAR(50)
);""",
            "HR System": """CREATE TABLE employees (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    department VARCHAR(50),
    salary DECIMAL(10,2)
);""",
            "Blog": """CREATE TABLE posts (
    id INT PRIMARY KEY,
    title VARCHAR(200),
    author_id INT,
    created_at DATETIME
);"""
        }
        
        selected_example = st.selectbox(
            "Load example schema:",
            ["None"] + list(example_schemas.keys())
        )
        
        if selected_example != "None":
            if st.button("Load Example"):
                st.session_state.example_schema = example_schemas[selected_example]
                st.rerun()


if __name__ == "__main__":
    main()