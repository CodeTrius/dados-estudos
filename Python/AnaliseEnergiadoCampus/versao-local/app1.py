import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# --- Parâmetros Definitivos do Modelo de Regressão Múltipla ---
# (Esses valores são obtidos na Seção 13 do seu script)
INTERCEPTO_MULTI = 3.4485
COEF_GHI_MULTI = 0.006804
COEF_DNI_MULTI = -0.000229
COEF_DHI_MULTI = 0.004661

# 1. Carregar os Dados (Assumindo que você rodou o script completo e o df está pronto)
df = pd.read_csv('dados_analise_ia.csv')
df['Data_Diaria'] = pd.to_datetime(df['Data_Diaria']).dt.date

# 2. Recalcular a Previsão Múltipla
df['Energia_Prevista_Multi'] = (
    INTERCEPTO_MULTI +
    COEF_GHI_MULTI * df['GHI_Irradiacao_Wh_m2_dia'] +
    COEF_DNI_MULTI * df['DNI_Irradiacao_Wh_m2_dia'] +
    COEF_DHI_MULTI * df['DHI_Irradiacao_Wh_m2_dia']
)

# 3. Recalcular a Anomalia Final
df['Anomalia_Eficiencia_kWh_Multi'] = df['Energia_kWh'] - df['Energia_Prevista_Multi']

# 4. Análise dos Extremos Focada (Modelo Múltiplo)
df_anomalia_final = df.sort_values(by='Anomalia_Eficiencia_kWh_Multi', ascending=True)

print("\n\n#####################################################")
print("  LISTA DE PRIORIDADES DE MANUTENÇÃO (R² = 0.96)")
print("#####################################################")

print("\nTOP 5 PIORES DIAS (Perda de Eficiência Máxima):")
# Onde a produção real ficou muito abaixo do que o modelo de 96% previa
print(df_anomalia_final[['Data_Diaria', 'Energia_kWh', 'Anomalia_Eficiencia_kWh_Multi', 'GHI_Irradiacao_Wh_m2_dia']].head(5).to_string(index=False))

print("\nTOP 5 MELHORES DIAS (Super Eficiência):")
# Onde a produção real superou a previsão
print(df_anomalia_final[['Data_Diaria', 'Energia_kWh', 'Anomalia_Eficiencia_kWh_Multi', 'GHI_Irradiacao_Wh_m2_dia']].tail(5).sort_values(by='Anomalia_Eficiencia_kWh_Multi', ascending=False).to_string(index=False))