import os
from solcast import forecast
from solcast.unmetered_locations import UNMETERED_LOCATIONS

# Certifique-se de que sua API key está definida como uma variável de ambiente
# Se não estiver, descomente a linha abaixo e cole sua chave:
os.environ['SOLCAST_API_KEY'] = 'RbH1XVM5Lm3ysqG-NaEtpl2P1I5IC5ZH'

try:
    # 2. Pega a localização
    sydney = UNMETERED_LOCATIONS['Sydney Opera House']

    # 3. Faz a chamada da API (Sintaxe V3)
    #    Note que não usamos "client", chamamos "forecast." direto
    res = forecast.rooftop_pv_power(
        latitude=sydney['latitude'],
        longitude=sydney['longitude'],
        period='PT5M',
        capacity=5,  # 5KW
        tilt=22,
        output_parameters='pv_power_rooftop'
    )

    # 4. Exibe os resultados
    print("Previsão (V3) obtida com sucesso!")
    
    if hasattr(res, 'data') and res.data:
        print("Iterando sobre os resultados em 'res.data':")
        for forecast_data in res.data:
            # A V3 retorna os dados como um dicionário
            print(f"- {forecast_data['period_end']}: {forecast_data['pv_power_rooftop']} kW")
    else:
        print("A resposta foi recebida, mas não continha o atributo 'data' esperado.")
        print(f"Resposta completa: {res}")

except Exception as e:
    print(f"Ocorreu um erro ao chamar a API da Solcast (V3): {e}")
    print("Verifique se sua API Key está correta e se você tem chamadas restantes.")