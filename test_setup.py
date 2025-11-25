"""Test script to verify SQL RAG system setup."""
import os
import sys


def check_env_file():
    """Check if .env file exists and has required variables."""
    print("Checking .env file...")

    if not os.path.exists(".env"):
        print("  ❌ .env file not found")
        print("  → Create .env from .env.example and add your GOOGLE_API_KEY")
        return False

    with open(".env", "r") as f:
        content = f.read()

    if "GOOGLE_API_KEY" not in content or "your_google_gemini_api_key" in content:
        print("  ❌ GOOGLE_API_KEY not configured in .env")
        print("  → Add your Google Gemini API key to .env file")
        return False

    print("  ✓ .env file configured")
    return True


def check_dependencies():
    """Check if required packages are installed."""
    print("\nChecking dependencies...")

    required_packages = [
        "langchain",
        "langchain_community",
        "langchain_google_genai",
        "google.generativeai",
        "faiss",
        "sentence_transformers",
        "sqlalchemy",
        "pandas",
        "dotenv",
    ]

    all_installed = True

    for package in required_packages:
        try:
            if package == "google.generativeai":
                __import__("google.generativeai")
            elif package == "dotenv":
                __import__("dotenv")
            else:
                __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ❌ {package} not installed")
            all_installed = False

    if not all_installed:
        print("\n  → Run: pip install -r requirements.txt")
        return False

    return True


def check_database():
    """Check if sample database exists."""
    print("\nChecking database...")

    if not os.path.exists("sample.db"):
        print("  ❌ sample.db not found")
        print("  → Run: python setup_sample_db.py")
        return False

    print("  ✓ sample.db exists")

    # Try to connect
    try:
        from database_handler import DatabaseHandler

        db = DatabaseHandler()
        if db.test_connection():
            print("  ✓ Database connection successful")
            return True
        else:
            print("  ❌ Cannot connect to database")
            return False
    except Exception as e:
        print(f"  ❌ Error connecting to database: {e}")
        return False


def check_vector_store():
    """Check if vector store exists."""
    print("\nChecking vector store...")

    if not os.path.exists("vector_store"):
        print("  ❌ vector_store directory not found")
        print("  → Run: python main.py --build")
        return False

    if not os.path.exists("vector_store/schema_index.faiss"):
        print("  ❌ FAISS index not found")
        print("  → Run: python main.py --build")
        return False

    if not os.path.exists("vector_store/schema_metadata.json"):
        print("  ❌ Schema metadata not found")
        print("  → Run: python main.py --build")
        return False

    print("  ✓ Vector store exists")
    return True


def test_api_key():
    """Test Google Gemini API key."""
    print("\nTesting Google Gemini API key...")

    try:
        from config import Config

        Config.validate()
        print("  ✓ API key configured")

        # Try a simple API call
        try:
            import google.generativeai as genai

            genai.configure(api_key=Config.GOOGLE_API_KEY)
            model = genai.GenerativeModel("gemini-pro")
            response = model.generate_content("Hello")
            print("  ✓ API key is valid")
            return True
        except Exception as e:
            print(f"  ❌ API key test failed: {e}")
            print("  → Check your GOOGLE_API_KEY in .env")
            return False

    except Exception as e:
        print(f"  ❌ Configuration error: {e}")
        return False


def test_full_workflow():
    """Test the complete workflow."""
    print("\nTesting full workflow...")

    try:
        from schema_embedder import SchemaEmbedder
        from sql_rag_agent import SQLRAGAgent
        from database_handler import DatabaseHandler

        # Test schema embedder
        print("  Testing schema embedder...")
        embedder = SchemaEmbedder()
        embedder.load_vector_store()
        print("    ✓ Schema embedder working")

        # Test SQL agent
        print("  Testing SQL agent...")
        agent = SQLRAGAgent(schema_embedder=embedder)
        result = agent.generate_sql_query("How many customers?", top_k=1)

        if result["error"]:
            print(f"    ❌ SQL generation failed: {result['error']}")
            return False

        print(f"    ✓ SQL generated: {result['sql_query'][:50]}...")

        # Test database handler
        print("  Testing database handler...")
        db = DatabaseHandler()
        exec_result = db.execute_query(result["sql_query"])

        if exec_result["success"]:
            print(f"    ✓ Query executed successfully")
            return True
        else:
            print(f"    ❌ Query execution failed: {exec_result['error']}")
            return False

    except Exception as e:
        print(f"  ❌ Workflow test failed: {e}")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("SQL RAG System - Setup Verification")
    print("=" * 60)

    checks = [
        ("Dependencies", check_dependencies),
        ("Environment File", check_env_file),
        ("Database", check_database),
        ("Vector Store", check_vector_store),
        ("API Key", test_api_key),
        ("Full Workflow", test_full_workflow),
    ]

    results = {}

    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print(f"\n❌ Error in {check_name}: {e}")
            results[check_name] = False

    # Summary
    print("\n" + "=" * 60)
    print("Setup Verification Summary")
    print("=" * 60)

    all_passed = True
    for check_name, passed in results.items():
        status = "✓ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check_name}")
        if not passed:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 All checks passed! Your setup is ready to use.")
        print("\nNext steps:")
        print("  python main.py --interactive")
        print("  or")
        print("  python example_usage.py")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nSetup steps:")
        print("  1. pip install -r requirements.txt")
        print("  2. Copy .env.example to .env and add your API key")
        print("  3. python setup_sample_db.py")
        print("  4. python main.py --build")
        print("  5. python test_setup.py")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
