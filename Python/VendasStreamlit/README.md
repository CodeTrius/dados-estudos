# Vendas por região e categoria em Streamlit

O painel abre com os 9.800 registros do [CSV de exemplo](dados_vendas.csv). Os filtros de região e categoria atualizam o total de vendas, os gráficos e a tabela detalhada. Para usar outra base, envie um CSV no próprio aplicativo.

## Executar a partir da raiz do repositório

~~~sh
python -m pip install -r Python/VendasStreamlit/requirements.txt
python -m streamlit run Python/VendasStreamlit/dashboard.py
~~~

A base de exemplo usa as colunas Sales, Category e Region. Order Date permite agrupar por mês. Se a base enviada incluir Profit, o painel também mostra o lucro.

## Capturas do painel

[Resumo](imagens/vendas-1.png) · [Captura 2](imagens/vendas-2.png) · [Captura 3](imagens/vendas-3.png) · [Captura 4](imagens/vendas-4.png)
