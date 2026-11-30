import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch

try:
    df = pd.read_csv('dados_analise_fronius.csv')  # Dataset 1 (Fronius)
    df1 = pd.read_csv('dados_analise_pvsystem.csv')# Dataset 2 (PVsystem)
except FileNotFoundError as e:
    print(f"Erro ao encontrar ficheiro: {e}")
    exit()

if 'Data_Diaria' in df.columns:
    df['Data_Diaria'] = pd.to_datetime(df['Data_Diaria'])
    df = df[df['Data_Diaria'].dt.month == 2].copy()
if 'Data_Diaria' in df1.columns:
    df1['Data_Diaria'] = pd.to_datetime(df1['Data_Diaria'])
    df1 = df1[df1['Data_Diaria'].dt.month == 2].copy()

df['Data_Num'] = mdates.date2num(df['Data_Diaria'])
df1['Data_Num'] = mdates.date2num(df1['Data_Diaria'])

# MODELAGEM E ANÁLISE DE EFICIÊNCIA
X = df[['GHI_Irradiacao_Wh_m2_dia']]
y = df['Energia_kWh']
X1 = df1[['GHI_Irradiacao_Wh_m2_dia']]
y1 = df1['Energia_kWh']

# Divisão Treino/Teste
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train1, X_test1, y_train1, y_test1 = train_test_split(X1, y1, test_size=0.2, random_state=42)

modelo_ia = LinearRegression().fit(X_train, y_train)
modelo_ia1 = LinearRegression().fit(X_train1, y_train1)
modelo_simples_completo = LinearRegression().fit(X, y)
modelo_simples_completo1 = LinearRegression().fit(X1, y1)

# Avaliação
y_pred = modelo_ia.predict(X_test)
y_pred1 = modelo_ia1.predict(X_test1)
mae = mean_absolute_error(y_test, y_pred)
mae1 = mean_absolute_error(y_test1, y_pred1)
r2 = r2_score(y_test, y_pred)
r21 = r2_score(y_test1, y_pred1)

print("-" * 30)
print("Análise de Eficiência dataset FRONIUS")
print(f"Coeficiente Angular: {modelo_ia.coef_[0]:.4f} | Intercepto: {modelo_ia.intercept_:.4f}")
print(f"MAE: {mae:.2f} kWh | R2 Score: {r2:.4f}")
print("-" * 30)
print("Análise de Eficiência DataSet PVSYSTEM")
print(f"Coeficiente Angular: {modelo_ia1.coef_[0]:.4f} | Intercepto: {modelo_ia1.intercept_:.4f}")
print(f"MAE: {mae1:.2f} kWh | R2 Score: {r21:.4f}")
print("-" * 30)

plt.figure(figsize=(12, 8))
plt.scatter(X, y, color='blue', label='Dados Reais (Fronius)', alpha=0.7)
plt.plot(X, modelo_simples_completo.predict(X), color='navy', linestyle='--', linewidth=2, label='Regressão (Fronius)')
plt.scatter(X1, y1, color='green', label='Dados Reais (PVsystem)', alpha=0.7, marker='s')
plt.plot(X1, modelo_simples_completo1.predict(X1), color='darkgreen', linestyle='-.', linewidth=2, label='Regressão (PVsystem)')
plt.title('Produção de Energia vs. Irradiação Solar (GHI)')
plt.xlabel('Irradiação Horizontal Global (GHI) - Wh/m²')
plt.ylabel('Energia Produzida (kWh)')
plt.legend()
plt.grid(True)
plt.show()

media_eficiencia = df['Energia_kWh_por_kWp'].mean()
media_eficiencia1 = df1['Energia_kWh_por_kWp'].mean()

df_eff_merge = pd.merge(df[['Data_Diaria', 'Energia_kWh_por_kWp']], 
                        df1[['Data_Diaria', 'Energia_kWh_por_kWp']], 
                        on='Data_Diaria', how='inner', suffixes=('_fronius', '_pvsystem'))
df_eff_merge['Data_Num'] = mdates.date2num(df_eff_merge['Data_Diaria'])

