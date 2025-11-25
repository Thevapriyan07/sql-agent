"""SQL RAG Agent using Azure OpenAI."""
from typing import List, Dict, Any, Optional
from langchain_openai import AzureChatOpenAI
from config import Config
from schema_embedder import SchemaEmbedder


class SQLRAGAgent:
    """SQL RAG Agent that generates SQL queries using schema retrieval and Azure OpenAI."""

    def __init__(
        self, schema_embedder: SchemaEmbedder = None, model_name: str = None
    ):
        """Initialize SQL RAG Agent.

        Args:
            schema_embedder: SchemaEmbedder instance
            model_name: Azure OpenAI deployment name
        """
        # Validate configuration
        Config.validate()

        # Initialize LangChain Azure OpenAI
        self.model_name = model_name or Config.AZURE_OPENAI_DEPLOYMENT
        self.llm = AzureChatOpenAI(
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_API_KEY,
            azure_deployment=self.model_name,
            api_version=Config.AZURE_OPENAI_API_VERSION,
            temperature=0,
        )

        # Initialize schema embedder
        self.schema_embedder = schema_embedder or SchemaEmbedder()

    def format_schemas_for_prompt(self, schemas: List[Dict[str, Any]]) -> str:
        """Format schemas for inclusion in LLM prompt.

        Args:
            schemas: List of schema dictionaries

        Returns:
            Formatted schema text
        """
        formatted_schemas = []

        for schema in schemas:
            schema_text = self.schema_embedder.create_schema_text(schema)
            formatted_schemas.append(schema_text)

        return "\n\n".join(formatted_schemas)

    def create_sql_generation_prompt(
        self, query: str, relevant_schemas: List[Dict[str, Any]]
    ) -> str:
        """Create prompt for SQL generation.

        Args:
            query: User's natural language query
            relevant_schemas: Relevant database schemas

        Returns:
            Formatted prompt for LLM
        """
        schema_text = self.format_schemas_for_prompt(relevant_schemas)

        prompt = f"""You are an expert SQL query generator. Given a natural language question and relevant database schemas, generate a valid SQL query.

DATABASE SCHEMAS:
{schema_text}

USER QUESTION:
{query}

INSTRUCTIONS:
1. Analyze the user's question carefully
2. Use only the tables and columns provided in the schemas above
3. Generate a valid SQL query that answers the question
4. Use appropriate JOIN operations if multiple tables are needed
5. Apply proper WHERE clauses, GROUP BY, ORDER BY as needed
6. Return ONLY the SQL query without any explanation or markdown formatting
7. Ensure the query is syntactically correct and executable
8. Use proper SQL syntax (SELECT, FROM, WHERE, JOIN, etc.)

SQL QUERY:"""

        return prompt

    def generate_sql_query(self, user_query: str, top_k: int = None) -> Dict[str, Any]:
        """Generate SQL query from natural language question.

        Args:
            user_query: User's natural language question
            top_k: Number of top schemas to retrieve

        Returns:
            Dictionary containing SQL query and metadata
        """
        print(f"\nProcessing query: {user_query}")

        # Step 1: Retrieve relevant schemas
        print("Searching for relevant schemas...")
        relevant_schemas = self.schema_embedder.search_similar_schemas(
            user_query, top_k
        )

        if not relevant_schemas:
            return {
                "error": "No relevant schemas found",
                "sql_query": None,
                "schemas_used": [],
            }

        print(f"Found {len(relevant_schemas)} relevant schemas")

        # Step 2: Create prompt
        prompt = self.create_sql_generation_prompt(user_query, relevant_schemas)

        # Step 3: Generate SQL using Gemini
        print("Generating SQL query...")
        try:
            response = self.llm.invoke(prompt)
            sql_query = response.content.strip()

            # Clean up the response (remove markdown if present)
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.startswith("```"):
                sql_query = sql_query[3:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]

            sql_query = sql_query.strip()

            return {
                "sql_query": sql_query,
                "schemas_used": [s["table_name"] for s in relevant_schemas],
                "relevant_schemas": relevant_schemas,
                "error": None,
            }

        except Exception as e:
            return {
                "error": f"Error generating SQL: {str(e)}",
                "sql_query": None,
                "schemas_used": [],
            }

    def validate_sql_query(self, sql_query: str) -> Dict[str, Any]:
        """Validate SQL query using LLM.

        Args:
            sql_query: SQL query to validate

        Returns:
            Dictionary with validation result
        """
        validation_prompt = f"""You are a SQL expert. Validate the following SQL query for syntax and logical correctness.

SQL QUERY:
{sql_query}

INSTRUCTIONS:
1. Check for syntax errors
2. Verify logical correctness
3. Identify potential issues (missing JOINs, incorrect column references, etc.)
4. Respond with either "VALID" or describe the issues found

VALIDATION RESULT:"""

        try:
            response = self.llm.invoke(validation_prompt)
            validation_result = response.content.strip()

            is_valid = "VALID" in validation_result.upper() and "INVALID" not in validation_result.upper()

            return {
                "is_valid": is_valid,
                "validation_message": validation_result,
            }

        except Exception as e:
            return {
                "is_valid": False,
                "validation_message": f"Validation error: {str(e)}",
            }

    def process_query(
        self, user_query: str, validate: bool = True
    ) -> Dict[str, Any]:
        """Process user query end-to-end.

        Args:
            user_query: User's natural language question
            validate: Whether to validate SQL before returning

        Returns:
            Dictionary containing SQL query, validation, and metadata
        """
        # Generate SQL
        result = self.generate_sql_query(user_query)

        if result["error"]:
            return result

        # Optionally validate
        if validate:
            validation = self.validate_sql_query(result["sql_query"])
            result["validation"] = validation
        else:
            result["validation"] = {"is_valid": True, "validation_message": "Skipped"}

        return result
