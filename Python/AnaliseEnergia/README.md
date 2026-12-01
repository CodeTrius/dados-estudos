# Consumo de energia na rede

O estudo usa as planilhas da Empresa de Pesquisa Energética (EPE) para comparar o consumo brasileiro em 2024. Os 12 meses somaram 561,59 TWh. O painel permite escolher Brasil ou região geográfica e filtrar a classe de consumo.

[Abrir o painel](https://codetrius.github.io/dados-estudos/#energia) · [Abrir o notebook](sample.ipynb) · [Ver a planilha de origem](consumo.xlsx)

O notebook lê a aba TOTAL e compara as cinco regiões com o total nacional. Para explorar as classes residencial, industrial, comercial e outros, o [script do painel](../../estudos/preparar.py) lê as abas correspondentes. Os dois cálculos usam a região geográfica da EPE. Os blocos de subsistema elétrico aparecem à parte na planilha e ficam fora dessa soma.
