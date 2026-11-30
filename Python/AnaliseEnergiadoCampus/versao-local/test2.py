import os
import pandas as pd
import requests # Biblioteca para fazer chamadas de API
import joblib   # Biblioteca para carregar o modelo
import numpy as np
from io import StringIO # Para ler o CSV que vem da API

# -------------------------------------------------------------------
# CONFIGURAÇÃO - PREENCHA SUAS INFORMAÇÕES AQUI
# -------------------------------------------------------------------
API_KEY = os.environ["NREL_API_KEY"] # Obtenha em https://developer.nrel.gov/signup/
EMAIL = os.environ["NREL_EMAIL"]
NOME_COMPLETO = os.environ["NREL_FULL_NAME"]

# Localização (extraída do seu arquivo nsrdb_2024.csv)
LATITUDE = -23.54
LONGITUDE = -46.65
ANO = 2024 # Ano que queremos consultar
# -------------------------------------------------------------------

# 1. Carregar os modelos salvos
try:
    model = joblib.load('modelo_neural.joblib')
    scaler = joblib.load('scaler.joblib')
    print("Modelo 'modelo_neural.joblib' e 'scaler.joblib' carregados.")
except FileNotFoundError:
    print("Erro: Arquivos 'modelo_neural.joblib' ou 'scaler.joblib' não encontrados.")
    print("Certifique-se de executar o script de treinamento primeiro.")
    exit()

# 2. Montar e Executar a Chamada da API do NSRDB
# Vamos pedir os dados diários (interval=60 é horário, mas pediremos o 'summarization' diário)
# Atributos: ghi, dni, dhi
attributes = 'ghi,dni,dhi'
url_api = (
    f"https://developer.nrel.gov/api/nsrdb/v2/solar/psm3-download.csv?"
    f"api_key={API_KEY}"
    f"&names={ANO}"
    f"&lat={LATITUDE}&lon={LONGITUDE}"
    f"&interval=60" # Pedimos horário, mas...
    f"&utc=false"
    f"&full_name={NOME_COMPLETO.replace(' ', '+')}"
    f"&email={EMAIL}"
    f"&affiliation=IFSP"
    f"&reason=Analise+Academica"
    f"&attributes={attributes}"
    f"&leap_day=false"
)

print(f"\nBuscando dados da API do NSRDB para Lat {LATITUDE}, Lon {LONGITUDE}...")

try:
    # A API da NREL nos dá um link para o CSV. Precisamos de 2 requisições.
    # 1ª Requisição: Obter o link de download
    response = requests.get(url_api)
    response.raise_for_status() # Verifica se houve erro HTTP
    
    # A resposta é um JSON que contém o link de download
    download_url = response.json()['outputs']['csv']
    
    # 2ª Requisição: Baixar o CSV do link
    print("Link de download obtido. Baixando dados...")
    response_csv = requests.get(download_url)
    response_csv.raise_for_status()
    print("Dados baixados com sucesso.")

    # 3. Processar os dados da API
    # Os dados vêm com 2 linhas de cabeçalho. 'skiprows=2' pula elas.
    # 'StringIO' permite ao pandas ler o texto da resposta como se fosse um arquivo
    df_api = pd.read_csv(StringIO(response_csv.text), skiprows=2)
    
    # Converter para Wh/m²/dia (A API retorna em W/m², então GHI * 1 hora = Wh/m²)
    # Em seguida, somamos as 24h para ter o total diário.
    df_api['Data'] = pd.to_datetime(df_api[['Year', 'Month', 'Day']])
    df_diario = df_api.groupby('Data')[['GHI', 'DNI', 'DHI']].sum().reset_index()
    
    # Renomear colunas para bater com as do modelo (Wh/m²/dia)
    df_diario = df_diario.rename(columns={
        'GHI': 'GHI_Irradiacao_Wh_m2_dia',
        'DNI': 'DNI_Irradiacao_Wh_m2_dia',
        'DHI': 'DHI_Irradiacao_Wh_m2_dia'
    })

    # 4. Pegar o último dia disponível e fazer a previsão
    
    # Pegar a última linha (o dia mais recente)
    ultimo_dia = df_diario.iloc[[-1]] 
    
    data_previsao = ultimo_dia['Data'].dt.date.values[0]
    
    # Preparar os dados para o modelo (GHI, DNI, DHI)
    features_para_prever = ultimo_dia[['GHI_Irradiacao_Wh_m2_dia', 'DNI_Irradiacao_Wh_m2_dia', 'DHI_Irradiacao_Wh_m2_dia']]
    
    print("\nDados do último dia disponível na API:")
    print(features_para_prever.to_string(index=False))
    
    # 5. Fazer a Previsão Automática
    
    # A) Aplicar o Scaler (o "tradutor")
    dados_novos_scaled = scaler.transform(features_para_prever)
    
    # B) Aplicar o Modelo (o "cérebro")
    previsao_kwh = model.predict(dados_novos_scaled)
    
    print("\n#####################################################")
    print("  PREVISÃO AUTOMÁTICA DA REDE NEURAL")
    print("#####################################################")
    print(f"Data da Previsão: {data_previsao}")
    print(f"Energia Prevista: {previsao_kwh[0]:.2f} kWh")
    print("#####################################################")


except requests.exceptions.RequestException as e:
    print(f"\nERRO AO CHAMAR A API: {e}")
    print("Verifique sua API_KEY, E-mail, Nome ou conexão com a internet.")
except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")