import chromadb, os
from chromadb.config import Settings

def get_client(persist_directory: str):
    os.makedirs(persist_directory, exist_ok=True)
    return chromadb.PersistentClient(path=persist_directory, settings=Settings(allow_reset=False))

def get_or_create_collection(client, name: str):
    return client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})

def add_texts(collection, texts, metadatas=None, ids=None):
    n = len(texts)
    ids = ids or [f"id_{i}" for i in range(n)]
    metas = metadatas or [{} for _ in range(n)]
    collection.add(documents=texts, metadatas=metas, ids=ids)

def query(collection, query_text: str, top_k: int=3):
    res = collection.query(query_texts=[query_text], n_results=top_k)
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    return docs, metas
