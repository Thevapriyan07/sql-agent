"""
Simple Interactive SQL Query Generator
Ask questions in natural language and get SQL queries!
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

def load_schema_files():
    """Load all schema files."""
    schemas = {}
    schema_folder = "schemas"

    for filename in os.listdir(schema_folder):
        if filename.endswith('.txt'):
            filepath = os.path.join(schema_folder, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                schemas[filename.replace('_schema.txt', '')] = f.read()

    return schemas

def identify_relevant_schemas(user_query, schemas):
    """Find relevant schemas based on keywords."""
    query_lower = user_query.lower()
    relevant = []

    keywords_map = {
        'customer': ['customer', 'request', 'complaint', 'service'],
        'permit': ['permit', 'building', 'construction', 'inspection', 'zoning'],
        'license': ['license', 'business', 'rental', 'contractor'],
        'code': ['code', 'violation', 'enforcement', 'compliance'],
        'property': ['property', 'parcel', 'address', 'land']
    }

    for schema_name, keywords in keywords_map.items():
        if any(keyword in query_lower for keyword in keywords):
            if schema_name in schemas:
                relevant.append(schemas[schema_name])

    if not relevant:
        relevant = list(schemas.values())

    return relevant

def generate_sql(question, schemas):
    """Generate SQL from question."""
    relevant = identify_relevant_schemas(question, schemas)

    prompt = f"""You are an expert SQL Server query generator.

USER QUESTION: {question}

DATABASE SCHEMAS:
"""
    for schema in relevant:
        prompt += "\n" + schema + "\n"

    prompt += """

Generate a syntactically correct Microsoft SQL Server query. Return ONLY the SQL query, no explanations.
"""

    response = model.generate_content(prompt)
    sql = response.text.strip()

    # Clean markdown formatting
    if sql.startswith('```sql'):
        sql = sql.replace('```sql', '').replace('```', '').strip()
    elif sql.startswith('```'):
        sql = sql.replace('```', '').strip()

    return sql

def main():
    print("\n" + "="*70)
    print("SQL QUERY GENERATOR - INTERACTIVE MODE")
    print("="*70)
    print("\nAsk questions about your data in natural language!")
    print("Type 'exit' to quit\n")

    schemas = load_schema_files()
    print(f"Loaded {len(schemas)} schema files: {', '.join(schemas.keys())}\n")

    while True:
        question = input("Your Question: ").strip()

        if question.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye!")
            break

        if not question:
            continue

        print("\nGenerating SQL query...\n")
        print("="*70)

        try:
            sql = generate_sql(question, schemas)
            print(sql)
        except Exception as e:
            print(f"ERROR: {e}")

        print("="*70 + "\n")

if __name__ == "__main__":
    main()
