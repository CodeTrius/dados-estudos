import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
import joblib
import matplotlib.pyplot as plt

# ===============================
# 1️⃣ Carregar o arquivo Excel (PVSystem ideal)
# ===============================
arquivo = "testeufv70kwp.xlsx"
df = pd.read_excel(arquivo)

# Renomear colunas para simplificar (ajuste se necessário)
df.columns = [c.strip().replace(" ", "_") for c in df.columns]

# Converter a data
df['Data'] = pd.to_datetime(df['Data']).dt.date

# --- Identificar colunas ---
col_ghi = [c for c in df.columns if 'GHI' in c or 'irradi' in c.lower()][0]
col_energia = [c for c in df.columns if 'energia' in c.lower() or 'power' in c.lower()][0]

print(f"Usando colunas: GHI = {col_ghi}, Energia = {col_energia}")

# Converter energia para kWh se estiver em Wh
if df[col_energia].max() > 10000:
    df[col_energia] = df[col_energia] / 1000.0

# ===============================
# 2️⃣ Preparar os dados
# ===============================
X = df[[col_ghi]]
y = df[col_energia]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ===============================
# 3️⃣ Definir e treinar a rede neural
# ===============================
modelo = Sequential([
    Dense(32, activation='relu', input_shape=(1,)),
    Dropout(0.2),
    Dense(16, activation='relu'),
    Dense(8, activation='relu'),
    Dense(1)
])

modelo.compile(optimizer='adam', loss='mse', metrics=['mae'])

historico = modelo.fit(X_train_scaled, y_train,
                       epochs=200, batch_size=8,
                       validation_split=0.2, verbose=1)

# ===============================
# 4️⃣ Avaliar desempenho
# ===============================
y_pred = modelo.predict(X_test_scaled).flatten()

mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("\n✅ Modelo treinado com sucesso (PVSystem 70 kWp)")
print(f"Erro médio absoluto (MAE): {mae:.2f} kWh")
print(f"Coeficiente de determinação (R²): {r2:.4f}")

# ===============================
# 5️⃣ Visualizar aprendizado
# ===============================
plt.figure(figsize=(10,5))
plt.plot(historico.history['loss'], label='Perda Treino')
plt.plot(historico.history['val_loss'], label='Perda Validação')
plt.xlabel('Épocas')
plt.ylabel('Erro Quadrático Médio')
plt.title('Treinamento da Rede Neural (PVSystem 70 kWp)')
plt.legend()
plt.grid(True)
plt.show()

# Comparar previsões
plt.figure(figsize=(7,6))
plt.scatter(y_test, y_pred, color='blue', alpha=0.7)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
plt.title('Previsão vs Valor Real (PVSystem 70 kWp)')
plt.xlabel('Energia Real (kWh)')
plt.ylabel('Previsão IA (kWh)')
plt.grid(True)
plt.show()

# ===============================
# 6️⃣ Salvar modelo e scaler
# ===============================
modelo.save("modelo_pvsystem_70kwp.keras")
joblib.dump(scaler, "scaler_pvsystem_70kwp.pkl")

print("\n🧠 Modelo salvo como 'modelo_pvsystem_70kwp.keras'")
print("📏 Scaler salvo como 'scaler_pvsystem_70kwp.pkl'")
