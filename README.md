# SQL RAG System with Google Gemini

A Retrieval-Augmented Generation (RAG) system for natural language to SQL query generation using Python, LangChain, Google Gemini, and FAISS vector database.

## Overview

This system allows users to ask questions in natural language and automatically generates SQL queries by:

1. **Schema Embedding**: Extracts database schemas and creates embeddings
2. **Vector Storage**: Stores schema embeddings in FAISS vector database
3. **Similarity Search**: Finds relevant schemas based on user query
4. **SQL Generation**: Uses Google Gemini LLM to generate SQL queries
5. **Query Execution**: Executes generated SQL and returns results

## Architecture

```
User Query (Natural Language)
    ↓
[Schema Embedder] → Similarity Search → Relevant Schemas
    ↓
[SQL RAG Agent] + Google Gemini → SQL Query Generation
    ↓
[Database Handler] → SQL Execution → Results
```

## Features

- **Schema Embedding**: Automatic extraction and embedding of database schemas
- **Vector Storage**: FAISS-based vector database for fast similarity search
- **Smart Schema Retrieval**: Finds most relevant tables for each query
- **LLM-Powered SQL Generation**: Uses Google Gemini for accurate SQL generation
- **Query Validation**: Optional SQL validation before execution
- **Safety Features**: Query limits and safe execution modes
- **Interactive Mode**: Chat-like interface for continuous querying
- **Flexible Database Support**: Works with any SQLAlchemy-supported database

## Project Structure

```
sql-agent/
├── config.py                 # Configuration management
├── schema_embedder.py        # Schema extraction and embedding
├── sql_rag_agent.py          # SQL generation using Gemini
├── database_handler.py       # SQL execution handler
├── main.py                   # Main application
├── setup_sample_db.py        # Sample database setup
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── README.md                 # Documentation
└── vector_store/             # FAISS vector database (created automatically)
    ├── schema_index.faiss    # FAISS index
    └── schema_metadata.json  # Schema metadata
```

## Installation

### 1. Clone or Download the Project

```bash
cd sql-agent
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and add your Google Gemini API key:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
DATABASE_URL=sqlite:///./sample.db
VECTOR_STORE_PATH=./vector_store
```

**Get Google Gemini API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy and paste it into your `.env` file

## Quick Start

### 1. Create Sample Database

```bash
python setup_sample_db.py
```

This creates a sample SQLite database with:
- **customers**: Customer information
- **products**: Product catalog
- **orders**: Order records
- **order_items**: Order line items

### 2. Build Vector Store

```bash
python main.py --build
```

This extracts database schemas, creates embeddings, and builds the FAISS vector store.

### 3. Query the Database

#### Single Query Mode

```bash
python main.py --query "Show me all customers from New York"
```

#### Interactive Mode

```bash
python main.py --interactive
```

Then ask questions:
```
Enter your question: How many orders did each customer place?
Enter your question: What are the top 5 most expensive products?
Enter your question: Show total revenue by product category
```

## Usage Examples

### Example 1: Customer Query

```bash
python main.py --query "List all customers who live in USA"
```

**Output:**
```
Relevant Tables: customers
Generated SQL:
SELECT * FROM customers WHERE country = 'USA'

Rows returned: 5
Results:
customer_id | first_name | last_name | email | city | country
1 | John | Doe | john.doe@email.com | New York | USA
...
```

### Example 2: Complex Query with JOIN

```bash
python main.py --query "Show me the total amount spent by each customer"
```

**Generated SQL:**
```sql
SELECT c.first_name, c.last_name, SUM(o.total_amount) as total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.first_name, c.last_name
ORDER BY total_spent DESC
```

### Example 3: Product Analysis

```bash
python main.py --query "What are the top selling products by quantity?"
```

**Generated SQL:**
```sql
SELECT p.product_name, SUM(oi.quantity) as total_quantity
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.product_id, p.product_name
ORDER BY total_quantity DESC
```

## Command Line Options

```bash
# Build vector store
python main.py --build

# Query database (with execution)
python main.py --query "your question here"

# Generate SQL without execution
python main.py --query "your question here" --no-execute

# Interactive mode
python main.py --interactive
```

