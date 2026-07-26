import os
import glob
from llama_index.core import Document, StorageContext
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from database import get_settings
import psycopg2

def get_db_connection_params():
    # Parse DB connection params from DATABASE_URL
    db_url = os.getenv("DATABASE_URL", "postgresql://raguser:ragpass@db:5432/ragdb")
    # Format: postgresql://username:password@host:port/database
    clean_url = db_url.replace("postgresql://", "")
    user_pass, host_port_db = clean_url.split("@")
    user, password = user_pass.split(":")
    host_port, db_name = host_port_db.split("/")
    host, port = host_port.split(":")
    return {
        "dbname": db_name,
        "user": user,
        "password": password,
        "host": host,
        "port": port
    }

def get_embedding_model(settings):
    provider = settings.get("embedding_provider", "ollama")
    model_name = settings.get("embedding_model", "nomic-embed-text")
    ollama_url = settings.get("ollama_url", "http://host.docker.internal:11434")
    api_key = settings.get("openai_api_key", "")

    if provider == "openai" and api_key:
        return OpenAIEmbedding(model=model_name, api_key=api_key)
    else:
        return OllamaEmbedding(model_name=model_name, base_url=ollama_url)

def ingest_documents():
    try:
        from docling.document_converter import DocumentConverter
    except ImportError as e:
        return {"status": "error", "message": f"Docling library error: {e}"}

    settings = get_settings()
    doc_dir = settings.get("gdrive_path", "/home/k/Downloads")
    
    if not os.path.exists(doc_dir):
        return {"status": "error", "message": f"Configured directory path does not exist: {doc_dir}"}

    pdf_files = glob.glob(os.path.join(doc_dir, "*.pdf"))
    if not pdf_files:
        return {"status": "success", "message": f"No PDF files found in directory: {doc_dir}"}

    # Initialize Docling Converter
    converter = DocumentConverter()
    documents = []

    for pdf_path in pdf_files:
        try:
            print(f"Docling: Processing {pdf_path}...")
            result = converter.convert(pdf_path)
            # Export to markdown to retain layout info
            markdown_content = result.document.export_to_markdown()
            
            # Create LlamaIndex Document with rich metadata
            metadata = {
                "file_name": os.path.basename(pdf_path),
                "file_path": pdf_path,
            }
            doc = Document(text=markdown_content, metadata=metadata)
            documents.append(doc)
            print(f"Docling: Successfully processed {pdf_path}")
        except Exception as e:
            print(f"Error processing {pdf_path} with Docling: {e}")

    if not documents:
        return {"status": "error", "message": "Failed to process any document."}

    # Initialize node splitter
    splitter = SentenceSplitter(chunk_size=1024, chunk_overlap=128)
    nodes = splitter.get_nodes_from_documents(documents)

    # Setup PGVectorStore
    db_params = get_db_connection_params()
    vector_store = PGVectorStore.from_params(
        host=db_params["host"],
        port=db_params["port"],
        database=db_params["dbname"],
        user=db_params["user"],
        password=db_params["password"],
        table_name="docling_embeddings",
        embed_dim=1536 if settings.get("embedding_provider") == "openai" else 768 # dynamic dimensions
    )

    embed_model = get_embedding_model(settings)
    
    # Process nodes: generate embeddings and add to vector store
    for node in nodes:
        node.embedding = embed_model.get_text_embedding(node.get_content(metadata_mode="all"))
    
    vector_store.add(nodes)

    return {
        "status": "success",
        "message": f"Successfully ingested {len(pdf_files)} PDF files, generating {len(nodes)} vector chunks."
    }
