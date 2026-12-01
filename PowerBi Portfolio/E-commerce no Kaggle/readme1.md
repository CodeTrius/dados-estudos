# Pedidos da Olist no Power BI

[Abrir no navegador](https://codetrius.github.io/dados-estudos/#ecommerce) · [Baixar projeto completo para Power BI Desktop](https://codetrius.github.io/dados-estudos/arquivos/Comercio.zip)

Extraia o ZIP e abra **Comercio.pbip**. O arquivo usa as pastas vizinhas **Comercio.Report** e **Comercio.SemanticModel**. Selecione **Atualizar** no Power BI Desktop. Para a fonte Web pública, use acesso anônimo. A atualização precisa de internet.

O relatório mostra o valor mensal das mercadorias e uma tabela por UF com pedidos, unidades, valor dos itens e ticket médio. O [script em Python](../../estudos/preparar.py) soma os itens por pedido e associa cada pedido entregue à UF do cliente. O grão do [CSV importado pelo Power Query](../../estudos/ecommerce.csv) é mês da compra e UF. As medidas DAX somam os agregados; o ticket divide o valor dos itens pelos pedidos no contexto selecionado. O cálculo exclui frete.

Fonte: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), sob [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

[Abrir captura do estudo anterior](https://github.com/user-attachments/assets/ec49fc6d-37df-454d-9102-b0b31a6849bc)
