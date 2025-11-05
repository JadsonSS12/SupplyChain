# seed.py
import asyncio
import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal, engine, Base

# Importa todas as classes dos modelos
from models.armazem.armazem import Armazem
from models.categoria.categoria import Categoria
from models.cliente.cliente import Cliente
from models.estoque.estoque import Estoque
from models.fornecedor.fornecedor import Fornecedor
from models.produto.produto import Produto
from models.categoria.categoria_produto import CategoriaProduto

# Inicializa o Faker para gerar dados em português do Brasil
fake = Faker('pt_BR')

# Conjunto para garantir a unicidade dos códigos de estoque
codigos_estoque_usados = set()

def gerar_codigo_unico():
    """Gera um código de estoque único."""
    while True:
        codigo = fake.bothify(text='??-####-??').upper()
        if codigo not in codigos_estoque_usados:
            codigos_estoque_usados.add(codigo)
            return codigo

async def carregar_dados_teste():
    """
    Função principal para limpar tabelas e carregar novos dados de teste.
    """
    print("Iniciando script de carga...")

    async with engine.begin() as conn:
        print("Limpando e recriando tabelas (DROP/CREATE)...")
        # Limpa tudo e recria do zero
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # --- 1. Criar dados independentes ---
            # (Categorias, Fornecedores, Clientes, Armazens)
            print("Criando dados independentes (Categorias, Fornecedores, Clientes, Armazens)...")

            def gerar_nome_categoria_seguro():
                """Gera um nome de categoria que respeita a constraint de 3+ caracteres."""
                while True:
                    nome = fake.word()
                    if len(nome) >= 3:
                        return nome.capitalize()

            categorias_list = [
                Categoria(
                    nome=gerar_nome_categoria_seguro(), 
                    descricao=fake.sentence(nb_words=5)
                )
                for _ in range(10)
            ]
            db.add_all(categorias_list)

            fornecedores_list = [
                Fornecedor(
                    nome=fake.company(), 
                    cpf_cnpj=fake.cnpj(), 
                    pais="Brasil",
                    estado=fake.state_abbr(), 
                    cidade=fake.city(), 
                    bairro=fake.bairro(), 
                    rua=fake.street_name(),
                    numero=fake.building_number(),
                    cep=fake.postcode()
                ) for _ in range(15)
            ]
            db.add_all(fornecedores_list)

            clientes_list = [
                Cliente(
                    nome=fake.name(), 
                    cpf_cnpj=fake.cpf(), 
                    limite_de_credito=random.uniform(1000, 15000),
                    # data_cadastro usa server_default=func.now()
                    pais="Brasil",
                    cep=fake.postcode(), 
                    estado=fake.state_abbr(), 
                    cidade=fake.city(), 
                    bairro=fake.bairro(), 
                    rua=fake.street_name(),
                    numero=fake.building_number(),
                ) for _ in range(30)
            ]
            db.add_all(clientes_list)

            armazens_list = [
                Armazem(
                    nome=f"Armazém {fake.city()}", 
                    pais="Brasil",
                    estado=fake.state_abbr(), 
                    cidade=fake.city(), 
                    bairro=fake.bairro(), 
                    rua=fake.street_name(),
                    numero=fake.building_number(),
                    cep=fake.postcode() 
                ) for _ in range(5)
            ]
            db.add_all(armazens_list)

            # Commit inicial para obter os IDs
            await db.commit()
            
            # Refresh para garantir que temos os IDs na sessão
            for item_list in [categorias_list, fornecedores_list, clientes_list, armazens_list]:
                for item in item_list:
                    await db.refresh(item)

            # --- 2. Criar Produtos ---
            # (Depende de Fornecedor e Categoria)
            print("Criando Produtos...")
            produtos_list = []
            for _ in range(100): # Criar 100 produtos
                preco = random.uniform(50, 2500)
                produto_obj = Produto(
                    nome=fake.bs(),
                    status=random.choice(["Disponível", "Indisponível", "Em Pedido"]),
                    preco_minimo=preco * random.uniform(0.7, 0.9),
                    preco_venda=preco,
                    data_garantia=fake.date_between(start_date='+1y', end_date='+3y') if random.choice([True, False]) else None,
                    # Associa a um fornecedor e uma categoria primária (obrigatórios)
                    fornecedor_id=random.choice(fornecedores_list).id,
                    categoria_id=random.choice(categorias_list).id
                )
                db.add(produto_obj)
                produtos_list.append(produto_obj)
            
            # Commit para obter IDs dos produtos
            await db.commit()
            
            for p in produtos_list:
                await db.refresh(p)

            # --- 3. Criar Estoques e Associações M2M ---
            # (Depende de Produto, Armazem, Categoria)
            print("Criando Estoques e Associações Categoria-Produto...")
            
            estoques_list = []
            associacoes_cat_prod_list = []
            
            # AVISO: Seus modelos Estoque.quantidade e Estoque.estoque_minimo
            # estão marcados como unique=True. Isso é incomum e pode falhar
            # se o random.randint gerar números repetidos.
            # Apenas 'codigo' está sendo forçado como único por este script.
            
            for produto in produtos_list:
                # Criar estoque para este produto em 1 a 3 armazéns
                armazens_selecionados = random.sample(armazens_list, k=random.randint(1, 3))
                for armazem in armazens_selecionados:
                    estoque_obj = Estoque(
                        armazem_id=armazem.id,
                        produto_id=produto.id,
                        quantidade=random.randint(0, 500),
                        codigo=gerar_codigo_unico(), # Garante unicidade
                        estoque_minimo=random.randint(10, 50)
                    )
                    estoques_list.append(estoque_obj)

                # Criar associações M2M (CategoriaProduto)
                # Associa o produto a 1 ou 2 categorias (além da primária)
                categorias_m2m = random.sample(categorias_list, k=random.randint(1, 2))
                for cat in categorias_m2m:
                    # Evita duplicar a categoria primária na tabela M2M
                    if cat.id != produto.categoria_id:
                        assoc = CategoriaProduto(
                            categoria_id=cat.id,
                            produto_id=produto.id
                        )
                        associacoes_cat_prod_list.append(assoc)

            db.add_all(estoques_list)
            db.add_all(associacoes_cat_prod_list)

            # Commit final
            await db.commit()
            print("Carga de dados de teste concluída com sucesso!")

        except Exception as e:
            await db.rollback()
            print(f"Erro durante a carga de dados: {e}")
            raise

if __name__ == "__main__":
    # Permite executar o script diretamente com: python seed.py
    print("Iniciando a operação de carga de dados assíncrona...")
    asyncio.run(carregar_dados_teste())