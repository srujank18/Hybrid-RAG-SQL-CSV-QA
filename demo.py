#!/usr/bin/env python3
"""
Demo script for Hybrid Q&A Application
Showcases the functionality with sample data
"""

import os
import pandas as pd
from src.config import load_config
from src.db_utils import connect, csv_to_table, get_schema_string
from src.rag_store import get_client, get_or_create_collection, add_texts
from src.hybrid_orchestrator import run_hybrid

def setup_demo_data():
    """Setup demo data in the database"""
    print("📊 Setting up demo data...")
    
    # Load configuration
    config = load_config()
    
    # Connect to database
    conn = connect(config.directories.uploaded_files_sqldb_directory)
    
    # Load sample CSV files
    sample_files = [
        ("sample_data/customers.csv", "customers"),
        ("sample_data/orders.csv", "orders")
    ]
    
    for file_path, table_name in sample_files:
        if os.path.exists(file_path):
            csv_to_table(conn, file_path, table_name)
            print(f"✅ Loaded {table_name} table")
        else:
            print(f"⚠️  Sample file not found: {file_path}")
    
    # Setup RAG collection
    client = get_client(config.directories.persist_directory)
    collection = get_or_create_collection(client, config.rag_config.collection_name)
    
    # Add data to RAG for each table
    tables = ["customers", "orders"]
    for table_name in tables:
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            texts = []
            metas = []
            ids = []
            
            for idx, row in df.astype(str).iterrows():
                text = f"TABLE={table_name} | " + ", ".join(f"{k}={v}" for k, v in row.items())
                texts.append(text)
                metas.append({"source": table_name, "row_index": idx, "table": table_name})
                ids.append(f"{table_name}_{idx}")
            
            if texts:
                add_texts(collection, texts, metas, ids)
                print(f"✅ Added {len(texts)} rows to RAG for {table_name}")
        except Exception as e:
            print(f"⚠️  Error adding {table_name} to RAG: {e}")
    
    return config, conn

def run_demo_queries(config, conn):
    """Run demo queries to showcase functionality"""
    print("\n🔍 Running demo queries...")
    print("=" * 50)
    
    demo_questions = [
        "How many customers do we have?",
        "What are the top 3 most expensive orders?",
        "Show me all orders from customers in the USA",
        "What's the total revenue from completed orders?",
        "Which customers have made multiple orders?"
    ]
    
    for i, question in enumerate(demo_questions, 1):
        print(f"\n❓ Question {i}: {question}")
        print("-" * 40)
        
        try:
            result = run_hybrid(
                question=question,
                llm_model=config.llm_config.engine,
                temperature=config.llm_config.temperature,
                db_path=config.directories.uploaded_files_sqldb_directory,
                chroma_path=config.directories.persist_directory,
                collection_name=config.rag_config.collection_name,
                top_k=config.rag_config.top_k,
                route_choice="hybrid"
            )
            
            print(f"🛣️  Route: {result.get('path', 'unknown').upper()}")
            
            if 'sql' in result and result['sql']:
                print(f"🔧 SQL: {result['sql']}")
            
            if 'table' in result and result['table']:
                print(f"📊 Data Preview:\n{result['table']}")
            
            print(f"💡 Answer: {result['answer']}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()

def show_schema(conn):
    """Display database schema"""
    print("📋 Database Schema:")
    print("=" * 30)
    schema = get_schema_string(conn)
    print(schema)

def main():
    """Main demo function"""
    print("🎯 Hybrid Q&A Application Demo")
    print("=" * 40)
    
    # Check if GROQ_API_KEY is set
    if not os.getenv("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY not set!")
        print("Please run: python config_manager.py")
        return
    
    try:
        # Setup demo data
        config, conn = setup_demo_data()
        
        # Show schema
        show_schema(conn)
        
        # Run demo queries
        run_demo_queries(config, conn)
        
        print("\n✅ Demo completed!")
        print("\n🚀 To try the web interface, run:")
        print("streamlit run streamlit_app.py")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()
