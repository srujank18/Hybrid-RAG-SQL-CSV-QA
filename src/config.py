from pydantic import BaseModel
import yaml, os


class Dirs(BaseModel):
    stored_csv_xlsx_directory: str
    sqldb_directory: str
    uploaded_files_sqldb_directory: str
    stored_csv_xlsx_sqldb_directory: str
    persist_directory: str
    chinook_db_path: str   


class LLMConfig(BaseModel):
    engine: str
    temperature: float
    agent_llm_system_role: str
    rag_llm_system_role: str

class RAGConfig(BaseModel):
    collection_name: str
    top_k: int

class AppConfig(BaseModel):
    directories: Dirs
    llm_config: LLMConfig
    rag_config: RAGConfig

def load_config(path="app_config.yml") -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return AppConfig(**data)
