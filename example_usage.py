"""Example usage of SQL RAG system."""
from schema_embedder import SchemaEmbedder
from sql_rag_agent import SQLRAGAgent
from database_handler import DatabaseHandler


def example_1_basic_query():
    """Example 1: Basic query with schema retrieval and SQL generation."""
    print("=" * 60)
    print("Example 1: Basic Query")
    print("=" * 60)

    # Initialize components
    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)

    # Query
    user_query = "Show me all customers from USA"

    # Generate SQL
    result = agent.process_query(user_query, validate=True)

    print(f"\nQuery: {user_query}")
    print(f"Relevant Tables: {', '.join(result['schemas_used'])}")
    print(f"\nGenerated SQL:")
    print(result["sql_query"])
    print(f"\nValidation: {result['validation']['validation_message']}")


def example_2_execute_query():
    """Example 2: Generate and execute SQL query."""
    print("\n" + "=" * 60)
    print("Example 2: Generate and Execute Query")
    print("=" * 60)

    # Initialize components
    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)
    db_handler = DatabaseHandler()

    # Query
    user_query = "What is the total revenue by product category?"

    # Generate SQL
    result = agent.process_query(user_query)

    if not result["error"]:
        print(f"\nQuery: {user_query}")
        print(f"\nGenerated SQL:")
        print(result["sql_query"])

        # Execute
        exec_result = db_handler.execute_query_safe(result["sql_query"])

        if exec_result["success"]:
            print(f"\nResults ({exec_result['row_count']} rows):")
            print(exec_result["data"])
        else:
            print(f"\nExecution Error: {exec_result['error']}")


def example_3_multiple_queries():
    """Example 3: Process multiple queries in sequence."""
    print("\n" + "=" * 60)
    print("Example 3: Multiple Queries")
    print("=" * 60)

    # Initialize components
    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)
    db_handler = DatabaseHandler()

    queries = [
        "How many customers do we have?",
        "What are the top 3 most expensive products?",
        "Show me customers who have placed more than 1 order",
        "What is the average order value?",
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n{i}. Query: {query}")

        result = agent.process_query(query)

        if not result["error"]:
            print(f"   SQL: {result['sql_query']}")

            exec_result = db_handler.execute_query_safe(result["sql_query"])

            if exec_result["success"] and exec_result["data"] is not None:
                print(f"   Result: {exec_result['row_count']} rows")
            else:
                print(f"   Execution: {exec_result.get('message', 'Success')}")


def example_4_schema_search():
    """Example 4: Test schema similarity search."""
    print("\n" + "=" * 60)
    print("Example 4: Schema Similarity Search")
    print("=" * 60)

    embedder = SchemaEmbedder()

    test_queries = [
        "customer information",
        "product prices",
        "order history",
        "sales data",
    ]

    for query in test_queries:
        print(f"\nQuery: '{query}'")
        schemas = embedder.search_similar_schemas(query, top_k=2)

        print("Relevant tables:")
        for schema in schemas:
            print(f"  - {schema['table_name']}")


def example_5_complex_join():
    """Example 5: Complex query with multiple joins."""
    print("\n" + "=" * 60)
    print("Example 5: Complex Query with Joins")
    print("=" * 60)

    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)
    db_handler = DatabaseHandler()

    # Complex query requiring multiple table joins
    user_query = (
        "Show me each customer's name, total number of orders, "
        "and total amount spent, ordered by total spent"
    )

    result = agent.process_query(user_query)

    if not result["error"]:
        print(f"\nQuery: {user_query}")
        print(f"\nTables Used: {', '.join(result['schemas_used'])}")
        print(f"\nGenerated SQL:")
        print(result["sql_query"])

        exec_result = db_handler.execute_query_safe(result["sql_query"])

        if exec_result["success"]:
            print(f"\nResults:")
            print(exec_result["data"])


def example_6_custom_top_k():
    """Example 6: Using custom number of schemas for retrieval."""
    print("\n" + "=" * 60)
    print("Example 6: Custom Schema Retrieval (top_k)")
    print("=" * 60)

    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)

    user_query = "Analyze sales performance"

    # Try with different top_k values
    for k in [1, 2, 3]:
        print(f"\nRetrieving top {k} schemas:")
        result = agent.generate_sql_query(user_query, top_k=k)

        if not result["error"]:
            print(f"Tables: {', '.join(result['schemas_used'])}")


def run_all_examples():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("SQL RAG System - Example Usage")
    print("=" * 60)

    try:
        example_1_basic_query()
        example_2_execute_query()
        example_3_multiple_queries()
        example_4_schema_search()
        example_5_complex_join()
        example_6_custom_top_k()

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError running examples: {str(e)}")
        print("\nMake sure you have:")
        print("1. Set up your .env file with GOOGLE_API_KEY")
        print("2. Created the sample database: python setup_sample_db.py")
        print("3. Built the vector store: python main.py --build")


if __name__ == "__main__":
    run_all_examples()
