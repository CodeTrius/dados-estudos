# --- 1. Importar as bibliotecas necessárias ---
import pandas as pd
from sklearn.neural_network import MLPRegressor # <--- A REDE NEURAL
from sklearn.preprocessing import StandardScaler # <--- NECESSÁRIO PARA REDES NEURAIS
from sklearn.pipeline import make_pipeline # Para juntar o escalonamento com o modelo
from sklearn.metrics import r2_score, mean_absolute_error
import joblib
import os

# --- 2. Definir nome dos arquivos ---
dados_csv = "dados_analise_pvsystem.csv"
modelo_salvo = "modelo_rede_neural_ghi.joblib" 

# --- 3. Carregar e Preparar os Dados ---
print(f"Carregando dados de '{dados_csv}' para REDE NEURAL...")

if not os.path.exists(dados_csv):
    print(f"Erro: Arquivo '{dados_csv}' não encontrado.")
else:
    try:
        df = pd.read_csv(dados_csv)

        features_colunas = ['GHI_Irradiacao_Wh_m2_dia']
        target_coluna = 'Energia_kWh'

        X = df[features_colunas].values
        y = df[target_coluna]

        # --- 4. Criar e Treinar a Rede Neural ---
        print(f"Configurando a Rede Neural...")
        
        # Configuração da Rede:
        # hidden_layer_sizes=(100, 50): Duas camadas escondidas com 100 e 50 neurônios
        # activation='relu': A função de ativação padrão (Retificadora)
        # max_iter=2000: Damos mais tentativas para ela aprender (regressão linear é instantânea, rede não)
        mlp = MLPRegressor(hidden_layer_sizes=(100, 50), 
                           activation='relu', 
                           solver='adam', 
                           max_iter=2000, 
                           random_state=42)

        # Criamos um PIPELINE: Primeiro escala os dados, depois passa na rede
        # Isso é vital porque o GHI é alto (4000+) e a Energia é baixa (100-500)
        modelo_rede_neural = make_pipeline(StandardScaler(), mlp)

        print("Iniciando treinamento (isso pode levar alguns segundos)...")
        modelo_rede_neural.fit(X, y)
        print("Treinamento concluído.")

        # --- 5. Avaliar ---
        previsoes = modelo_rede_neural.predict(X)
        r2 = r2_score(y, previsoes)
        mae = mean_absolute_error(y, previsoes)
        
        print("\n--- Resultados da Rede Neural ---")
        print(f"R² Score: {r2:.4f}")
        print(f"Erro Médio Absoluto (MAE): {mae:.2f} kWh")
        
        print("\nOBS: Redes Neurais não geram uma fórmula simples (y=ax+b).")
        print("O conhecimento está distribuído nos pesos dos neurônios ocultos.")

        # --- 6. Salvar ---
        joblib.dump(modelo_rede_neural, modelo_salvo)
        print(f"\nModelo de Rede Neural salvo em '{modelo_salvo}'!")

    except Exception as e:
        print(f"Ocorreu um erro: {e}")