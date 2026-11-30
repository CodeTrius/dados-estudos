import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
import calendar
import os

# --- 0. CONFIGURAÇÃO DOS ARQUIVOS ---
# Certifique-se de que estes nomes estão EXATOS com os arquivos na pasta
LISTA_ARQUIVOS_INVERSORES = [
    'Produção_IFSP-02_Relatório_mensal_2024_02.xlsx',
    'Produção_IFSP-03_Relatório_mensal_2024_02.xlsx',
    'Produção_IFSP-04_Relatório_mensal_2024_02.xlsx',
    'Produção_IFSP-05_Relatório_mensal_2024_02.xlsx',
]

# CONFIGURAÇÃO DE EXTRAPOLAÇÃO
QTD_TOTAL_SISTEMA = 5       
QTD_ARQUIVOS_DISPONIVEIS = len(LISTA_ARQUIVOS_INVERSORES) 
FATOR_CORRECAO = QTD_TOTAL_SISTEMA / QTD_ARQUIVOS_DISPONIVEIS if QTD_ARQUIVOS_DISPONIVEIS > 0 else 1

print(f"--- SISTEMA DE ANÁLISE ---")
print(f"Arquivos listados: {QTD_ARQUIVOS_DISPONIVEIS}")
print(f"Fator de correção aplicado: {FATOR_CORRECAO:.2f} (Simulando {QTD_TOTAL_SISTEMA} inversores)")

# --- INTERAÇÃO USUÁRIO ---
try:
    print("\n")
    # Se quiser fixar para testes, descomente as linhas abaixo e comente os inputs
    # ANO_ANALISE = 2024
    # MES_ANALISE = 2
    ANO_ANALISE = int(input("Digite o ANO da análise (ex: 2024): "))
    MES_ANALISE = int(input("Digite o MÊS da análise (1 a 12): "))
except ValueError:
    print("Erro: Digite apenas números.")
    exit()

# --- 1. TREINAMENTO DA REDE NEURAL (PVSYST - 75kW) ---
print("\n--- 1. TREINANDO IA (MODELO TEÓRICO 75kW) ---")
POTENCIA_MAX_AC_KW = 75.0
LIMIT_CLIPPING_W = POTENCIA_MAX_AC_KW * 1000

# Tenta carregar dados de treino
arquivo_treino_csv = '70kwppvsystem.xlsx - 70kWp.csv'
arquivo_treino_excel = '70kwppvsystem.xlsx'

if os.path.exists(arquivo_treino_csv):
    df_train = pd.read_csv(arquivo_treino_csv)
elif os.path.exists(arquivo_treino_excel):
    df_train = pd.read_excel(arquivo_treino_excel)
else:
    print("ERRO: Arquivo de treinamento (70kwppvsystem) não encontrado!")
    exit()

# Limpeza básica do treino
df_train = df_train[df_train['Irradiação Horizontal Total'] > 10]

scaler_GHI = 1200.0
scaler_Temp = 50.0
scaler_Power = 75000.0

X = df_train[['Irradiação Horizontal Total', 'Temperatura Ambiente']].values
y = df_train[['Energia Injetada na Rede']].values / scaler_Power
X_norm = X.copy()
X_norm[:, 0] = X_norm[:, 0] / scaler_GHI
X_norm[:, 1] = X_norm[:, 1] / scaler_Temp

model = Sequential()
model.add(Dense(32, input_dim=2, activation='relu'))
model.add(Dense(16, activation='relu'))
model.add(Dense(1, activation='linear'))
model.compile(loss='mse', optimizer='adam')
model.fit(X_norm, y, epochs=50, verbose=0)
print("IA Treinada com sucesso!")

# --- 2. PREVISÃO CLIMÁTICA (NSRDB) ---
print("\n--- 2. CALCULANDO EXPECTATIVA (NSRDB) ---")
arquivo_clima = 'nsrdb2024temp.csv'

if not os.path.exists(arquivo_clima):
    print(f"ERRO: Arquivo de clima '{arquivo_clima}' não encontrado.")
    exit()

df_nsrdb = pd.read_csv(arquivo_clima, skiprows=2)
df_nsrdb['datetime'] = pd.to_datetime(df_nsrdb[['Year', 'Month', 'Day', 'Hour', 'Minute']])

# Filtra Mês/Ano
mask_mes = (df_nsrdb['datetime'].dt.year == ANO_ANALISE) & (df_nsrdb['datetime'].dt.month == MES_ANALISE)
df_nsrdb_filtrado = df_nsrdb.loc[mask_mes].copy()

if 'Temperature' not in df_nsrdb_filtrado.columns:
    df_nsrdb_filtrado['Temperature'] = 25.0

# Previsão
X_real = df_nsrdb_filtrado[['GHI', 'Temperature']].values.copy()
X_real[:, 0] = X_real[:, 0] / scaler_GHI
X_real[:, 1] = X_real[:, 1] / scaler_Temp

pred_watts = np.clip(model.predict(X_real) * scaler_Power, 0, LIMIT_CLIPPING_W)
df_nsrdb_filtrado['Energia_Prevista_kWh'] = pred_watts / 1000.0 

# Soma Diária da IA
df_ia_diario = df_nsrdb_filtrado.groupby(df_nsrdb_filtrado['datetime'].dt.date)['Energia_Prevista_kWh'].sum().reset_index()
df_ia_diario.rename(columns={'datetime': 'Data_Chave'}, inplace=True)

# --- 3. LEITURA E PROCESSAMENTO DOS DADOS REAIS ---
print(f"\n--- 3. LENDO DADOS DOS INVERSORES ---")

