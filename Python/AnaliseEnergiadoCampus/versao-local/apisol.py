import requests
import os
import json

# 1. Carrega a chave de API da variável de ambiente (o jeito seguro)
#    (Certifique-se de ter definido 'SOLCAST_API_KEY' no seu terminal)
SOLCAST_API_KEY = os.environ["SOLCAST_API_KEY"]
API_KEY = SOLCAST_API_KEY

if not API_KEY:
    print("Erro: A variável de ambiente SOLCAST_API_KEY não foi definida.")
    print("Por favor, defina a chave antes de rodar o script.")
else:
    # 2. Define o endpoint e os parâmetros da sua requisição
    #    Este endpoint busca as PREVISÕES de radiação
    endpoint = "https://api.solcast.com.au/world_radiation/daily/forecast"
    
    # Parâmetros para a API
    params = {
        "latitude": -23.55,  # Exemplo: São Paulo
        "longitude": -46.63, # Exemplo: São Paulo
        "format": "json",
        "days": 7
        # Você pode adicionar outros parâmetros como 'hours'
    }

    # 3. Define o cabeçalho de autorização (Bearer Token)
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    print(f"Buscando dados do Solcast para Lat: {params['latitude']}, Lon: {params['longitude']}...")

    # 4. Faz a requisição GET
    try:
        response = requests.get(endpoint, headers=headers, params=params)

        # 5. Verifica se a requisição foi bem-sucedida (Código 200)
        if response.status_code == 200:
            # Converte a resposta para JSON
            data = response.json()
            
            # Imprime os dados de forma legível
            print("Sucesso! Dados recebidos:")
            print(json.dumps(data, indent=2))
            
            # Exemplo de como acessar os dados específicos
            if 'forecasts' in data and len(data['forecasts']) > 0:
                print("\n--- Exemplo do primeiro dado da previsão ---")
                primeira_previsao = data['forecasts'][0]
                print(f"Período: {primeira_previsao['period_end']}")
                print(f"  GHI: {primeira_previsao.get('ghi')} W/m²")
                print(f"  DNI: {primeira_previsao.get('dni')} W/m²")
                print(f"  DHI: {primeira_previsao.get('dhi')} W/m²")
                
        else:
            # Imprime o erro se algo deu errado
            print(f"Erro ao acessar a API: Código {response.status_code}")
            print(f"Mensagem: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"Ocorreu um erro de conexão: {e}")