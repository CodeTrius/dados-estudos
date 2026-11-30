import pandas as pd
import datetime
import tkinter as tk
from tkinter import messagebox

# === CONFIGURAÇÕES ===
FRONIUS_FILE = "dados_analise_fronius.csv"
PVSYSTEM_FILE = "dados_analise_pvsystem.csv"
LIMITE_ALERTA = 90  # %
COR_OK = "#00FF7F"
COR_ALERTA = "#FF4040"

# === CARREGAR DADOS ===
df_real = pd.read_csv(FRONIUS_FILE)
df_ideal = pd.read_csv(PVSYSTEM_FILE)

# Converter datas
df_real['Data_Diaria'] = pd.to_datetime(df_real['Data_Diaria']).dt.date
df_ideal['Data_Diaria'] = pd.to_datetime(df_ideal['Data_Diaria']).dt.date

# Juntar bases pelo dia
df = pd.merge(df_real[['Data_Diaria', 'Energia_kWh']],
              df_ideal[['Data_Diaria', 'Energia_kWh']],
              on='Data_Diaria', suffixes=('_real', '_ideal'))

# Calcular eficiência
df['Eficiencia_%'] = (df['Energia_kWh_real'] / df['Energia_kWh_ideal']) * 100

# Obter último dia disponível
ultimo_dia = df['Data_Diaria'].max()
linha_hoje = df[df['Data_Diaria'] == ultimo_dia].iloc[0]
eficiencia = linha_hoje['Eficiencia_%']
real = linha_hoje['Energia_kWh_real']
ideal = linha_hoje['Energia_kWh_ideal']

# === INTERFACE GRÁFICA ===
root = tk.Tk()
root.title("Monitor Solar - Eficiência (Offline)")
root.geometry("460x240")
root.configure(bg="#222")

titulo = tk.Label(root, text="Monitor Solar - Comparação PVSystem x Fronius",
                  font=("Arial", 13, "bold"), fg="white", bg="#222")
titulo.pack(pady=10)

lbl_data = tk.Label(root, text=f"Data: {ultimo_dia}", font=("Arial", 12),
                    fg="white", bg="#222")
lbl_data.pack(pady=5)

lbl_info = tk.Label(root,
    text=f"Real: {real:.2f} kWh  |  Ideal: {ideal:.2f} kWh",
    font=("Arial", 12), fg="white", bg="#222")
lbl_info.pack(pady=5)

lbl_ef = tk.Label(root, text=f"{eficiencia:.1f}%",
                  font=("Arial", 36, "bold"),
                  fg=COR_OK if eficiencia >= LIMITE_ALERTA else COR_ALERTA,
                  bg="#222")
lbl_ef.pack(pady=10)

if eficiencia < LIMITE_ALERTA:
    messagebox.showwarning("⚠️ Alerta de Eficiência",
                           f"O sistema produziu apenas {eficiencia:.1f}% do esperado!")

lbl_status = tk.Label(root,
    text="✅ Dados carregados dos arquivos CSV (modo offline)",
    font=("Arial", 10), fg="lightgray", bg="#222")
lbl_status.pack(side="bottom", pady=10)

root.mainloop()
