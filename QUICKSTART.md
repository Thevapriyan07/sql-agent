# Quick Start Guide - SQL RAG System

Get started with the SQL RAG system in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
DATABASE_URL=sqlite:///./sample.db
VECTOR_STORE_PATH=./vector_store
```

## Setup

### Step 3: Create Sample Database

```bash
python setup_sample_db.py
```

**Output:**
```
Sample database created successfully: sample.db

Database schema:
- customers (customer_id, first_name, last_name, email, phone, city, country)
- products (product_id, product_name, category, price, stock_quantity, supplier)
- orders (order_id, customer_id, order_date, total_amount, status)
- order_items (order_item_id, order_id, product_id, quantity, unit_price)
```

### Step 4: Build Vector Store

```bash
python main.py --build
```

**Output:**
```
Extracting database schemas...
Found 4 tables
Creating embeddings...
Vector store built with 4 schemas
```

## Usage

### Option 1: Single Query

```bash
python main.py --query "Show me all customers from New York"
```

### Option 2: Interactive Mode (Recommended)

```bash
python main.py --interactive
```

Then ask questions:
```
Enter your question: How many orders did each customer place?
Enter your question: What are the top 5 most expensive products?
Enter your question: exit
```

### Option 3: Run Examples

```bash
python example_usage.py
```

## Example Queries

Try these natural language questions:

### Simple Queries
- "Show me all customers"
- "List products that cost more than $100"
- "How many orders are pending?"

### Aggregation Queries
- "What is the total revenue?"
- "How many customers are from each country?"
- "What is the average product price?"

### Complex Queries with Joins
- "Show me each customer's total spending"
- "What are the top 5 best-selling products?"
- "List customers who have never placed an order"
- "Show me order details with customer and product information"

### Analytical Queries
- "What is the revenue by product category?"
- "Show me monthly sales trends"
- "Which customers have spent more than $500?"

## Command Reference

```bash
# Build/rebuild vector store
python main.py --build

# Single query with execution
python main.py --query "your question"

# Generate SQL without executing
python main.py --query "your question" --no-execute

# Interactive mode
python main.py --interactive

# Run example queries
python example_usage.py

# Create sample database
python setup_sample_db.py
```

## Troubleshooting

### Problem: API Key Error

**Error:** `ValueError: GOOGLE_API_KEY is required`

**Solution:**
1. Ensure `.env` file exists
2. Add your Google Gemini API key to `.env`

### Problem: Vector Store Not Found

**Error:** `FileNotFoundError: Vector store not found`

**Solution:**
```bash
python main.py --build
```

### Problem: No Results

**Issue:** Query returns no results

**Solution:**
- Make sure sample database has data
- Try running `python setup_sample_db.py` again
- Check if database file exists: `sample.db`

### Problem: Import Errors

**Error:** `ModuleNotFoundError`

**Solution:**
```bash
pip install -r requirements.txt
```

## Project Structure

```
sql-agent/
├── main.py                   # Main entry point
├── config.py                 # Configuration
├── schema_embedder.py        # Schema embedding
├── sql_rag_agent.py          # SQL generation
├── database_handler.py       # Database operations
├── setup_sample_db.py        # Sample DB creation
├── example_usage.py          # Usage examples
├── requirements.txt          # Dependencies
├── .env                      # Your config (create this)
└── vector_store/             # Created automatically
```

## Next Steps

1. **Try with your own database**: Update `DATABASE_URL` in `.env`
2. **Customize configuration**: Edit `config.py` for your needs
3. **Explore examples**: Run `python example_usage.py`
4. **Read full docs**: Check `README.md` for details

## Tips

- Use specific questions for better SQL generation
- Review generated SQL before execution
- Rebuild vector store after schema changes
- Use interactive mode for exploration

## Support

For issues, check:
- Full documentation: `README.md`
- Example code: `example_usage.py`
- LangChain docs: https://docs.langchain.com/
- Google Gemini docs: https://ai.google.dev/

---

**Need help?** Open an issue on the project repository!