lista_dfs_inversores = []

for arquivo in LISTA_ARQUIVOS_INVERSORES:
    if not os.path.exists(arquivo):
        print(f"AVISO: Arquivo não encontrado: {arquivo} (Ignorado)")
        continue
        
    print(f"Lendo: {arquivo}...")
    try:
        # Lê o arquivo. Header=0 assume que a primeira linha é o cabeçalho.
        # Se for CSV, usa read_csv. Se for Excel, read_excel.
        if arquivo.lower().endswith('.csv'):
            df_temp = pd.read_csv(arquivo)
        else:
            df_temp = pd.read_excel(arquivo)

        # Remove a linha de unidades (geralmente é a linha de índice 0 se o header foi lido corretamente)
        # Verificamos se a coluna de data contém texto que não é data (ex: "[dd.MM.yyyy]")
        if df_temp.iloc[0,0] == '[dd.MM.yyyy]' or str(df_temp.iloc[0,1]).startswith('['):
             df_temp = df_temp.drop(0)

        # SELEÇÃO DE COLUNAS
        # Coluna 0: Data
        # Coluna 1: Energia do Inversor (A QUE QUEREMOS)
        col_data = df_temp.columns[0]
        col_energia = df_temp.columns[1] 

        # Converter Data
        df_temp['Data_Chave'] = pd.to_datetime(df_temp[col_data], dayfirst=True, errors='coerce').dt.date

        # Converter Energia (tratar vírgula se houver)
        df_temp['Energia_Inversor'] = df_temp[col_energia].astype(str).str.replace(',', '.').apply(pd.to_numeric, errors='coerce')

        # Filtrar pelo mês escolhido
        df_temp = df_temp[df_temp['Data_Chave'].apply(lambda x: x.month == MES_ANALISE if pd.notnull(x) else False)]
        df_temp = df_temp[df_temp['Data_Chave'].apply(lambda x: x.year == ANO_ANALISE if pd.notnull(x) else False)]

        # Remover dias sem dados
        df_temp = df_temp.dropna(subset=['Energia_Inversor', 'Data_Chave'])

        # Agrupar por dia (caso haja múltiplas entradas por dia)
        df_diario_inv = df_temp.groupby('Data_Chave')['Energia_Inversor'].sum().reset_index()
        
        lista_dfs_inversores.append(df_diario_inv)

    except Exception as e:
        print(f"ERRO CRÍTICO ao ler {arquivo}: {e}")

# Consolidação dos dados
if not lista_dfs_inversores:
    print("ERRO: Nenhum dado de inversor foi carregado corretamente.")
    exit()

# Junta tudo e soma
df_todos = pd.concat(lista_dfs_inversores)
df_soma_total = df_todos.groupby('Data_Chave')['Energia_Inversor'].sum().reset_index()

# APLICAÇÃO DO FATOR DE CORREÇÃO (Extrapolação)
df_soma_total['Energia_Real_Estimada_kWh'] = df_soma_total['Energia_Inversor'] * FATOR_CORRECAO

print(f"Processamento concluído. {len(df_soma_total)} dias encontrados.")

# --- 4. RELATÓRIO E GRÁFICO FINAL ---
# Junta Real vs Previsto
df_final = pd.merge(df_ia_diario, df_soma_total, on='Data_Chave', how='inner')

if df_final.empty:
    print("ATENÇÃO: Não houve interseção de datas entre a previsão (NSRDB) e os dados reais.")
    print("Verifique se o ANO e MÊS digitados coincidem com os dados nos arquivos.")
    print("Datas no arquivo Real:", df_soma_total['Data_Chave'].unique())
    exit()

# Calcula Eficiência
df_final['Eficiencia_%'] = (df_final['Energia_Real_Estimada_kWh'] / df_final['Energia_Prevista_kWh']) * 100

print("\n--- RELATÓRIO DIÁRIO (AMOSTRA) ---")
pd.options.display.float_format = '{:.2f}'.format
print(df_final[['Data_Chave', 'Energia_Prevista_kWh', 'Energia_Real_Estimada_kWh', 'Eficiencia_%']].head())

# Estatísticas Gerais
total_esperado = df_final['Energia_Prevista_kWh'].sum()
total_real_est = df_final['Energia_Real_Estimada_kWh'].sum()
eficiencia_media = (total_real_est / total_esperado) * 100

print(f"\n--- RESUMO DO MÊS {MES_ANALISE}/{ANO_ANALISE} ---")
print(f"Energia Esperada (IA):   {total_esperado:.2f} kWh")
print(f"Energia Real (Estimada): {total_real_est:.2f} kWh")
print(f"Performance Global:      {eficiencia_media:.2f}%")

# Gráfico
plt.figure(figsize=(12, 6))
plt.bar(df_final['Data_Chave'], df_final['Energia_Prevista_kWh'], label='Esperado (IA - 75kW)', color='lightgray', alpha=0.7)
plt.plot(df_final['Data_Chave'], df_final['Energia_Real_Estimada_kWh'], label=f'Real Estimado ({FATOR_CORRECAO}x)', color='green', marker='o', linewidth=2)

plt.title(f'Performance Fotovoltaica - {MES_ANALISE}/{ANO_ANALISE}\nEficiência Global: {eficiencia_media:.1f}%')
plt.ylabel('Energia Diária (kWh)')
plt.xlabel('Dia')
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

nome_arquivo_grafico = f'analise_solar_{ANO_ANALISE}_{MES_ANALISE}.png'
plt.savefig(nome_arquivo_grafico)
print(f"\nGráfico salvo com sucesso: {nome_arquivo_grafico}")
plt.show()