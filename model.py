# models.py
import datetime
from sqlalchemy import (Column, Integer, String, Date, Decimal, 
                        ForeignKey, create_engine, Table, PrimaryKeyConstraint)
from sqlalchemy.orm import relationship, Mapped
from database import Base # Importe o 'Base' que criamos no database.py

# Tabela de Associação Muitos-para-Muitos: Fornecedor <-> Produto
fornecedor_produto_tabela = Table(
    'fornecedor_produto',
    Base.metadata,
    Column('id_fornecedor', Integer, ForeignKey('fornecedor.id_fornecedor'), primary_key=True), # [cite: 23]
    Column('id_produto', Integer, ForeignKey('produto.id_produto'), primary_key=True) # [cite: 24]
)

# Tabela de Associação Muitos-para-Muitos: Categoria <-> Produto
categoria_produto_tabela = Table(
    'categoria_produto',
    Base.metadata,
    Column('id_categoria', Integer, ForeignKey('categoria.id_categoria'), primary_key=True), # [cite: 52]
    Column('id_produto', Integer, ForeignKey('produto.id_produto'), primary_key=True) # [cite: 55]
)

class Cliente(Base):
    __tablename__ = 'cliente'
    id_cliente = Column(Integer, primary_key=True, index=True) # [cite: 71]
    cnpj_cpf = Column(String(14), unique=True, index=True) # [cite: 75]
    nome = Column(String(50)) # [cite: 78]
    rua = Column(String(20)) # [cite: 91]
    numero = Column(String(10)) # [cite: 90]
    bairro = Column(String(20)) # [cite: 89]
    cep = Column(String(8)) # [cite: 88]
    estado = Column(String(20)) # [cite: 85]
    limite_de_credito = Column(Decimal(11, 2)) # [cite: 86]
    data_de_cadastro = Column(Date, default=datetime.date.today) # [cite: 87]

    # Relacionamentos
    telefones = relationship("Telefone", back_populates="cliente")
    emails = relationship("Email", back_populates="cliente")
    pedidos = relationship("Pedido", back_populates="cliente")

class Telefone(Base):
    __tablename__ = 'telefone'
    numero = Column(String(11), primary_key=True) # [cite: 77]
    id_cliente = Column(Integer, ForeignKey('cliente.id_cliente')) # [cite: 79]
    
    # Relacionamento
    cliente = relationship("Cliente", back_populates="telefones")

class Email(Base):
    __tablename__ = 'email'
    email = Column(String(50), primary_key=True) # [cite: 82]
    id_cliente = Column(Integer, ForeignKey('cliente.id_cliente')) # [cite: 84]

    # Relacionamento
    cliente = relationship("Cliente", back_populates="emails")

class Armazem(Base):
    __tablename__ = 'armazem'
    id_armazem = Column(Integer, primary_key=True, index=True) # [cite: 2]
    nome = Column(String(50)) # [cite: 3]
    rua = Column(String(20)) # [cite: 4]
    numero = Column(String(5)) # [cite: 5]
    bairro = Column(String(20)) # [cite: 6]
    cep = Column(String(8)) # [cite: 7]
    
    # Relacionamento
    estoques = relationship("Estoque", back_populates="armazem")

class Categoria(Base):
    __tablename__ = 'categoria'
    id_categoria = Column(Integer, primary_key=True, index=True) # [cite: 13]
    nome = Column(String(30)) # [cite: 14]
    descricao = Column(String(50)) # [cite: 15]

    # Relacionamento M2M
    produtos = relationship("Produto", secondary=categoria_produto_tabela, back_populates="categorias")

class Fornecedor(Base):
    __tablename__ = 'fornecedor'
    id_fornecedor = Column(Integer, primary_key=True, index=True) # [cite: 26]
    cnpjcpf = Column(String(14), unique=True, index=True) # [cite: 28]
    nome = Column(String(50)) # [cite: 29]
    rua = Column(String(20)) # [cite: 30]
    numero = Column(String(5)) # [cite: 31]
    bairro = Column(String(20)) # [cite: 32]
    cep = Column(String(8)) # [cite: 33]
    pais = Column(String(15)) # [cite: 34]
    tipo = Column(String(15)) # [cite: 35]

    # Relacionamento M2M
    produtos = relationship("Produto", secondary=fornecedor_produto_tabela, back_populates="fornecedores")

class Produto(Base):
    __tablename__ = 'produto'
    id_produto = Column(Integer, primary_key=True, index=True) # [cite: 47]
    preco_venda_minima = Column(Decimal(10, 2)) # [cite: 53]
    preco_venda = Column(Decimal(10, 2)) # [cite: 57]
    status = Column(String(20)) # [cite: 60]
    data_de_garantia = Column(Date) # [cite: 62]
    
    # Relacionamentos
    traducoes = relationship("Traducao", back_populates="produto")
    estoques = relationship("Estoque", back_populates="produto")
    pedidos = relationship("ProdutoDoPedido", back_populates="produto") # M2M com dados extras
    fornecedores = relationship("Fornecedor", secondary=fornecedor_produto_tabela, back_populates="produtos")
    categorias = relationship("Categoria", secondary=categoria_produto_tabela, back_populates="produtos")

