import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPRegressor
import joblib # Biblioteca para salvar/carregar modelos

print("Iniciando o processo de treinamento e salvamento...")

# 1. Carregar os dados
try:
    df = pd.read_csv('dados_analise_pvsystem.csv')
    print(f"Arquivo 'dados_analise_pvsystem.csv' carregado ({len(df)} registros).")
except FileNotFoundError:
    print("Erro: Arquivo 'dados_analise_pvsystem.csv' não encontrado.")
    print("Certifique-se que o CSV está na mesma pasta que este script.")
    exit()

# 2. Preparação dos Dados
features = ['GHI_Irradiacao_Wh_m2_dia', 'DNI_Irradiacao_Wh_m2_dia', 'DHI_Irradiacao_Wh_m2_dia']
target = 'Energia_kWh'

# Remover NaNs (linhas com dados faltantes)
cols_to_check = features + [target]
df_limpo = df.dropna(subset=cols_to_check)
print(f"Registros após remoção de NaNs: {len(df_limpo)}")

if len(df_limpo) < 10:
    print("Aviso: Poucos dados para um treinamento confiável.")

X = df_limpo[features]
y = df_limpo[target]

# 3. Escalonar (Normalizar) os Dados
# Treinamos o scaler com todos os dados disponíveis para criar o modelo final
scaler_X = StandardScaler()
X_scaled = scaler_X.fit_transform(X)
print("StandardScaler foi treinado com todos os dados.")

# 4. Treinar a Rede Neural
# Treinamos a rede neural com todos os dados escalonados
mlp = MLPRegressor(
    hidden_layer_sizes=(64, 32),
    activation='relu',
    solver='adam',
    max_iter=1000,
    random_state=42,
    early_stopping=False 
)

print("Iniciando treinamento final do MLPRegressor com todos os dados...")
mlp.fit(X_scaled, y)
print("Treinamento final concluído.")

# 5. Salvar o Modelo e o Scaler
model_filename = 'modelo_neural.joblib'
scaler_filename = 'scaler.joblib'

joblib.dump(mlp, model_filename)
joblib.dump(scaler_X, scaler_filename)

print("\n#####################################################")
print("  MODELO E SCALER SALVOS COM SUCESSO!")
print("#####################################################")
print(f"Modelo salvo como: {model_filename}")
print(f"Scaler salvo como: {scaler_filename}")
print("\nAgora você pode usar o script 'prever_com_api.py'.")