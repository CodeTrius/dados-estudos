from pathlib import Path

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
    arquivo = Path(__file__).with_name("dados_vendas.csv")

# --- FUNÇÃO PARA CARREGAR OS DADOS ---
@st.cache_data
def carregar_dados(arquivo_csv):
    data = pd.read_csv(arquivo_csv)

    if "Order Date" in data.columns:
        raw = data["Order Date"].astype("string").str.strip()
        dates = pd.to_datetime(raw, format="%d/%m/%Y", errors="coerce")
        iso = raw.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False)
        dates.loc[iso] = pd.to_datetime(raw.loc[iso], format="%Y-%m-%d", errors="coerce")
        data["Order Date"] = dates
        data["Month"] = dates.dt.strftime("%Y-%m")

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

def linhas_csv(mask):
    return ", ".join(str(index + 2) for index in mask[mask].index)


if "Order Date" in df:
    sem_data = df["Order Date"].isna()
    if sem_data.any():
        st.warning(f"Data ausente ou inválida nas linhas {linhas_csv(sem_data)}. "
                   "Essas vendas entram nos totais, mas ficam fora do gráfico mensal.")

erros_de_valor = False
for coluna in (coluna_vendas, coluna_lucro):
    if coluna is None:
        continue
    valores = pd.to_numeric(df[coluna], errors="coerce")
    invalidos = valores.isna() | valores.isin([float("inf"), float("-inf")])
    if invalidos.any():
        st.error(f"Corrija os valores da coluna {coluna} nas linhas {linhas_csv(invalidos)}.")
        erros_de_valor = True
    df[coluna] = valores

if erros_de_valor:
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