class Traducao(Base):
    __tablename__ = 'traducao'
    id_produto = Column(Integer, ForeignKey('produto.id_produto'), primary_key=True) # [cite: 66]
    idioma = Column(String(20), primary_key=True) # [cite: 67]
    nome_do_produto = Column(String(50)) # [cite: 70]
    descricao_do_produto = Column(String(200)) # [cite: 73]
    
    # Relacionamento
    produto = relationship("Produto", back_populates="traducoes")

class Estoque(Base):
    __tablename__ = 'estoque'
    id_estoque = Column(Integer, primary_key=True, index=True) # [cite: 9]
    id_armazem = Column(Integer, ForeignKey('armazem.id_armazem')) # [cite: 10]
    id_produto = Column(Integer, ForeignKey('produto.id_produto')) # [cite: 11]
    quantidade = Column(Integer) # [cite: 16]
    codigo = Column(String(9)) # [cite: 17]

    # Relacionamentos
    produto = relationship("Produto", back_populates="estoques")
    armazem = relationship("Armazem", back_populates="estoques")

class Transportadora(Base):
    __tablename__ = 'transportadora'
    id_transportadora = Column(Integer, primary_key=True, index=True) # [cite: 93]
    cnpj = Column(String(14), unique=True, index=True) # [cite: 98]
    nome = Column(String(30)) # [cite: 101]
    nome_fantasia = Column(String(50)) # [cite: 105]
    rua = Column(String(50)) # [cite: 123]
    numero = Column(String(10)) # [cite: 122]
    bairro = Column(String(30)) # [cite: 118]
    cep = Column(String(10)) # [cite: 110]

    # Relacionamentos
    emails_transportadora = relationship("EmailTransportadora", back_populates="transportadora")
    telefones_transportadora = relationship("TelefoneTransportadora", back_populates="transportadora")
    entregas = relationship("Entrega", back_populates="transportadora")

class EmailTransportadora(Base):
    __tablename__ = 'email_transportadora'
    email = Column(String(50), primary_key=True) # [cite: 100]
    id_transportadora = Column(Integer, ForeignKey('transportadora.id_transportadora')) # [cite: 103]
    
    # Relacionamento
    transportadora = relationship("Transportadora", back_populates="emails_transportadora")

class TelefoneTransportadora(Base):
    __tablename__ = 'telefone_transportadora'
    numero = Column(String(11), primary_key=True) # [cite: 116]
    id_transportadora = Column(Integer, ForeignKey('transportadora.id_transportadora')) # [cite: 120]
    
    # Relacionamento
    transportadora = relationship("Transportadora", back_populates="telefones_transportadora")

class Pedido(Base):
    __tablename__ = 'pedido'
    id_pedido = Column(Integer, primary_key=True, index=True) # [cite: 46]
    id_cliente = Column(Integer, ForeignKey('cliente.id_cliente')) # [cite: 50]
    status_pedido = Column(String(20)) # [cite: 59]
    modo_encomenda = Column(String(20)) # [cite: 106]
    data_pedido = Column(Date, default=datetime.date.today) # [cite: 107]
    preco_total = Column(Decimal(11, 2)) # [cite: 108]
    
    # Relacionamentos
    cliente = relationship("Cliente", back_populates="pedidos")
    entrega = relationship("Entrega", back_populates="pedido", uselist=False)
    produtos = relationship("ProdutoDoPedido", back_populates="pedido") # M2M com dados extras

class Entrega(Base):
    __tablename__ = 'entrega'
    id_entrega = Column(Integer, primary_key=True, index=True) # [cite: 96]
    id_transportadora = Column(Integer, ForeignKey('transportadora.id_transportadora')) # [cite: 104]
    id_pedido = Column(Integer, ForeignKey('pedido.id_pedido'), unique=True) # [cite: 109]
    prazo = Column(Date) # [cite: 112]
    preco = Column(Decimal(11, 2)) # [cite: 114]
    # Do texto descritivo (imagem):
    status_frete = Column(String(30))
    endereco_entrega = Column(String(200))
    
    # Relacionamentos
    transportadora = relationship("Transportadora", back_populates="entregas")
    pedido = relationship("Pedido", back_populates="entrega")

# Tabela de Associação M2M com dados extras (Preço e Quantidade)
class ProdutoDoPedido(Base):
    __tablename__ = 'produto_do_pedido'
    id_produto = Column(Integer, ForeignKey('produto.id_produto'), primary_key=True) # [cite: 45]
    id_pedido = Column(Integer, ForeignKey('pedido.id_pedido'), primary_key=True) # [cite: 49]
    preco = Column(Decimal(10, 2)) # [cite: 58]
    quantidade = Column(Integer) # [cite: 61]
    
    # Relacionamentos
    produto = relationship("Produto", back_populates="pedidos")
    pedido = relationship("Pedido", back_populates="produtos")