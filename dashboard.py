import streamlit as st
import pandas as pd
import plotly.express as px

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Dashboard de Visualização de Dados",
    layout="wide",
    page_icon="📊"
)

st.title("📊 Dashboard de Visualização de Dados")
st.markdown("Explore e visualize seus dados de vendas de forma interativa.")
st.markdown("---")

# --- UPLOAD DO ARQUIVO CSV ---
arquivo = st.file_uploader("📂 Envie um arquivo CSV de vendas", type=["csv"])

if arquivo is None:
    st.info("👆 Faça o upload de um arquivo CSV para iniciar a análise.")
    st.stop()

# --- FUNÇÃO PARA CARREGAR OS DADOS ---
@st.cache_data
def carregar_dados(arquivo_csv):
    data = pd.read_csv(arquivo_csv)

    # Tenta converter datas automaticamente
    if "Order Date" in data.columns:
        try:
            data["Order Date"] = pd.to_datetime(data["Order Date"], format='%d/%m/%Y')
        except Exception:
            data["Order Date"] = pd.to_datetime(data["Order Date"], errors='coerce')
        data["Month"] = data["Order Date"].dt.to_period("M").astype(str)
    else:
        data["Month"] = None

    return data


# --- CARREGA OS DADOS ---
df = carregar_dados(arquivo)

st.write("🧾 **Colunas encontradas no arquivo:**", df.columns.tolist())

# --- DETECÇÃO AUTOMÁTICA DE NOMES DE COLUNAS ---
colunas_lucro = ["Lucro", "Profit", "Total Profit", "Profit ($)", "Profit Amount"]
colunas_venda = ["Sales", "Vendas", "Total Sales", "Sales Amount"]
colunas_categoria = ["Category", "Categoria"]
colunas_regiao = ["Region", "Região"]

def detectar_coluna(df, opcoes):
    for c in df.columns:
        if c.strip() in opcoes:
            return c
    return None

coluna_lucro = detectar_coluna(df, colunas_lucro)
coluna_vendas = detectar_coluna(df, colunas_venda)
coluna_categoria = detectar_coluna(df, colunas_categoria)
coluna_regiao = detectar_coluna(df, colunas_regiao)

# --- VERIFICA SE AS COLUNAS EXISTEM ---
if not all([coluna_vendas, coluna_categoria, coluna_regiao]):
    st.error("❌ O arquivo CSV precisa conter pelo menos colunas de vendas, categoria e região.")
    st.stop()

if coluna_lucro is None:
    st.warning("⚠️ Nenhuma coluna de lucro detectada — gráficos de lucro serão omitidos.")

# --- BARRA LATERAL (FILTROS) ---
st.sidebar.header("Filtros")

filtro_regiao = st.sidebar.multiselect(
    "Selecione a Região:",
    options=df[coluna_regiao].dropna().unique(),
    default=df[coluna_regiao].dropna().unique()
)

filtro_categoria = st.sidebar.multiselect(
    "Selecione a Categoria:",
    options=df[coluna_categoria].dropna().unique(),
    default=df[coluna_categoria].dropna().unique()
)

# --- APLICA OS FILTROS ---
df_filtrado = df[
    df[coluna_regiao].isin(filtro_regiao) &
    df[coluna_categoria].isin(filtro_categoria)
]

# --- MÉTRICAS PRINCIPAIS ---
total_vendas = df_filtrado[coluna_vendas].sum()
col1, col2 = st.columns(2)
with col1:
    st.metric("💰 Total de Vendas", f"US$ {total_vendas:,.2f}")

if coluna_lucro:
    total_lucro = df_filtrado[coluna_lucro].sum()
    with col2:
        st.metric("📈 Total de Lucro", f"US$ {total_lucro:,.2f}")

st.markdown("---")

# --- GRÁFICO 1: Vendas por Mês ---
if "Month" in df_filtrado.columns and df_filtrado["Month"].notna().any():
    vendas_por_mes = df_filtrado.groupby("Month")[coluna_vendas].sum().reset_index()
    fig_vendas_mes = px.line(
        vendas_por_mes,
        x="Month",
        y=coluna_vendas,
        title="<b>Vendas por Mês</b>",
        template="plotly_white"
    )
    st.plotly_chart(fig_vendas_mes, use_container_width=True)

# --- GRÁFICO 2: Vendas por Categoria ---
vendas_por_categoria = df_filtrado.groupby(coluna_categoria)[coluna_vendas].sum().reset_index()
fig_vendas_cat = px.bar(
    vendas_por_categoria,
    x=coluna_categoria,
    y=coluna_vendas,
    title="<b>Vendas por Categoria</b>",
    template="plotly_white"
)
st.plotly_chart(fig_vendas_cat, use_container_width=True)

# --- GRÁFICO 3: Lucro por Região ---
if coluna_lucro:
    lucro_por_regiao = df_filtrado.groupby(coluna_regiao)[coluna_lucro].sum().reset_index()
    fig_lucro_regiao = px.bar(
        lucro_por_regiao,
        x=coluna_regiao,
        y=coluna_lucro,
        title="<b>Lucro por Região</b>",
        color=coluna_regiao,
        template="plotly_white"
    )
    st.plotly_chart(fig_lucro_regiao, use_container_width=True)

# --- TABELA DETALHADA ---
st.markdown("### 🧾 Dados Detalhados")
st.dataframe(df_filtrado)
