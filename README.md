# dados-estudos

Estudos de consumo de energia, vendas e e-commerce com Python, Excel e Power BI.

[Abrir os três estudos no navegador](https://codetrius.github.io/dados-estudos/)

- **Energia.** O consumo brasileiro na rede em 2024 somou 561,59 TWh. A análise em Python usa as abas da EPE por classe e região, com 12 meses completos.
- **Vendas.** A planilha de estudo reúne 200 registros, 2.043 unidades e R$ 5.418.190,00 em vendas. O [resumo em Excel](Excel/DashBoardVendasInterativo/Resumo_Vendas.xlsx) contém fórmulas por região, os registros e um gráfico.
- **E-commerce.** A base da Olist tem 96.478 pedidos entregues com itens, somando R$ 13.221.498,11 em mercadorias. O [projeto para Power BI Desktop](PowerBi%20Portfolio/E-commerce%20no%20Kaggle/Comercio.pbip) traz um gráfico mensal e uma tabela por UF. Baixe o repositório completo, extraia e abra o arquivo Comercio.pbip mantendo as pastas vizinhas. Selecione Atualizar e, se solicitado, use acesso anônimo à URL pública do CSV.

## Reproduzir os resultados

Use Python 3.12 e o ZIP do [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). As planilhas de energia e vendas já estão no repositório.

~~~sh
python -m pip install -r estudos/requirements.txt
python estudos/preparar.py brazilian-ecommerce.zip
python -m http.server 8000 --directory docs
~~~

O script gera o resumo Excel, as séries do painel e o CSV usado pelo Power BI. O modelo soma os pedidos por mês da compra e UF do cliente. O ticket médio divide a soma dos preços dos itens pela contagem de pedidos entregues com itens; cada pedido entra uma vez. Frete fica fora. Os agregados da Olist seguem a licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Materiais do repositório

| Estudo | Onde começar |
|---|---|
| Vendas em Excel | [Planilha do dashboard](Excel/DashBoardVendasInterativo/Dashboard_Vendas_Interativo.xlsx) |
| E-commerce com dados Olist | [Documentação do estudo](PowerBi%20Portfolio/E-commerce%20no%20Kaggle/readme1.md) |
| Consumo de energia | [Análise em Python](Python/AnaliseEnergia/README.md) |
| Energia no campus | [Aplicação e dados](Python/AnaliseEnergiadoCampus/) |
| Comunicação dos resultados | [Storytelling](Storytelling/) |

- [Análise de energia no campus](Python/AnaliseEnergiadoCampus/versao-local/)
