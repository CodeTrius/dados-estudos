# Estudos de dados

| Estudo | Pergunta | Arquivo para explorar |
| --- | --- | --- |
| [Consumo de energia](https://codetrius.github.io/dados-estudos/#energia) | Quanto cada região e classe consumiu em 2024? | [Notebook em Python](Python/AnaliseEnergia/sample.ipynb) |
| [Vendas em Excel](https://codetrius.github.io/dados-estudos/#vendas) | Como as vendas da planilha se distribuem entre regiões e meses? | [Baixar planilha com fórmulas e gráfico](https://raw.githubusercontent.com/CodeTrius/dados-estudos/main/Excel/DashBoardVendasInterativo/Resumo_Vendas.xlsx) |
| [Vendas em Streamlit](Python/VendasStreamlit/) | Como o valor vendido varia por região, categoria e mês nos 9.800 registros do CSV? | [Aplicativo em Python](Python/VendasStreamlit/dashboard.py) |
| [E-commerce da Olist](https://codetrius.github.io/dados-estudos/#ecommerce) | Qual o valor das mercadorias e o ticket médio dos pedidos entregues por UF? | [Baixar projeto Power BI completo (.zip)](https://codetrius.github.io/dados-estudos/arquivos/Comercio.zip) |

## Resultados e cobertura

**Energia.** O consumo brasileiro na rede somou 561,59 TWh em 2024. O painel cobre os 12 meses nas cinco regiões geográficas. A planilha da EPE registra MWh; o gráfico mensal mostra GWh. [Fonte e cálculo](Python/AnaliseEnergia/README.md)

**Vendas.** A planilha registra 200 vendas, 2.043 unidades e R$ 5.418.190,00 entre 1º de janeiro e 19 de julho de 2025. Julho tem apenas 19 dias de registros. As abas do arquivo de resumo permitem conferir o valor de cada registro e a soma por região. [Planilha de origem](Excel/DashBoardVendasInterativo/Dashboard_Vendas_Interativo.xlsx)

**E-commerce.** Dos pedidos da Olist, 96.478 foram entregues e têm itens registrados. Somam R$ 13.221.498,11 em mercadorias, com ticket médio de R$ 137,04, sem frete. A série usa o mês da compra e a UF do cliente. Para abrir o modelo, extraia o ZIP, abra Comercio.pbip no Power BI Desktop e selecione Atualizar. [Medidas, tabelas e fonte](PowerBi%20Portfolio/E-commerce%20no%20Kaggle/readme1.md)

## Reproduzir

Use Python 3.12 e o ZIP do [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). As duas planilhas de origem estão no repositório. Execute na pasta principal:

~~~sh
python -m pip install -r estudos/requirements.txt
python estudos/preparar.py brazilian-ecommerce.zip
python -m http.server 8000 --directory docs
~~~

Abra http://localhost:8000. O script recria o resumo Excel, os dados dos painéis, o CSV consumido pelo Power BI e o ZIP do projeto. Os agregados da Olist seguem a licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Outros estudos

- [Energia no campus](Python/AnaliseEnergiadoCampus/) e [gráficos da análise local](Python/AnaliseEnergiadoCampus/versao-local/).
- [AdventureWorks em Power BI e SQL](Storytelling/readme.md).
- [Exercícios de logística](Python/Projeto%20Logistica/) e [marketing](Python/Projeto%20Marketing/).
