import argparse
from schema_embedder import SchemaEmbedder
from sql_rag_agent import SQLRAGAgent
from database_handler import DatabaseHandler


def build_vector_store():
    """Build vector store from database schemas."""
    print("=" * 60)
    print("Building Vector Store")
    print("=" * 60)

    embedder = SchemaEmbedder()
    embedder.build_vector_store()

    print("\nVector store built successfully!")


def query_database(user_query: str, execute: bool = True):
    """Process user query and optionally execute SQL.

    Args:
        user_query: User's natural language question
        execute: Whether to execute the generated SQL query
    """
    print("=" * 60)
    print("SQL RAG System - Query Processing")
    print("=" * 60)

    # Initialize components
    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)
    db_handler = DatabaseHandler()

    # Test database connection
    if not db_handler.test_connection():
        print("Error: Cannot connect to database")
        return

    # Process query
    result = agent.process_query(user_query, validate=True)

    if result["error"]:
        print(f"\nError: {result['error']}")
        return

    # Display results
    print(f"\nUser Query: {user_query}")
    print(f"\nRelevant Schemas: {', '.join(result['schemas_used'])}")
    print(f"\nGenerated SQL Query:")
    print("-" * 60)
    print(result["sql_query"])
    print("-" * 60)

    # Validation
    validation = result.get("validation", {})
    print(f"\nValidation: {validation.get('validation_message', 'N/A')}")

    # Execute if requested and valid
    if execute and validation.get("is_valid", False):
        print("\nExecuting query...")
        exec_result = db_handler.execute_query_safe(result["sql_query"])

        if exec_result["success"]:
            print(f"\nQuery executed successfully!")
            print(f"Rows returned: {exec_result['row_count']}")

            if exec_result["data"] is not None:
                print("\nResults:")
                print("-" * 60)
                if hasattr(exec_result["data"], "to_string"):
                    # DataFrame
                    print(exec_result["data"].to_string(index=False))
                else:
                    # List of dicts
                    for row in exec_result["data"][:10]:  # Show first 10 rows
                        print(row)
                print("-" * 60)
        else:
            print(f"\nError executing query: {exec_result['error']}")


def interactive_mode():
    """Run in interactive mode."""
    print("=" * 60)
    print("SQL RAG System - Interactive Mode")
    print("=" * 60)
    print("Type 'exit' or 'quit' to stop")
    print("Type 'help' for available commands")
    print("=" * 60)

    embedder = SchemaEmbedder()
    agent = SQLRAGAgent(schema_embedder=embedder)
    db_handler = DatabaseHandler()

    # Test database connection
    if not db_handler.test_connection():
        print("Error: Cannot connect to database")
        return

    while True:
        try:
            user_input = input("\nEnter your question: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            if user_input.lower() == "help":
                print("\nAvailable commands:")
                print("  - Ask any question about your database in natural language")
                print("  - 'exit' or 'quit' - Exit the program")
                print("  - 'help' - Show this help message")
                continue

            # Process query
            result = agent.process_query(user_input, validate=True)

            if result["error"]:
                print(f"\nError: {result['error']}")
                continue

            print(f"\nRelevant Tables: {', '.join(result['schemas_used'])}")
            print(f"\nGenerated SQL:")
            print(result["sql_query"])

            # Ask user if they want to execute
            execute = input("\nExecute this query? (y/n): ").strip().lower()

            if execute == "y":
                exec_result = db_handler.execute_query_safe(result["sql_query"])

                if exec_result["success"]:
                    print(f"\nRows returned: {exec_result['row_count']}")

                    if exec_result["data"] is not None:
                        print("\nResults:")
                        if hasattr(exec_result["data"], "to_string"):
                            print(exec_result["data"].to_string(index=False))
                        else:
                            for row in exec_result["data"][:20]:
                                print(row)
                else:
                    print(f"\nError: {exec_result['error']}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="SQL RAG System")
    parser.add_argument(
        "--build",
        action="store_true",
        help="Build vector store from database schemas",
    )
    parser.add_argument(
        "--query",
        type=str,
        help="Natural language query to process",
    )
    parser.add_argument(
        "--no-execute",
        action="store_true",
        help="Don't execute the generated SQL query",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode",
    )

    args = parser.parse_args()

    if args.build:
        build_vector_store()
    elif args.query:
        query_database(args.query, execute=not args.no_execute)
    elif args.interactive:
        interactive_mode()
    else:
        print("SQL RAG System")
        print("\nUsage:")
        print("  python main.py --build                    # Build vector store")
        print("  python main.py --query 'your question'    # Process a query")
        print("  python main.py --interactive              # Interactive mode")
        print("\nUse --help for more options")


if __name__ == "__main__":
    main()
