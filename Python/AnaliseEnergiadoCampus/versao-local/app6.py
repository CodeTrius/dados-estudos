# --- 1. Importar as bibliotecas ---
import joblib  # Para carregar o modelo
import numpy as np # Para criar dados de exemplo
import os # Para verificar se o arquivo existe

# --- 2. Definir nome do arquivo do modelo ---
modelo_salvo = "modelo_ideal_apenas_ghi.joblib"

# --- 3. Carregar o Modelo Treinado ---
print(f"Carregando o modelo de '{modelo_salvo}'...")

if not os.path.exists(modelo_salvo):
    print(f"Erro: Arquivo do modelo '{modelo_salvo}' não encontrado.")
    print("Certifique-se de que o arquivo está na mesma pasta.")
else:
    try:
        # Carregar o "cérebro" treinado
        modelo_carregado = joblib.load(modelo_salvo)
        
        print("Modelo carregado com sucesso!")

        # --- 4. USAR O MODELO PARA FAZER PREVISÕES ---
        
        #
        # ** EXEMPLO COM DADOS REAIS **
        # Substitua esta lista pelos dados de GHI do seu *sistema real*
        # Estes são apenas exemplos.
        #
        ghi_dados_reais = np.array([
            3376.64, # GHI do dia 1 (igual ao seu dado original)
            5000.00, # Um dia de sol forte
            1500.00, # Um dia mais nublado
            927.81   # GHI do dia 5
        ])
        
        # O modelo espera os dados em um formato 2D, então usamos .reshape(-1, 1)
        ghi_para_prever = ghi_dados_reais.reshape(-1, 1)

        # Fazer as previsões
        energia_ideal_prevista = modelo_carregado.predict(ghi_para_prever)

        print("\n--- Previsões de Energia Ideal ---")
        
        # Mostrar os resultados
        for i in range(len(ghi_dados_reais)):
            ghi_real = ghi_dados_reais[i]
            energia_ideal = energia_ideal_prevista[i]
            print(f"Para um GHI real de {ghi_real:.2f}, a energia IDEAL prevista é: {energia_ideal:.2f} kWh")
        
        print("\nPróximo passo: Compare estes valores ideais com a energia que seu sistema *realmente* gerou nesses dias.")

    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")