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
X_simple = df[['GHI_Irradiacao_Wh_m2_dia']]
X_multi = df[['GHI_Irradiacao_Wh_m2_dia', 'DNI_Irradiacao_Wh_m2_dia', 'DHI_Irradiacao_Wh_m2_dia']]
y = df['Energia_kWh']

# Dividir para Treinamento e Teste (para avaliação de performance)
X_train, X_test, y_train, y_test = train_test_split(X_simple, y, test_size=0.2, random_state=42)
X_train_multi, X_test_multi, y_train, y_test = train_test_split(X_multi, y, test_size=0.2, random_state=42)

# --- 3. TREINAMENTO DOS MODELOS ---

# Modelo Simples (para obter R2 e MAE de comparação)
modelo_simples = LinearRegression()
modelo_simples.fit(X_train, y_train)

# Modelo Simples Completo (para calcular anomalias na base completa)
modelo_simples_completo = LinearRegression()
modelo_simples_completo.fit(X_simple, y)

# Modelo Múltiplo (para obter os coeficientes finais - R² de 96%)
modelo_multi = LinearRegression()
modelo_multi.fit(X_multi, y) 


# --- 4. ANÁLISE DE PERFORMANCE SIMPLES ---
y_pred = modelo_simples.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("-" * 30)
print("Análise de Eficiência (Modelo Simples de IA)")
print(f"Coeficiente Angular (Slope): {modelo_simples.coef_[0]:.4f}")
print(f"Intercepto (Bias): {modelo_simples.intercept_:.4f}")
print("-" * 30)
print(f"Erro Médio Absoluto (MAE): {mae:.2f} kWh")
print(f"Coeficiente de Determinação (R2 Score): {r2:.4f}")
print("-" * 30)


# --- 5. ANÁLISE DE ANOMALIAS (REGRESSÃO SIMPLES) ---
COEF_SIMPLE = modelo_simples_completo.coef_[0]
INTERCEPTO_SIMPLE = modelo_simples_completo.intercept_

media_eficiencia = df['Energia_kWh_por_kWp'].mean()
print(f"\nEficiência Média (kWh/kWp) em Fevereiro: {media_eficiencia:.3f}")

# Cálculo da Produção Prevista (o que o sistema "deveria" produzir)
df['Producao_Prevista_kWh'] = (df['GHI_Irradiacao_Wh_m2_dia'] * COEF_SIMPLE) + INTERCEPTO_SIMPLE
df['Anomalia_Eficiencia_kWh'] = df['Energia_kWh'] - df['Producao_Prevista_kWh']

# Análise dos Extremos
df_anomalia = df[['Data_Diaria', 'Energia_kWh', 'Producao_Prevista_kWh', 'Anomalia_Eficiencia_kWh']].copy()
df_anomalia = df_anomalia.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True)

print("--- Análise de Anomalias de Eficiência (Fevereiro) ---")
print("\nTop 5 Piores Dias (Anomalia Negativa - Baixa Eficiência):")
print(df_anomalia.head(5).to_string(index=False))


# --- 6. VISUALIZAÇÕES E DADOS CLIMÁTICOS ---

# Visualização Regressão Simples
plt.figure(figsize=(10, 6))
plt.scatter(X_simple, y, color='blue', label='Dados Reais (kWh)')
plt.plot(X_simple, modelo_simples_completo.predict(X_simple), color='red', linewidth=2, label='Modelo de Regressão (IA)') 
plt.title('Produção de Energia vs. Irradiação Solar (GHI)')
plt.xlabel('Irradiação Horizontal Global (GHI) - Wh/m²')
plt.ylabel('Energia Produzida (kWh)')
plt.legend()
plt.grid(True)
plt.show()

# Visualização Eficiência kWh/kWp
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

# Visualização Anomalias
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


# Análise das Condições Climáticas nos Dias Extremos (Corrigido para sintaxe)
piores_dias = df.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True).head(5)
melhores_dias = df.sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).head(5)

print("\n--- Análise das Condições Climáticas nos Dias Extremos ---")
print("\nTop 5 Piores Dias (Onde o sistema falhou):")
print(piores_dias[['Data_Diaria', 'Anomalia_Eficiencia_kWh','GHI_Irradiacao_Wh_m2_dia', 'Temperatura_Media_C', 'Velocidade_Vento_Media_ms']].to_string(index=False))
print("\nTop 5 Melhores Dias (Onde o sistema superou o esperado):")
print(melhores_dias[['Data_Diaria', 'Anomalia_Eficiencia_kWh','GHI_Irradiacao_Wh_m2_dia', 'Temperatura_Media_C', 'Velocidade_Vento_Media_ms']].sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).to_string(index=False))


# --- 7. RESULTADOS E CÁLCULO MÚLTIPLO (RESOLVIDO) ---

INTERCEPTO_MULTI = modelo_multi.intercept_
COEF_GHI_MULTI = modelo_multi.coef_[0]
COEF_DNI_MULTI = modelo_multi.coef_[1]
COEF_DHI_MULTI = modelo_multi.coef_[2]

print("-" * 50)
print("Cálculo dos Parâmetros do Modelo de Regressão Múltipla:")
print("-" * 50)
print(f"INTERCEPTO (model.intercept_): {INTERCEPTO_MULTI:.4f}")
print(f"COEFICIENTE GHI (model.coef_[0]): {COEF_GHI_MULTI:.6f}")
print(f"COEFICIENTE DNI (model.coef_[1]): {COEF_DNI_MULTI:.6f}")
print(f"COEFICIENTE DHI (model.coef_[2]): {COEF_DHI_MULTI:.6f}")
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