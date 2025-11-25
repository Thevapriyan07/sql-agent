"""
Test SQL Generation Without Database Connection
This script generates SQL queries using your schema documentation files and Google Gemini.
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Gemini
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env file")

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

def load_schema_files():
    """Load all schema documentation files from the schemas folder."""
    schemas = {}
    schema_folder = "schemas"

    if not os.path.exists(schema_folder):
        raise FileNotFoundError(f"Schema folder not found: {schema_folder}")

    for filename in os.listdir(schema_folder):
        if filename.endswith('.txt'):
            filepath = os.path.join(schema_folder, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract schema name from filename
                schema_name = filename.replace('_schema.txt', '').replace('_', ' ').title()
                schemas[schema_name] = content

    return schemas

def identify_relevant_schemas(user_query, schemas):
    """Use simple keyword matching to identify relevant schemas."""
    query_lower = user_query.lower()
    relevant = []

    keywords_map = {
        'Customer': ['customer', 'request', 'complaint', 'service request'],
        'Permit': ['permit', 'building', 'construction', 'inspection', 'zoning'],
        'License': ['license', 'business license', 'rental', 'contractor'],
        'Code': ['code', 'violation', 'enforcement', 'compliance'],
        'Property': ['property', 'parcel', 'address', 'land']
    }

    for schema_name, keywords in keywords_map.items():
        if any(keyword in query_lower for keyword in keywords):
            if schema_name in schemas:
                relevant.append((schema_name, schemas[schema_name]))

    # If no match, return all schemas
    if not relevant:
        relevant = list(schemas.items())

    return relevant

def generate_sql_query(user_query, schemas):
    """Generate SQL query using Google Gemini and schema documentation."""

    print("\n" + "="*80)
    print("SQL QUERY GENERATION TEST")
    print("="*80)
    print(f"\nUser Question: {user_query}")
    print("\nIdentifying relevant schemas...")

    # Get relevant schemas
    relevant_schemas = identify_relevant_schemas(user_query, schemas)

    if not relevant_schemas:
        print("ERROR: No schemas found!")
        return None

    print(f"Using schemas: {', '.join([name for name, _ in relevant_schemas])}")

    # Build the prompt for Gemini
    prompt = f"""You are an expert SQL Server query generator.

USER QUESTION: {user_query}

RELEVANT DATABASE SCHEMAS:
"""

    for schema_name, schema_content in relevant_schemas:
        prompt += f"\n{'='*60}\n{schema_name.upper()} SCHEMA\n{'='*60}\n"
        prompt += schema_content

    prompt += """

INSTRUCTIONS:
1. Generate a syntactically correct Microsoft SQL Server query
2. Use only the tables/views and columns defined in the schemas above
3. Follow the query templates and examples provided in the schemas
4. Use appropriate JOINs, WHERE clauses, and aliases
5. Handle NULL dates with CAST(NULLIF(date_field, '1900-01-01') AS DATE)
6. Support case-insensitive searches with LIKE
7. Return ONLY the SQL query, no explanations

Generate the SQL query now:
"""

    print("\nGenerating SQL query with Google Gemini...")

    try:
        response = model.generate_content(prompt)
        sql_query = response.text.strip()

        # Clean up the response (remove markdown code blocks if present)
        if sql_query.startswith('```sql'):
            sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
        elif sql_query.startswith('```'):
            sql_query = sql_query.replace('```', '').strip()

        print("\n" + "="*80)
        print("GENERATED SQL QUERY")
        print("="*80)
        print(sql_query)
        print("="*80)

        return sql_query

    except Exception as e:
        print(f"\nERROR generating SQL: {str(e)}")
        return None

def interactive_mode(schemas):
    """Run in interactive mode for testing multiple queries."""
    print("\n" + "="*80)
    print("SQL QUERY GENERATION - INTERACTIVE MODE")
    print("="*80)
    print("\nType your questions in natural language.")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user_query = input("\nYour Question: ").strip()

        if user_query.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye!")
            break

        if not user_query:
            print("Please enter a question.")
            continue

        generate_sql_query(user_query, schemas)

def main():
    """Main function."""
    print("\n" + "="*80)
    print("SQL QUERY GENERATOR - TEST MODE")
    print("="*80)
    print("\nThis script tests SQL generation using your schema documentation files.")
    print("No database connection required!\n")

    # Load schema files
    print("Loading schema files from 'schemas' folder...")
    try:
        schemas = load_schema_files()
        print(f"Loaded {len(schemas)} schema files:")
        for schema_name in schemas.keys():
            print(f"  - {schema_name}")
    except Exception as e:
        print(f"ERROR loading schemas: {str(e)}")
        return

    # Test with example queries
    example_queries = [
        "Show all open customer requests",
        "List all building permits issued in 2024",
        "What are the pending inspections for electrical permits?"
    ]

    print("\n" + "="*80)
    print("TESTING WITH EXAMPLE QUERIES")
    print("="*80)

    for i, query in enumerate(example_queries, 1):
        print(f"\n\nExample {i} of {len(example_queries)}")
        generate_sql_query(query, schemas)

    print("\n" + "="*80)
    print("TEST COMPLETE!")
    print("="*80)
    print("\nTo test with your own questions, run:")
    print("  python test_sql_generation.py --interactive")
    print("\nOr modify the 'example_queries' list in the script.")

if __name__ == "__main__":
    main()
