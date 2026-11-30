import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt

# 1. Carregar os dados limpos
df = pd.read_csv('dados_analise_ia.csv')

# Converter a coluna de data para datetime
df['Data_Diaria'] = pd.to_datetime(df['Data_Diaria']).dt.date

# 2. Preparação dos Dados para a IA
X = df[['GHI_Irradiacao_Wh_m2_dia']]
X_multi = df[['GHI_Irradiacao_Wh_m2_dia', 'DNI_Irradiacao_Wh_m2_dia', 'DHI_Irradiacao_Wh_m2_dia']]
y = df['Energia_kWh']

# Dividir em conjuntos de Treinamento e Teste
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train_multi, X_test_multi, y_train, y_test = train_test_split(X_multi, y, test_size=0.2, random_state=42)

# Modelo Múltiplo (Treinado no conjunto completo para coeficientes finais)
modelo_multi = LinearRegression()
modelo_multi.fit(X_multi, y)

# 3. Treinar o Modelo de Regressão Linear Simples (para R2 e MAE)
modelo_ia = LinearRegression()
modelo_ia.fit(X_train, y_train)

# Modelo Simples Completo (para cálculo de anomalias na base completa)
modelo_simples_completo = LinearRegression()
modelo_simples_completo.fit(X, y)

# 4. Avaliar o Modelo Simples
y_pred = modelo_ia.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("-" * 30)
print("Análise de Eficiência (Modelo Simples de IA)")
print(f"Coeficiente Angular (Slope): {modelo_ia.coef_[0]:.4f}")
print(f"Intercepto (Bias): {modelo_ia.intercept_:.4f}")
print("-" * 30)
print(f"Erro Médio Absoluto (MAE): {mae:.2f} kWh")
print(f"Coeficiente de Determinação (R2 Score): {r2:.4f}")
print("-" * 30)

# 6. Visualização e Análise de Eficiência (kWh/kWp)
plt.figure(figsize=(10, 6))
plt.scatter(X, y, color='blue', label='Dados Reais (kWh)')
plt.plot(X, modelo_simples_completo.predict(X), color='red', linewidth=2, label='Modelo de Regressão (IA)')
plt.title('Produção de Energia vs. Irradiação Solar (GHI)')
plt.xlabel('Irradiação Horizontal Global (GHI) - Wh/m²')
plt.ylabel('Energia Produzida (kWh)')
plt.legend()
plt.grid(True)
plt.show()

media_eficiencia = df['Energia_kWh_por_kWp'].mean()

plt.figure(figsize=(12, 6))
plt.bar(df['Data_Diaria'], df['Energia_kWh_por_kWp'], width=0.8, color='skyblue')
plt.axhline(media_eficiencia, color='red', linestyle='--', label=f'Média de Fevereiro: {media_eficiencia:.3f} kWh/kWp')
plt.title('Eficiência Diária (kWh/kWp) em Fevereiro')
plt.xlabel('Data')
plt.ylabel('kWh/kWp')
plt.xticks(rotation=45)
plt.legend()
plt.grid(axis='y', linestyle='--')
plt.tight_layout()
plt.show()

print(f"\nEficiência Média (kWh/kWp) em Fevereiro: {media_eficiencia:.3f}")

# 8. Cálculo da Anomalia (Modelo Simples)
df['Producao_Prevista_kWh'] = (df['GHI_Irradiacao_Wh_m2_dia'] * modelo_simples_completo.coef_[0]) + modelo_simples_completo.intercept_
df['Anomalia_Eficiencia_kWh'] = df['Energia_kWh'] - df['Producao_Prevista_kWh']

# 10. Análise dos Extremos (Modelo Simples)
df_anomalia = df[['Data_Diaria', 'Energia_kWh', 'Producao_Prevista_kWh', 'Anomalia_Eficiencia_kWh']].copy()
df_anomalia = df_anomalia.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True)

print("--- Análise de Anomalias de Eficiência (Fevereiro) ---")
print("\nTop 5 Piores Dias (Anomalia Negativa - Baixa Eficiência):")
print(df_anomalia.head(5).to_string(index=False))

# 11. Visualização das Anomalias
plt.figure(figsize=(12, 6))
anomalias = df['Anomalia_Eficiencia_kWh']
cores = ['red' if anomalia < 0 else 'green' for anomalia in anomalias]
plt.bar(df['Data_Diaria'], anomalias, color=cores)
plt.axhline(0, color='black', linewidth=0.8) 
plt.title('Anomalia de Eficiência Diária: Desvio em kWh (Fevereiro)')
plt.xlabel('Data')
plt.ylabel('Anomalia (Produção Real - Produção Prevista) [kWh]')
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--')
plt.tight_layout()
plt.show()

piores_dias = df.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True).head(5)
melhores_dias = df.sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).head(5)

print("\n--- Análise das Condições Climáticas nos Dias Extremos ---")
print("⚠️ Aviso: Colunas de Temperatura e Vento estão ausentes ou vazias no arquivo carregado.")
print("\nTop 5 Piores Dias (Onde o sistema falhou):")
print(piores_dias[['Data_Diaria', 'Anomalia_Eficiencia_kWh', 'GHI_Irradiacao_Wh_m2_dia']].to_string(index=False))
print("\nTop 5 Melhores Dias (Onde o sistema superou o esperado):")
print(melhores_dias[['Data_Diaria', 'Anomalia_Eficiencia_kWh', 'GHI_Irradiacao_Wh_m2_dia']].sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).to_string(index=False))


# --- 13. RESULTADOS E CÁLCULO MÚLTIPLO ---

INTERCEPTO_MULTI = modelo_multi.intercept_
COEF_GHI_MULTI = modelo_multi.coef_[0]
COEF_DNI_MULTI = modelo_multi.coef_[1]
COEF_DHI_MULTI = modelo_multi.coef_[2]

print("-" * 50)
print("Cálculo dos Parâmetros do Modelo de Regressão Múltipla:")
print("-" * 50)
print(f"INTERCEPTO: {INTERCEPTO_MULTI:.4f}")
print(f"COEFICIENTE GHI: {COEF_GHI_MULTI:.6f}")
print(f"COEFICIENTE DNI: {COEF_DNI_MULTI:.6f}")
print(f"COEFICIENTE DHI: {COEF_DHI_MULTI:.6f}")
print("-" * 50)

# CÁLCULO CORRIGIDO: Aplica a fórmula do modelo de 96% de R² no DataFrame
df['Energia_Prevista_Multi'] = (
    INTERCEPTO_MULTI +
    COEF_GHI_MULTI * df['GHI_Irradiacao_Wh_m2_dia'] +
    COEF_DNI_MULTI * df['DNI_Irradiacao_Wh_m2_dia'] +
    COEF_DHI_MULTI * df['DHI_Irradiacao_Wh_m2_dia']
)

# Cria a Anomalia do Modelo Múltiplo
df['Anomalia_Eficiencia_kWh_Multi'] = df['Energia_kWh'] - df['Energia_Prevista_Multi']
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
plt.figure(figsize=(12,6))
plt.bar(df['Data_Diaria'], df['Anomalia_Eficiencia_kWh_Multi'], color='orange')
plt.axhline(0, color='black', linestyle='--')
plt.title('Anomalia de Eficiência - Modelo Múltiplo')
plt.xlabel('Data')
plt.ylabel('Anomalia (kWh)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()