import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import engine, Base  

from models.armazem import armazem
from models.categoria import categoria
from models.cliente import cliente
from models.entrega import entrega
from models.estoque import estoque
from models.fornecedor import fornecedor
from models.pedido import pedido, pedido_produto
from models.produto import produto
from models.transportadora import transportadora



async def init_db():
    """Função para criar as tabelas no banco de dados de forma assíncrona."""
    print("Tentando criar tabelas (assíncrono)...")
    try:
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("Tabelas criadas com sucesso (ou já existentes).")
    except Exception as e:
        print(f"Erro ao criar tabelas: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Define o que acontece na inicialização e finalização do FastAPI.
    """
    
    await init_db()
    yield
    print("Fechando conexão com o banco...")
    await engine.dispose() 


app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"Hello": "World"}
    