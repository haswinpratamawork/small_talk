"""
Unit Tests Package for BRI Chatbot Service

This package contains comprehensive unit tests for all components of the chatbot service.

Test Modules:
- test_guardrails: Tests for LLM safety guardrails
- test_database: Tests for async database operations
- test_llm_client: Tests for LLM API client
- test_bot: Tests for bot logic and response generation
- test_api_routes: Tests for API endpoints and models
- test_prompts: Tests for prompt loading and formatting
- test_main: Tests for main FastAPI application

Usage:
    Run all tests:
        python -m unittest discover tests
        
    Run specific module:
        python -m unittest tests.test_guardrails
"""

__version__ = "1.0.0"
__author__ = "BRI Development Team"
