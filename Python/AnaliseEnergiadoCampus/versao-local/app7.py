import pandas as pd
import joblib
import os

# --- CONFIGURAÇÕES ---
arquivo_fronius = "dados_analise_fronius.csv"     # Seu arquivo novo
arquivo_modelo = "modelo_rede_neural_ghi.joblib"

# --- CARREGAR O MODELO ---
if not os.path.exists(arquivo_modelo):
    print("Erro: Modelo não encontrado. Treine o modelo primeiro!")
    exit()

print("Carregando modelo...")
modelo = joblib.load(arquivo_modelo)

# --- CARREGAR DADOS DO FRONIUS ---
print(f"Lendo dados de '{arquivo_fronius}'...")

try:
    # Carregar o CSV
    df = pd.read_csv(arquivo_fronius)

    # --- NOMES DAS COLUNAS (JÁ ATUALIZADOS PARA VOCÊ) ---
    coluna_ghi_real = 'GHI_Irradiacao_Wh_m2_dia'
    coluna_energia_real = 'Energia_kWh'

    # --- FAZER A PREVISÃO ---
    print("\nCalculando a eficiência...")
    
    # Pegar os dados de GHI
    ghi_dados = df[[coluna_ghi_real]].values
    
    # Prever a energia IDEAL
    df['Energia_Ideal_PVSyst'] = modelo.predict(ghi_dados)

    # --- CALCULAR EFICIÊNCIA ---
    if coluna_energia_real in df.columns:
        # Eficiência = (Real / Ideal) * 100
        df['Eficiencia_Percentual'] = (df[coluna_energia_real] / df['Energia_Ideal_PVSyst']) * 100
        
        # Mostrar os primeiros resultados na tela
        print("\n--- RESULTADOS DA ANÁLISE (Primeiros 10 dias) ---")
        colunas_para_mostrar = ['Data_Diaria', coluna_ghi_real, coluna_energia_real, 'Energia_Ideal_PVSyst', 'Eficiencia_Percentual']
        print(df[colunas_para_mostrar].head(10).to_string())
        
        # Calcular média
        media_eficiencia = df['Eficiencia_Percentual'].mean()
        print(f"\nEficiência Média do Período: {media_eficiencia:.2f}%")

        # Salvar em Excel para você enviar para seu chefe/cliente
        df.to_excel("relatorio_final_eficiencia.xlsx", index=False)
        print("\nRelatório completo salvo em 'relatorio_final_eficiencia.xlsx'")
        
    else:
        print("Coluna de energia real não encontrada.")

except Exception as e:
    print(f"\nOcorreu um erro: {e}")