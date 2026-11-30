# --- 1. Importar as bibliotecas necessárias ---
import pandas as pd
from sklearn.linear_model import LinearRegression  # Modelo de Regressão
from sklearn.metrics import r2_score # Para avaliar o modelo
import joblib # Para salvar o modelo treinado
import os # Para verificar se o arquivo existe

# --- 2. Definir nome dos arquivos ---
dados_csv = "dados_analise_pvsystem.csv"
# NOVO NOME para o modelo, para não confundir
modelo_salvo = "modelo_ideal_apenas_ghi.joblib" 

# --- 3. Carregar e Preparar os Dados ---
print(f"Carregando dados de '{dados_csv}'...")

if not os.path.exists(dados_csv):
    print(f"Erro: Arquivo '{dados_csv}' não encontrado.")
    print("Por favor, coloque o arquivo de dados na mesma pasta do script.")
else:
    try:
        # Carregar o dataset
        df = pd.read_csv(dados_csv)

        # --- ESTA É A MUDANÇA PRINCIPAL ---
        # Definir a 'feature' (entrada) e o 'target' (saída)
        # Usamos APENAS o GHI para prever a energia
        features_colunas = ['GHI_Irradiacao_Wh_m2_dia'] # <--- MUDANÇA AQUI
        target_coluna = 'Energia_kWh'

        # .values.reshape(-1, 1) é necessário pois o modelo espera um formato 2D
        X = df[features_colunas].values
        y = df[target_coluna]

        # --- 4. Treinar o Modelo de Regressão Linear ---
        print(f"Iniciando o treinamento com {len(X)} amostras (apenas GHI)...")
        
        # Criar a instância do modelo
        modelo_ideal_ghi = LinearRegression()
        
        # Treinar o modelo com TODOS os dados
        modelo_ideal_ghi.fit(X, y)

        print("Treinamento concluído.")

        # --- 5. Avaliar e Mostrar Resultados ---
        previsoes_treino = modelo_ideal_ghi.predict(X)
        r2 = r2_score(y, previsoes_treino)
        
        print("\n--- Resultados do Modelo (Apenas GHI) ---")
        print(f"Coeficiente R² (ajuste aos dados): {r2:.4f}")
        
        # Imprimir a "fórmula" simplificada
        coef = modelo_ideal_ghi.coef_[0] # Agora só temos um coeficiente
        intercept = modelo_ideal_ghi.intercept_
        
        print("\nFórmula aprendida pelo modelo:")
        print(f"Energia_Prevista = (GHI * {coef:.4f}) + {intercept:.4f}")

        # --- 6. Salvar o Modelo Treinado ---
        joblib.dump(modelo_ideal_ghi, modelo_salvo)
        
        print(f"\nModelo salvo com sucesso em '{modelo_salvo}'!")
        print("Este é o modelo correto para você usar com seus dados reais.")

    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")