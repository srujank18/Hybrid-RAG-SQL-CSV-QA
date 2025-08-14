#!/usr/bin/env python3
"""
Configuration Manager for Hybrid Q&A System
This script helps users set up their environment and configuration.
"""

import os
import yaml
import getpass
from pathlib import Path

def create_env_file():
    """Create .env file with Groq API key"""
    env_path = Path(".env")
    
    if env_path.exists():
        print("⚠️  .env file already exists!")
        overwrite = input("Do you want to overwrite it? (y/N): ").lower()
        if overwrite != 'y':
            return
    
    print("\n🔑 Setting up Groq API Key")
    print("Get your API key from: https://console.groq.com/keys")
    
    api_key = getpass.getpass("Enter your Groq API key: ").strip()
    
    if not api_key:
        print("❌ API key cannot be empty!")
        return
    
    # Write to .env file
    with open(env_path, 'w') as f:
        f.write(f"GROQ_API_KEY={api_key}\n")
    
    print("✅ .env file created successfully!")
    print(f"📁 Location: {env_path.absolute()}")

def update_config():
    """Update app_config.yml with user preferences"""
    config_path = Path("app_config.yml")
    
    if not config_path.exists():
        print("❌ app_config.yml not found!")
        return
    
    # Load current config
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    print("\n⚙️  Configuration Options")
    print("=" * 40)
    
    # LLM Model selection
    print("\n🤖 LLM Model Options:")
    models = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "llama-3.1-70b-versatile",
        "mixtral-8x7b-32768",
        "gemma-7b-it"
    ]
    
    for i, model in enumerate(models, 1):
        current = " (current)" if model == config['llm_config']['engine'] else ""
        print(f"{i}. {model}{current}")
    
    model_choice = input(f"\nSelect model (1-{len(models)}) or press Enter to keep current: ").strip()
    if model_choice.isdigit() and 1 <= int(model_choice) <= len(models):
        config['llm_config']['engine'] = models[int(model_choice) - 1]
    
    # Temperature
    current_temp = config['llm_config']['temperature']
    temp_input = input(f"\n🌡️  Temperature (0.0-1.0, current: {current_temp}): ").strip()
    if temp_input:
        try:
            temp = float(temp_input)
            if 0.0 <= temp <= 1.0:
                config['llm_config']['temperature'] = temp
            else:
                print("❌ Temperature must be between 0.0 and 1.0")
        except ValueError:
            print("❌ Invalid temperature value")
    
    # RAG Collection name
    current_collection = config['rag_config']['collection_name']
    collection_input = input(f"\n📚 RAG Collection name (current: {current_collection}): ").strip()
    if collection_input:
        config['rag_config']['collection_name'] = collection_input
    
    # Top-K
    current_top_k = config['rag_config']['top_k']
    top_k_input = input(f"\n🔍 Top-K for RAG (current: {current_top_k}): ").strip()
    if top_k_input:
        try:
            top_k = int(top_k_input)
            if top_k > 0:
                config['rag_config']['top_k'] = top_k
            else:
                print("❌ Top-K must be greater than 0")
        except ValueError:
            print("❌ Invalid Top-K value")
    
    # Save updated config
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    
    print("\n✅ Configuration updated successfully!")

def create_directories():
    """Create necessary directories"""
    directories = [
        "data/csv_xlsx",
        "data/sql",
        "data/chroma"
    ]
    
    print("\n📁 Creating directories...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")

def check_requirements():
    """Check if all requirements are installed"""
    print("\n📦 Checking requirements...")
    
    try:
        import streamlit
        print("✅ Streamlit")
    except ImportError:
        print("❌ Streamlit - Run: pip install streamlit")
    
    try:
        import groq
        print("✅ Groq")
    except ImportError:
        print("❌ Groq - Run: pip install groq")
    
    try:
        import chromadb
        print("✅ ChromaDB")
    except ImportError:
        print("❌ ChromaDB - Run: pip install chromadb")
    
    try:
        import pandas
        print("✅ Pandas")
    except ImportError:
        print("❌ Pandas - Run: pip install pandas")
    
    try:
        import yaml
        print("✅ PyYAML")
    except ImportError:
        print("❌ PyYAML - Run: pip install pyyaml")

def main():
    print("🔧 Hybrid Q&A Configuration Manager")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. Set up Groq API key (.env file)")
        print("2. Update configuration (app_config.yml)")
        print("3. Create necessary directories")
        print("4. Check requirements")
        print("5. Run all setup steps")
        print("6. Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == '1':
            create_env_file()
        elif choice == '2':
            update_config()
        elif choice == '3':
            create_directories()
        elif choice == '4':
            check_requirements()
        elif choice == '5':
            print("\n🚀 Running all setup steps...")
            create_directories()
            create_env_file()
            update_config()
            check_requirements()
            print("\n✅ Setup complete!")
        elif choice == '6':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid option!")

if __name__ == "__main__":
    main()