bar_width = 0.35
plt.figure(figsize=(14, 7))
plt.bar(df_eff_merge['Data_Num'] - bar_width/2, df_eff_merge['Energia_kWh_por_kWp_fronius'], width=bar_width, color='skyblue', label='Fronius')
plt.bar(df_eff_merge['Data_Num'] + bar_width/2, df_eff_merge['Energia_kWh_por_kWp_pvsystem'], width=bar_width, color='salmon', label='PVsystem')
plt.axhline(media_eficiencia, color='blue', linestyle='--', linewidth=2, label=f'Média Fronius: {media_eficiencia:.3f}')
plt.axhline(media_eficiencia1, color='red', linestyle='--', linewidth=2, label=f'Média PVsystem: {media_eficiencia1:.3f}')

plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=1))
plt.title('Comparação de Eficiência Diária (kWh/kWp) em Fevereiro')
plt.xlabel('Data')
plt.ylabel('Eficiência (kWh/kWp)')
plt.xticks(rotation=45)
plt.legend()
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

df['Producao_Prevista_kWh'] = modelo_simples_completo.predict(X)
df['Anomalia_Eficiencia_kWh'] = df['Energia_kWh'] - df['Producao_Prevista_kWh']

df1['Producao_Prevista_kWh'] = modelo_simples_completo1.predict(X1)
df1['Anomalia_Eficiencia_kWh'] = df1['Energia_kWh'] - df1['Producao_Prevista_kWh']

df_anomalia = df[['Data_Diaria', 'Energia_kWh', 'Producao_Prevista_kWh', 'Anomalia_Eficiencia_kWh']].copy()
df_anomalia = df_anomalia.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True)
df_anomalia1 = df1[['Data_Diaria', 'Energia_kWh', 'Producao_Prevista_kWh', 'Anomalia_Eficiencia_kWh']].copy()
df_anomalia1 = df_anomalia1.sort_values(by='Anomalia_Eficiencia_kWh', ascending=True)

print("--- Análise de Anomalias de Eficiência (Fevereiro) FRONIUS ---")
print("\nTop 5 Piores Dias (Baixa Eficiência):")
print(df_anomalia.head(5).to_string(index=False))
print("\nTop 5 Melhores Dias (Alta Eficiência):")
print(df_anomalia.sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).head(5).to_string(index=False)) 
print(" -----------------  ")
print("--- Análise de Anomalias de Eficiência (Fevereiro) PVSYSTEM---")
print("\nTop 5 Piores Dias (Baixa Eficiência):")
print(df_anomalia1.head(5).to_string(index=False))
print("\nTop 5 Melhores Dias (Alta Eficiência):")
print(df_anomalia1.sort_values(by='Anomalia_Eficiencia_kWh', ascending=False).head(5).to_string(index=False)) 

df.sort_values('Data_Diaria', inplace=True)
df1.sort_values('Data_Diaria', inplace=True)

datas_num = mdates.date2num(df['Data_Diaria'])

plt.figure(figsize=(14, 7))
bar_width = 0.35

anomalias_df = df['Anomalia_Eficiencia_kWh']
cores_df = ['red' if x >= 0 else 'red' for x in anomalias_df]
plt.bar(datas_num - bar_width/2, anomalias_df, width=bar_width, color=cores_df, label='Fronius', alpha=0.7)

anomalias_df1 = df1['Anomalia_Eficiencia_kWh']
cores_df1 = ['green' if x >= 0 else 'green' for x in anomalias_df1]
plt.bar(datas_num + bar_width/2, anomalias_df1, width=bar_width, color=cores_df1, label='PVsystem', alpha=0.7)

plt.axhline(0, color='black', linewidth=1)
plt.title('Comparação de Anomalias Diárias de Produção (kWh) - Fevereiro', fontsize=14)
plt.xlabel('Data')
plt.ylabel('Anomalia (Real - Previsto) [kWh]')

legend_elements = [
    Patch(facecolor='green', edgecolor='black', alpha=0.7, label='PVsystem'),
    Patch(facecolor='red', edgecolor='black', alpha=0.7, label='Fronius'),
]
plt.legend(handles=legend_elements, loc='upper left', ncol=2)

plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=1))
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 8))
df_scatter = pd.merge(df[['Data_Diaria', 'Energia_kWh_por_kWp']], df1[['Data_Diaria', 'Energia_kWh_por_kWp']], on='Data_Diaria', how='inner')
plt.scatter(df_scatter['Energia_kWh_por_kWp_x'], df_scatter['Energia_kWh_por_kWp_y'], color='purple', alpha=0.7)
lim_max = max(df_scatter['Energia_kWh_por_kWp_x'].max(), df_scatter['Energia_kWh_por_kWp_y'].max())
plt.plot([0, lim_max], [0, lim_max], 'r--', label='Eficiência Igual (y=x)')

plt.title('Correlação de Eficiência: Fronius vs PVsystem')
plt.xlabel('Eficiência Fronius (kWh/kWp)')
plt.ylabel('Eficiência PVsystem (kWh/kWp)')
plt.legend()
plt.grid(True)
plt.axis('equal')
plt.show()

df_eff_merge['Diferenca_Percentual'] = ((df_eff_merge['Energia_kWh_por_kWp_fronius'] - df_eff_merge['Energia_kWh_por_kWp_pvsystem']) / df_eff_merge['Energia_kWh_por_kWp_pvsystem']) * 100

plt.figure(figsize=(14, 6))
plt.bar(df_eff_merge['Data_Diaria'], df_eff_merge['Diferenca_Percentual'], color=['red' if x < 0 else 'blue' for x in df_eff_merge['Diferenca_Percentual']])
plt.axhline(0, color='black', linewidth=1)
plt.title('Diferença Relativa Diária de Eficiência (Fronius vs PVsystem) [%]')
plt.xlabel('Data')
plt.ylabel('Diferença (%)')
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
plt.grid(axis='y', linestyle='--')
plt.show()

df_eff_merge = df_eff_merge.sort_values('Data_Diaria')
df_eff_merge['Acumulado_Fronius'] = df_eff_merge['Energia_kWh_por_kWp_fronius'].cumsum()
df_eff_merge['Acumulado_PVsystem'] = df_eff_merge['Energia_kWh_por_kWp_pvsystem'].cumsum()

plt.figure(figsize=(14, 7))
plt.plot(df_eff_merge['Data_Diaria'], df_eff_merge['Acumulado_Fronius'], label='Fronius Acumulado', color='blue', linewidth=2)
plt.plot(df_eff_merge['Data_Diaria'], df_eff_merge['Acumulado_PVsystem'], label='PVsystem Acumulado', color='red', linestyle='--', linewidth=2)
plt.fill_between(df_eff_merge['Data_Diaria'], df_eff_merge['Acumulado_Fronius'], df_eff_merge['Acumulado_PVsystem'], color='gray', alpha=0.2)

plt.title('Eficiência Acumulada ao Longo de Fevereiro (kWh/kWp)')
plt.xlabel('Data')
plt.ylabel('Eficiência Acumulada (kWh/kWp)')
plt.legend()
plt.grid(True)
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
plt.show()

plt.figure(figsize=(8, 6))

# A CORREÇÃO É AQUI: Usar 'tick_labels' em vez de 'labels'
plt.boxplot([df_eff_merge['Energia_kWh_por_kWp_fronius'], df_eff_merge['Energia_kWh_por_kWp_pvsystem']], 
            tick_labels=['Fronius', 'PVsystem'], 
            patch_artist=True,
            boxprops=dict(facecolor='lightblue'))

plt.title('Distribuição de Eficiência Diária (Boxplot)')
plt.ylabel('Eficiência (kWh/kWp)')
plt.grid(axis='y', linestyle='--')
plt.show()


# --- CÁLCULO DA DIFERENÇA MÉDIA ---
df_diff_calc = pd.merge(
    df[['Data_Diaria', 'Energia_kWh']], 
    df1[['Data_Diaria', 'Energia_kWh']], 
    on='Data_Diaria', 
    how='inner', 
    suffixes=('_fronius', '_pvsystem')
)
diferenca_media = (df_diff_calc['Energia_kWh_pvsystem'] - df_diff_calc['Energia_kWh_fronius']).mean()