## Configuration

Edit `config.py` to customize:

```python
# Embedding Model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Gemini Model
GEMINI_MODEL = "gemini-pro"

# Number of schemas to retrieve
TOP_K_SCHEMAS = 3
```

## Using with Your Own Database

### 1. Update Database URL

In `.env`:
```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/dbname

# SQLite
DATABASE_URL=sqlite:///./your_database.db
```

### 2. Rebuild Vector Store

```bash
python main.py --build
```

### 3. Start Querying

```bash
python main.py --interactive
```

## Advanced Usage

### Programmatic Usage

```python
from schema_embedder import SchemaEmbedder
from sql_rag_agent import SQLRAGAgent
from database_handler import DatabaseHandler

# Initialize components
embedder = SchemaEmbedder()
agent = SQLRAGAgent(schema_embedder=embedder)
db_handler = DatabaseHandler()

# Build vector store (first time only)
embedder.build_vector_store()

# Process query
result = agent.process_query("Show me all customers")

if not result["error"]:
    print(f"SQL Query: {result['sql_query']}")

    # Execute query
    exec_result = db_handler.execute_query(result["sql_query"])

    if exec_result["success"]:
        print(exec_result["data"])
```

### Custom Schema Retrieval

```python
# Search for relevant schemas
relevant_schemas = embedder.search_similar_schemas(
    query="customer orders",
    top_k=5
)

for schema in relevant_schemas:
    print(f"Table: {schema['table_name']}")
```

## How It Works

### 1. Schema Embedding

The system extracts database schemas including:
- Table names
- Column names and types
- Primary keys
- Foreign key relationships

These are converted to text and embedded using Sentence Transformers.

### 2. Vector Storage

Embeddings are stored in FAISS (Facebook AI Similarity Search) for fast retrieval.

### 3. Query Processing

When a user asks a question:
1. Question is embedded using the same model
2. Similarity search finds relevant schemas
3. Schemas + question are sent to Gemini
4. Gemini generates SQL query
5. Query is optionally validated
6. Query is executed on database

### 4. Result Presentation

Results are returned as pandas DataFrame or list of dictionaries.

## Troubleshooting

### Issue: API Key Error

```
ValueError: GOOGLE_API_KEY is required
```

**Solution**: Ensure your `.env` file has the correct API key:
```env
GOOGLE_API_KEY=your_actual_api_key
```

### Issue: Vector Store Not Found

```
FileNotFoundError: Vector store not found
```

**Solution**: Build the vector store first:
```bash
python main.py --build
```

### Issue: Database Connection Error

```
Error: Cannot connect to database
```

**Solution**: Check your `DATABASE_URL` in `.env` file and ensure the database exists.

### Issue: Import Errors

```
ModuleNotFoundError: No module named 'faiss'
```

**Solution**: Install all dependencies:
```bash
pip install -r requirements.txt
```

## Best Practices

1. **Build Vector Store First**: Always run `--build` before querying
2. **Rebuild After Schema Changes**: Rebuild vector store if database schema changes
3. **Use Specific Questions**: More specific questions generate better SQL
4. **Review Generated SQL**: Always review SQL before execution in production
5. **Set Query Limits**: Use `max_rows` parameter for large datasets
6. **Validate Queries**: Enable validation for production use

## Limitations

- Requires Google Gemini API key (paid service after free tier)
- SQL generation depends on LLM capabilities
- Complex queries may require refinement
- Schema changes require vector store rebuild

## Dependencies

- **LangChain**: LLM orchestration framework
- **Google Gemini**: LLM for SQL generation
- **FAISS**: Vector similarity search
- **Sentence Transformers**: Text embedding
- **SQLAlchemy**: Database abstraction
- **Pandas**: Data manipulation

## Future Enhancements

- [ ] Query history and caching
- [ ] Multi-turn conversations
- [ ] Query optimization suggestions
- [ ] Support for more LLM providers
- [ ] Web interface
- [ ] Query result visualization
- [ ] Natural language result explanation

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [Google Gemini API](https://ai.google.dev/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [SQLAlchemy Documentation](https://www.sqlalchemy.org/)

## Support

For issues and questions, please open an issue on the project repository.
