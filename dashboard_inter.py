import streamlit as st
import pandas as pd
import altair as alt
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager


from models.produto import Produto
from models.categoria import Categoria
from models.estoque import Estoque 





DATABASE_URL = "mysql+pymysql://root:12345@localhost:3308/supply" 
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@st.cache_data(ttl=600) 
def load_data():
    """
    Busca dados do banco e retorna um DataFrame do Pandas.
    Esta query é um EXEMPLO. Você DEVE ajustá-la aos seus models.
    """
    with get_db() as db:

        query = (
            select(
                Produto.id,
                Produto.nome.label("Nome do produto"),
                Categoria.nome.label("Categoria"),
                Estoque.quantidade.label("Quantidade em estoque"), 
                Estoque.estoque_minimo.label("Estoque mínimo"), 
                Produto.preco_minimo.label("Preço unitário")         
            )
            .join(Categoria, Produto.categoria_id == Categoria.id)
            .join(Estoque, Produto.id == Estoque.produto_id) 
        )
        
 
        df = pd.read_sql(query, engine)
        
      
        df['Abaixo do mínimo'] = df['Quantidade em estoque'] < df['Estoque mínimo']
        df['Valor em estoque'] = df['Quantidade em estoque'] * df['Preço unitário']
        return df


def highlight_low_stock(row):
    color = '#FFC7CE' if row['Abaixo do mínimo'] else ''
    return [f'background-color: {color}'] * len(row)




st.set_page_config(layout="wide", page_title="Dashboard de Estoque")
st.title("🛒 Dashboard de Gerenciamento de Estoque e supply chain")


try:
    df = load_data()


    st.sidebar.header("Filtros")
    

    all_categories = df['Categoria'].unique()
    selected_categories = st.sidebar.multiselect(
        "Filtrar por Categoria:",
        options=all_categories,
        default=all_categories
    )

    if selected_categories:
        df_filtered = df[df['Categoria'].isin(selected_categories)].copy()
    else:
        df_filtered = df.copy()


    st.header("Visão Geral")
    col1, col2 = st.columns(2)


    low_stock_count = df_filtered['Abaixo do mínimo'].sum()
    col1.metric(
        label="Produtos Abaixo do Mínimo",
        value=int(low_stock_count),
        help="Total de produtos onde o estoque atual é menor que o mínimo recomendado."
    )

    total_stock_value = df_filtered['Valor em estoque'].sum()
    col2.metric(
        label="Valor Total do Estoque (Filtrado)",
        value=f"R$ {total_stock_value:,.2f}",
        help="Soma do (Preço Unitário * Quantidade) para os produtos filtrados."
    )

   
    st.header("Detalhes dos Produtos")
    
 
    st.dataframe(
        df_filtered.style.apply(highlight_low_stock, axis=1),
        use_container_width=True,
        hide_index=True,
  
        column_order=(
            "ID", "Nome do produto", "Categoria", "Quantidade em estoque", 
            "Estoque mínimo", "Preço unitário", "Valor em estoque"
        ),
        column_config={
            "ID": "ID",
            "Preço unitário": st.column_config.NumberColumn(format="R$ %.2f"),
            "Valor em estoque": st.column_config.NumberColumn(format="R$ %.2f"),
        }
    )


    st.header("Estoque Atual vs. Mínimo")


    df_chart_data = df_filtered

    df_melted = df_chart_data.melt(
        id_vars=["Nome do produto"],
        value_vars=["Quantidade em estoque", "Estoque mínimo"],
        var_name="Tipo de Estoque",
        value_name="Quantidade"
    )

    chart = alt.Chart(df_melted).mark_bar().encode(
        x=alt.X('Nome do produto', sort=None, title='Produto'), 
        y=alt.Y('Quantidade', title='Quantidade'),           
        color='Tipo de Estoque',                             
        column=alt.Column('Nome do produto', header=alt.Header(titleOrient="bottom", labelOrient="bottom"), sort=None), 
        tooltip=['Nome do produto', 'Tipo de Estoque', 'Quantidade']
    ).interactive()

    st.altair_chart(chart, use_container_width=False) 

except Exception as e:
    st.error(f"Erro ao carregar os dados: {e}")
    st.warning("Verifique a conexão com o banco e a query SQLAlchemy.")