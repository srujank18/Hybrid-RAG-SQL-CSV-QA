# 🔍 Hybrid Q&A with SQL & RAG

A powerful Python application that combines SQL querying and RAG (Retrieval-Augmented Generation) to provide intelligent answers from CSV datasets and SQLite databases using natural language queries.

## ✨ Features

- **📁 File Upload**: Upload CSV files and SQLite databases through a web interface
- **🔍 Natural Language Queries**: Ask questions in plain English
- **🔄 Hybrid Querying**: Combines SQL and RAG for comprehensive answers
- **🛡️ SQL Safety**: Blocks destructive operations while allowing read queries
- **📊 Visual Results**: See SQL queries, table previews, and RAG context
- **📚 Session Management**: Track query history and export results
- **⚙️ Configurable**: Customize LLM models, temperature, and RAG settings
- **🎨 Modern UI**: Beautiful Streamlit interface with responsive design

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd Q&A-and-RAG-with-SQL-and-TabularData

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup Configuration

Run the configuration manager to set up your environment:

```bash
python config_manager.py
```

This will help you:
- Set up your Groq API key
- Configure LLM models and settings
- Create necessary directories
- Check requirements

### 3. Get Groq API Key

1. Visit [Groq Console](https://console.groq.com/keys)
2. Create an account and generate an API key
3. Use the config manager to set it up securely

### 4. Launch the Web Interface

```bash
streamlit run streamlit_app.py
```

The application will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Uploading Data

1. **CSV Files**: Simply drag and drop CSV files into the upload area
2. **SQLite Databases**: Upload `.db` or `.sqlite` files
3. **Multiple Files**: Upload multiple files at once
4. **Automatic Processing**: Files are automatically processed and made queryable

### Asking Questions

1. **Natural Language**: Type questions like:
   - "What are the top 5 customers by total sales?"
   - "Show me all employees hired in 2023"
   - "What's the average salary by department?"

2. **Query Strategies**:
   - **Hybrid**: Combines SQL and RAG (recommended)
   - **SQL**: Uses only SQL queries
   - **RAG**: Uses only RAG context

### Understanding Results

Each query returns:
- **🔧 Generated SQL**: The SQL query that was executed
- **📊 Data Preview**: Table format of the results
- **🔍 RAG Context**: Additional context from similar data
- **💡 Answer**: Natural language explanation of the results

## ⚙️ Configuration

### LLM Models

Available Groq models:
- `llama-3.3-70b-versatile` (default)
- `llama-3.1-8b-instant`
- `llama-3.1-70b-versatile`
- `mixtral-8x7b-32768`
- `gemma-7b-it`

### Settings

Edit `app_config.yml` to customize:
- **Temperature**: Controls response creativity (0.0-1.0)
- **RAG Collection**: Name for the vector database collection
- **Top-K**: Number of RAG context snippets to retrieve
- **Directories**: File storage locations

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │   File Upload   │    │   Query Engine  │
│   (Streamlit)   │◄──►│   (CSV/SQLite)  │◄──►│   (Hybrid)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Session Mgmt  │    │   SQLite DB     │    │   RAG Store     │
│   (History)     │    │   (Tables)      │    │   (ChromaDB)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🔧 Advanced Usage

### Command Line Interface

For advanced users, you can still use the original command-line interface:

```bash
python src/app.py
```

### Custom Prompts

Edit the system prompts in `app_config.yml`:

```yaml
llm_config:
  agent_llm_system_role: |
    Your custom prompt for SQL-based answers
  rag_llm_system_role: |
    Your custom prompt for RAG-based answers
```

### Database Schema

The system automatically generates schema information:

```sql
Table: customers
 - id (INTEGER)
 - name (TEXT)
 - email (TEXT)
 - created_at (TEXT)

Table: orders
 - id (INTEGER)
 - customer_id (INTEGER)
 - amount (REAL)
 - status (TEXT)
```

## 🛡️ Security Features

- **SQL Injection Protection**: All queries are validated
- **Destructive Operation Blocking**: DROP, DELETE, UPDATE, etc. are blocked
- **Read-Only by Default**: Only SELECT and PRAGMA operations allowed
- **Environment Variables**: API keys stored securely in `.env` files

## 📊 Example Queries

### Business Intelligence
- "What's our monthly revenue trend?"
- "Which products have the highest profit margin?"
- "Show customer retention rates by region"

### Data Analysis
- "Find outliers in sales data"
- "Calculate correlation between price and demand"
- "Group customers by purchase frequency"

### Exploratory Queries
- "What tables do we have?"
- "Show me the structure of the orders table"
- "What are the unique values in the status column?"

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**
   ```
   Error: GROQ_API_KEY not found
   ```
   Solution: Run `python config_manager.py` and set up your API key

2. **Import Errors**
   ```
   ModuleNotFoundError: No module named 'src'
   ```
   Solution: Ensure you're in the project root directory

3. **File Upload Issues**
   ```
   Error processing file
   ```
   Solution: Check file format and size limits

4. **Database Connection Error**
   ```
   Error connecting to database
   ```
   Solution: Ensure data directories exist and have write permissions

### Debug Mode

Enable debug logging by setting environment variable:
```bash
export STREAMLIT_LOG_LEVEL=debug
streamlit run streamlit_app.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io/) for the web framework
- [Groq](https://groq.com/) for the LLM API
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [SQLite](https://www.sqlite.org/) for database management

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the configuration
3. Open an issue on GitHub

---

**Happy Querying! 🎉**