# --- PLOTAGEM ---
plt.figure(figsize=(12, 8))

# 1. Scatters (Pontos)
plt.scatter(X, y, color='blue', label='Dados Reais (Fronius)', alpha=0.6)
plt.scatter(X1, y1, color='green', label='Dados Reais (PVsystem)', alpha=0.6, marker='s')

# 2. Linhas de Regressão
# Criamos o array numérico para a linha visual
X_range_numpy = np.linspace(min(X.min().iloc[0], X1.min().iloc[0]), max(X.max().iloc[0], X1.max().iloc[0]), 100).reshape(-1, 1)

# CORREÇÃO AQUI: Transformamos em DataFrame com o nome da coluna original para evitar o Warning
X_range_df = pd.DataFrame(X_range_numpy, columns=['GHI_Irradiacao_Wh_m2_dia'])

y_pred_line_fronius = modelo_simples_completo.predict(X_range_df)
y_pred_line_pvsystem = modelo_simples_completo1.predict(X_range_df)

plt.plot(X_range_df, y_pred_line_fronius, color='navy', linestyle='--', linewidth=2, label='Regressão (Fronius)')
plt.plot(X_range_df, y_pred_line_pvsystem, color='darkgreen', linestyle='-.', linewidth=2, label='Regressão (PVsystem)')

# 3. Preenchimento
plt.fill_between(X_range_df['GHI_Irradiacao_Wh_m2_dia'], y_pred_line_fronius, y_pred_line_pvsystem, color='gray', alpha=0.1, label='Gap de Diferença')

# 4. Texto
texto_diff = f"Diferença Média (PV - Fronius):\n{diferenca_media:+.2f} kWh"
plt.annotate(texto_diff, 
             xy=(0.05, 0.90), xycoords='axes fraction',
             bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="black", alpha=0.8),
             fontsize=12, color='black')

plt.title('Produção de Energia vs. Irradiação Solar (GHI)', fontsize=14)
plt.xlabel('Irradiação Horizontal Global (GHI) - Wh/m²')
plt.ylabel('Energia Produzida (kWh)')
plt.legend(loc='lower right')
plt.grid(True, alpha=0.5)
plt.show()

print("\n" + "="*50)
print("COMPARATIVO DE PERFORMANCE RATIO (PR) - EFICIÊNCIA GLOBAL")
print("="*50)

# 1. Calcular a Irradiação de Referência (convertendo Wh/m² para kWh/m²)
# Isso representa quantas horas de sol pleno (HSP) tivemos
hsp_fronius = df['GHI_Irradiacao_Wh_m2_dia'] / 1000
hsp_pvsystem = df1['GHI_Irradiacao_Wh_m2_dia'] / 1000

# 2. Calcular o PR (Performance Ratio) Diário em %
# Fórmula: (kWh/kWp / HSP) * 100
df['PR_Percentual'] = (df['Energia_kWh_por_kWp'] / hsp_fronius) * 100
df1['PR_Percentual'] = (df1['Energia_kWh_por_kWp'] / hsp_pvsystem) * 100

# 3. Médias do Período
media_pr_fronius = df['PR_Percentual'].mean()
media_pr_pvsystem = df1['PR_Percentual'].mean()

# 4. Exibir Resultados
print(f"Eficiência Média (PR) FRONIUS:   {media_pr_fronius:.2f}%")
print(f"Eficiência Média (PR) PVSYSTEM:  {media_pr_pvsystem:.2f}%")
print("-" * 50)

diferenca_pr = media_pr_pvsystem - media_pr_fronius

if diferenca_pr > 0:
    print(f"CONCLUSÃO: O PVsystem foi {diferenca_pr:.2f} pontos percentuais SUPERIOR.")
elif diferenca_pr < 0:
    print(f"CONCLUSÃO: O Fronius foi {abs(diferenca_pr):.2f} pontos percentuais SUPERIOR.")
else:
    print("CONCLUSÃO: Os sistemas tiveram desempenho idêntico.")

print("="*50)