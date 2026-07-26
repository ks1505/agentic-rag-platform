import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://raguser:ragpass@db:5432/ragdb")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    gdrive_path = Column(String(512), default="/home/k/Downloads")
    ollama_url = Column(String(256), default="http://host.docker.internal:11434")
    openai_api_key = Column(String(256), default="")
    openai_model = Column(String(128), default="gpt-4o")
    embedding_model = Column(String(128), default="nomic-embed-text")
    embedding_provider = Column(String(64), default="ollama") # 'ollama' or 'openai'
    llm_provider = Column(String(64), default="ollama") # 'ollama' or 'openai'
    arize_phoenix_url = Column(String(256), default="http://phoenix:6006")

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # Insert default settings if empty
    try:
        existing = db.query(Settings).first()
        if not existing:
            default_settings = Settings(id=1)
            db.add(default_settings)
            db.commit()
    except Exception as e:
        print(f"Error initializing settings: {e}")
        db.rollback()
    finally:
        db.close()

def get_settings():
    db = SessionLocal()
    try:
        settings = db.query(Settings).filter(Settings.id == 1).first()
        if not settings:
            settings = Settings(id=1)
            db.add(settings)
            db.commit()
            db.refresh(settings)
        return {
            "gdrive_path": settings.gdrive_path,
            "ollama_url": settings.ollama_url,
            "openai_api_key": settings.openai_api_key,
            "openai_model": settings.openai_model,
            "embedding_model": settings.embedding_model,
            "embedding_provider": settings.embedding_provider,
            "llm_provider": settings.llm_provider,
            "arize_phoenix_url": settings.arize_phoenix_url,
        }
    finally:
        db.close()

def update_settings(data: dict):
    db = SessionLocal()
    try:
        settings = db.query(Settings).filter(Settings.id == 1).first()
        if not settings:
            settings = Settings(id=1)
            db.add(settings)
        
        for k, v in data.items():
            if hasattr(settings, k) and v is not None:
                setattr(settings, k, v)
        db.commit()
        db.refresh(settings)
        return {
            "gdrive_path": settings.gdrive_path,
            "ollama_url": settings.ollama_url,
            "openai_api_key": settings.openai_api_key,
            "openai_model": settings.openai_model,
            "embedding_model": settings.embedding_model,
            "embedding_provider": settings.embedding_provider,
            "llm_provider": settings.llm_provider,
            "arize_phoenix_url": settings.arize_phoenix_url,
        }
    finally:
        db.close()
