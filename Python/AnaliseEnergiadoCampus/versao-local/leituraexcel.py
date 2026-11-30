import pandas as pd

# Lê o arquivo CSV
df = pd.read_excel('Produção_IFSP-02_Relatório_mensal_2024_02.xlsx')

# Remove a primeira linha (índice 0) que contém as unidades como '[kWh]'
df_limpo = df.drop(0)

# Exibe o resultado limpo
print(df_limpo.head())

# Renomeando as colunas para nomes mais simples
df = df.rename(columns={
    'Energia por retificador alternado | 15BR-27513399': 'Energia_kWh',
    'Data e horário': 'Data'
})

# Agora fica mais fácil de usar
print(df['Energia_kWh'])