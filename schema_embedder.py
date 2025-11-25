"""Schema embedding and vector storage module."""
import json
import os
from typing import List, Dict, Any
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from sqlalchemy import create_engine, inspect, MetaData, Table
from config import Config


class SchemaEmbedder:
    """Handles schema extraction, embedding, and vector storage."""

    def __init__(self, database_url: str = None, vector_store_path: str = None):
        """Initialize schema embedder.

        Args:
            database_url: Database connection URL
            vector_store_path: Path to store vector database
        """
        self.database_url = database_url or Config.DATABASE_URL
        self.vector_store_path = vector_store_path or Config.VECTOR_STORE_PATH
        self.embedding_model = SentenceTransformer(Config.EMBEDDING_MODEL)

        # Create vector store directory if it doesn't exist
        os.makedirs(self.vector_store_path, exist_ok=True)

        self.index = None
        self.schema_metadata = []

    def extract_schema(self) -> List[Dict[str, Any]]:
        """Extract schema information from database.

        Returns:
            List of schema dictionaries containing table and column information
        """
        engine = create_engine(self.database_url)
        inspector = inspect(engine)

        schemas = []

        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            primary_keys = inspector.get_pk_constraint(table_name)
            foreign_keys = inspector.get_foreign_keys(table_name)

            # Create a detailed schema description
            schema_info = {
                "table_name": table_name,
                "columns": [],
                "primary_keys": primary_keys.get("constrained_columns", []),
                "foreign_keys": [],
            }

            for column in columns:
                schema_info["columns"].append(
                    {
                        "name": column["name"],
                        "type": str(column["type"]),
                        "nullable": column["nullable"],
                    }
                )

            for fk in foreign_keys:
                schema_info["foreign_keys"].append(
                    {
                        "constrained_columns": fk["constrained_columns"],
                        "referred_table": fk["referred_table"],
                        "referred_columns": fk["referred_columns"],
                    }
                )

            schemas.append(schema_info)

        engine.dispose()
        return schemas

    def create_schema_text(self, schema: Dict[str, Any]) -> str:
        """Convert schema dictionary to text for embedding.

        Args:
            schema: Schema dictionary

        Returns:
            Text representation of schema
        """
        text_parts = [f"Table: {schema['table_name']}"]

        # Add columns
        text_parts.append("Columns:")
        for col in schema["columns"]:
            nullable = "NULL" if col["nullable"] else "NOT NULL"
            text_parts.append(f"  - {col['name']} ({col['type']}) {nullable}")

        # Add primary keys
        if schema["primary_keys"]:
            text_parts.append(f"Primary Keys: {', '.join(schema['primary_keys'])}")

        # Add foreign keys
        if schema["foreign_keys"]:
            text_parts.append("Foreign Keys:")
            for fk in schema["foreign_keys"]:
                text_parts.append(
                    f"  - {', '.join(fk['constrained_columns'])} -> "
                    f"{fk['referred_table']}.{', '.join(fk['referred_columns'])}"
                )

        return "\n".join(text_parts)

    def embed_schemas(self, schemas: List[Dict[str, Any]]) -> np.ndarray:
        """Create embeddings for schemas.

        Args:
            schemas: List of schema dictionaries

        Returns:
            Numpy array of embeddings
        """
        schema_texts = [self.create_schema_text(schema) for schema in schemas]
        embeddings = self.embedding_model.encode(schema_texts)
        return np.array(embeddings).astype("float32")

    def build_vector_store(self):
        """Extract schemas, create embeddings, and build FAISS index."""
        print("Extracting database schemas...")
        schemas = self.extract_schema()

        if not schemas:
            raise ValueError("No schemas found in database")

        print(f"Found {len(schemas)} tables")

        print("Creating embeddings...")
        embeddings = self.embed_schemas(schemas)

        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)

        self.schema_metadata = schemas

        # Save to disk
        self.save_vector_store()

        print(f"Vector store built with {len(schemas)} schemas")

    def save_vector_store(self):
        """Save FAISS index and metadata to disk."""
        index_path = os.path.join(self.vector_store_path, "schema_index.faiss")
        metadata_path = os.path.join(self.vector_store_path, "schema_metadata.json")

        faiss.write_index(self.index, index_path)

        with open(metadata_path, "w") as f:
            json.dump(self.schema_metadata, f, indent=2)

        print(f"Vector store saved to {self.vector_store_path}")

    def load_vector_store(self):
        """Load FAISS index and metadata from disk."""
        index_path = os.path.join(self.vector_store_path, "schema_index.faiss")
        metadata_path = os.path.join(self.vector_store_path, "schema_metadata.json")

        if not os.path.exists(index_path) or not os.path.exists(metadata_path):
            raise FileNotFoundError(
                "Vector store not found. Please build it first using build_vector_store()"
            )

        self.index = faiss.read_index(index_path)

        with open(metadata_path, "r") as f:
            self.schema_metadata = json.load(f)

        print(f"Vector store loaded with {len(self.schema_metadata)} schemas")

    def search_similar_schemas(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """Search for schemas similar to the query.

        Args:
            query: User query in natural language
            top_k: Number of top results to return

        Returns:
            List of relevant schema dictionaries
        """
        if self.index is None:
            self.load_vector_store()

        top_k = top_k or Config.TOP_K_SCHEMAS

        # Embed the query
        query_embedding = self.embedding_model.encode([query]).astype("float32")

        # Search in FAISS
        distances, indices = self.index.search(query_embedding, top_k)

        # Get relevant schemas
        relevant_schemas = []
        for idx in indices[0]:
            if idx < len(self.schema_metadata):
                relevant_schemas.append(self.schema_metadata[idx])

        return relevant_schemas
