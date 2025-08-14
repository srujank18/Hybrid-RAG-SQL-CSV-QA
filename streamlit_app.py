import streamlit as st
import os
import tempfile
import pandas as pd
from datetime import datetime
import json
from typing import Dict, List, Any

# Import your existing modules
from src.config import load_config
from src.db_utils import (
    connect, load_folder_csvs, load_sqlite_db_into_conn, 
    upload_sqlite_db, get_schema_string, safe_execute,
    get_table_preview, get_all_tables, prepare_data_for_rag
)
from src.rag_store import get_client, get_or_create_collection, add_texts, query
from src.hybrid_orchestrator import run_hybrid

# Page configuration
st.set_page_config(
    page_title="Hybrid Q&A with SQL & RAG",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
    .code-block {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: 'Courier New', monospace;
        border: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'db_connection' not in st.session_state:
    st.session_state.db_connection = None
if 'rag_collection' not in st.session_state:
    st.session_state.rag_collection = None
if 'uploaded_tables' not in st.session_state:
    st.session_state.uploaded_tables = []
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'config' not in st.session_state:
    st.session_state.config = None

def load_configuration():
    """Load configuration from app_config.yml"""
    try:
        config = load_config()
        st.session_state.config = config
        return config
    except Exception as e:
        st.error(f"Error loading configuration: {e}")
        return None

def setup_database_connection():
    """Setup database connection based on configuration"""
    if st.session_state.config is None:
        return False
    
    try:
        db_path = st.session_state.config.directories.uploaded_files_sqldb_directory
        st.session_state.db_connection = connect(db_path)
        return True
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return False

def setup_rag_collection():
    """Setup RAG collection"""
    if st.session_state.config is None:
        return False
    
    try:
        chroma_path = st.session_state.config.directories.persist_directory
        collection_name = st.session_state.config.rag_config.collection_name
        client = get_client(chroma_path)
        st.session_state.rag_collection = get_or_create_collection(client, collection_name)
        return True
    except Exception as e:
        st.error(f"Error setting up RAG collection: {e}")
        return False

def process_csv_upload(uploaded_file):
    """Process uploaded CSV file"""
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            tmp_file_path = tmp_file.name
        
        # Load CSV into database
        table_name = os.path.splitext(uploaded_file.name)[0]
        from src.db_utils import csv_to_table
        csv_to_table(st.session_state.db_connection, tmp_file_path, table_name)
        
        # Clean up temp file
        os.unlink(tmp_file_path)
        
        # Prepare data for RAG
        texts, metas, ids = prepare_data_for_rag(st.session_state.db_connection, table_name)
        
        # Add to RAG collection
        if texts:
            add_texts(st.session_state.rag_collection, texts, metas, ids)
        
        st.session_state.uploaded_tables.append(table_name)
        return True, table_name
        
    except Exception as e:
        return False, str(e)

def process_sqlite_upload(uploaded_file):
    """Process uploaded SQLite database"""
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            tmp_file_path = tmp_file.name
        
        # Load tables from SQLite database
        tables = load_sqlite_db_into_conn(st.session_state.db_connection, tmp_file_path)
        
        # Clean up temp file
        os.unlink(tmp_file_path)
        
        # Prepare data for RAG for each table
        for table_name in tables:
            texts, metas, ids = prepare_data_for_rag(st.session_state.db_connection, table_name)
            if texts:
                add_texts(st.session_state.rag_collection, texts, metas, ids)
        
        st.session_state.uploaded_tables.extend(tables)
        return True, tables
        
    except Exception as e:
        return False, str(e)

def execute_query(question: str, route_choice: str = "hybrid"):
    """Execute hybrid query and return results"""
    try:
        config = st.session_state.config
        
        result = run_hybrid(
            question=question,
            llm_model=config.llm_config.engine,
            temperature=config.llm_config.temperature,
            db_path=config.directories.uploaded_files_sqldb_directory,
            chroma_path=config.directories.persist_directory,
            collection_name=config.rag_config.collection_name,
            top_k=config.rag_config.top_k,
            route_choice=route_choice
        )
        
        # Add to query history
        query_record = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'route': result.get('path', 'unknown'),
            'sql': result.get('sql', ''),
            'answer': result.get('answer', ''),
            'table_preview': result.get('table', ''),
            'context_snippets': result.get('context_snippets', [])
        }
        st.session_state.query_history.append(query_record)
        
        return result
        
    except Exception as e:
        st.error(f"Error executing query: {e}")
        return None

# Main application
def main():
    st.markdown('<h1 class="main-header">🔍 Hybrid Q&A with SQL & RAG</h1>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.markdown('<h3 class="sub-header">⚙️ Configuration</h3>', unsafe_allow_html=True)
        
        # Load configuration
        if st.button("Load Configuration"):
            config = load_configuration()
            if config:
                st.success("Configuration loaded successfully!")
        
        # Display current configuration
        if st.session_state.config:
            st.markdown('<div class="info-box">', unsafe_allow_html=True)
            st.write("**Current Configuration:**")
            st.write(f"LLM Model: {st.session_state.config.llm_config.engine}")
            st.write(f"Temperature: {st.session_state.config.llm_config.temperature}")
            st.write(f"RAG Collection: {st.session_state.config.rag_config.collection_name}")
            st.write(f"Top-K: {st.session_state.config.rag_config.top_k}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Setup connections
        if st.button("Setup Connections"):
            if setup_database_connection() and setup_rag_collection():
                st.success("Connections established!")
            else:
                st.error("Failed to setup connections")
        
        # Display uploaded tables
        if st.session_state.uploaded_tables:
            st.markdown('<div class="info-box">', unsafe_allow_html=True)
            st.write("**Uploaded Tables:**")
            for table in st.session_state.uploaded_tables:
                st.write(f"• {table}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<h3 class="sub-header">📁 Data Upload</h3>', unsafe_allow_html=True)
        
        # File upload section
        uploaded_files = st.file_uploader(
            "Upload CSV or SQLite files",
            type=['csv', 'db', 'sqlite'],
            accept_multiple_files=True,
            help="Upload CSV files or SQLite databases to make them queryable"
        )
        
        if uploaded_files and st.button("Process Uploads"):
            if st.session_state.db_connection is None:
                st.error("Please setup database connection first!")
            else:
                with st.spinner("Processing uploads..."):
                    for uploaded_file in uploaded_files:
                        if uploaded_file.name.lower().endswith('.csv'):
                            success, result = process_csv_upload(uploaded_file)
                            if success:
                                st.success(f"✅ CSV '{uploaded_file.name}' processed successfully!")
                            else:
                                st.error(f"❌ Error processing CSV '{uploaded_file.name}': {result}")
                        elif uploaded_file.name.lower().endswith(('.db', '.sqlite')):
                            success, result = process_sqlite_upload(uploaded_file)
                            if success:
                                st.success(f"✅ SQLite '{uploaded_file.name}' processed successfully!")
                            else:
                                st.error(f"❌ Error processing SQLite '{uploaded_file.name}': {result}")
        
        # Database schema display
        if st.session_state.db_connection:
            st.markdown('<h4>📊 Database Schema</h4>', unsafe_allow_html=True)
            schema = get_schema_string(st.session_state.db_connection)
            st.code(schema, language='sql')
            
            # Table previews
            tables = get_all_tables(st.session_state.db_connection)
            if tables:
                selected_table = st.selectbox("Select table to preview:", tables)
                if selected_table:
                    cols, rows = get_table_preview(st.session_state.db_connection, selected_table)
                    if cols and rows:
                        df = pd.DataFrame(rows, columns=cols)
                        st.dataframe(df, use_container_width=True)
    
    with col2:
        st.markdown('<h3 class="sub-header">❓ Natural Language Query</h3>', unsafe_allow_html=True)
        
        # Query input
        question = st.text_area(
            "Ask a question about your data:",
            height=100,
            placeholder="e.g., What are the top 5 customers by total sales?"
        )
        
        # Query options
        route_choice = st.selectbox(
            "Query Strategy:",
            ["hybrid", "sql", "rag"],
            help="Hybrid: Try SQL first, then enrich with RAG. SQL: Use only SQL queries. RAG: Use only RAG context."
        )
        
        if st.button("🔍 Execute Query", type="primary"):
            if not question.strip():
                st.warning("Please enter a question!")
            elif st.session_state.db_connection is None:
                st.error("Please setup database connection first!")
            else:
                with st.spinner("Processing your question..."):
                    result = execute_query(question, route_choice)
                    
                    if result:
                        # Display results
                        st.markdown('<h4>📋 Results</h4>', unsafe_allow_html=True)
                        
                        # Route information
                        route = result.get('path', 'unknown')
                        st.markdown(f'<div class="info-box">**Query Route:** {route.upper()}</div>', unsafe_allow_html=True)
                        
                        # SQL query (if available)
                        if 'sql' in result and result['sql']:
                            st.markdown('<h5>🔧 Generated SQL:</h5>', unsafe_allow_html=True)
                            st.code(result['sql'], language='sql')
                        
                        # Table preview (if available)
                        if 'table' in result and result['table']:
                            st.markdown('<h5>📊 Data Preview:</h5>', unsafe_allow_html=True)
                            st.text(result['table'])
                        
                        # RAG context (if available)
                        if 'context_snippets' in result and result['context_snippets']:
                            st.markdown('<h5>🔍 RAG Context:</h5>', unsafe_allow_html=True)
                            for i, snippet in enumerate(result['context_snippets'], 1):
                                st.markdown(f'<div class="code-block">**Snippet {i}:** {snippet[:200]}...</div>', unsafe_allow_html=True)
                        
                        # Final answer
                        st.markdown('<h5>💡 Answer:</h5>', unsafe_allow_html=True)
                        st.markdown(f'<div class="success-box">{result["answer"]}</div>', unsafe_allow_html=True)
    
    # Query history
    if st.session_state.query_history:
        st.markdown('<h3 class="sub-header">📚 Query History</h3>', unsafe_allow_html=True)
        
        # Display recent queries
        for i, query_record in enumerate(reversed(st.session_state.query_history[-5:]), 1):
            with st.expander(f"Query {i}: {query_record['question'][:50]}..."):
                col1, col2 = st.columns([1, 1])
                with col1:
                    st.write(f"**Timestamp:** {query_record['timestamp']}")
                    st.write(f"**Route:** {query_record['route']}")
                    if query_record['sql']:
                        st.code(query_record['sql'], language='sql')
                with col2:
                    st.write("**Answer:**")
                    st.write(query_record['answer'])
        
        # Export history
        if st.button("📥 Export Query History"):
            history_json = json.dumps(st.session_state.query_history, indent=2)
            st.download_button(
                label="Download JSON",
                data=history_json,
                file_name=f"query_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

if __name__ == "__main__":
    main()
