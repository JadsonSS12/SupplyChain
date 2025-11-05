import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator 


load_dotenv()


DB_PORT = os.getenv("DB_PORT", "3308")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


DATABASE_URL = f"mysql+asyncmy://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(
    DATABASE_URL,
    echo=True, 
    pool_pre_ping=True 
)


AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False 
)


Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]: 
    """
    Função de dependência que injeta uma sessão do banco 
    em cada rota/endpoint.
    Garante que a sessão seja sempre fechada, mesmo se um erro ocorrer.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            
            await session.rollback()
            raise
        finally:
           
            await session.close()