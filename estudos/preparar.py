"""Recalcula os indicadores públicos, o resumo Excel e os dados do modelo Power BI."""
from contextlib import closing
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import pandas as pd
import openpyxl
import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"



def energy():
    path = ROOT / "Python/AnaliseEnergia/consumo.xlsx"
    result = {}
    with closing(openpyxl.load_workbook(path, read_only=True, data_only=True)) as book:
        for sheet in ["TOTAL","RESIDENCIAL","INDUSTRIAL","COMERCIAL","OUTROS"]:
            rows = list(book[sheet].values)
            start = next(i for i, row in enumerate(rows) if str(row[1]).strip("*") == "2024")
            assert rows[start+2][0].startswith("TOTAL ") and rows[start+3][0] == "REGIÃO GEOGRÁFICA"
            places = [rows[start+2], *rows[start+4:start+9]]
            for row in places:
                name = "Brasil" if row[0].startswith("TOTAL ") else row[0]
                result.setdefault(name,{})[sheet] = [float(x) for x in row[1:13]]
    for region, series in result.items():
        for i,v in enumerate(series["TOTAL"]):
            assert abs(v - sum(series[s][i] for s in series if s != "TOTAL")) < max(1,v*0.0001)
    return result


def sales():
    path=ROOT/"Excel/DashBoardVendasInterativo/Dashboard_Vendas_Interativo.xlsx"
    data=pd.read_excel(path)
    data.columns=["Data","Produto","Vendedor","Região","Quantidade","Preço","Valor"]
    data["Data"]=pd.to_datetime(data.Data,dayfirst=True)
    assert (data.Quantidade * data.Preço - data.Valor).abs().max()<0.01
    result={}
    for region,group in [("Todas",data),*data.groupby("Região")]:
        result[region] = [[str(month),len(g),int(g.Quantidade.sum()),float(g.Valor.sum())]
                          for month,g in group.groupby(group.Data.dt.to_period("M"))]
    path=ROOT/"Excel/DashBoardVendasInterativo/Resumo_Vendas.xlsx"
    with xlsxwriter.Workbook(path) as wb:
        head=wb.add_format({"bold":True,"bg_color":"#184D4B","font_color":"white"})
        money=wb.add_format({"num_format":'"R$" #,##0.00'})
        date=wb.add_format({"num_format":"dd/mm/yyyy"})
        overview=wb.add_worksheet("Resumo")
        transactions=wb.add_worksheet("Vendas")
        transactions.write_row(0,0,["Data","Produto","Região","Quantidade","Preço unitário","Valor"],head)
        for i,(day,product,region,qty,price,value) in enumerate(data[["Data","Produto","Região","Quantidade","Preço","Valor"]].itertuples(index=False,name=None),1):
            transactions.write_datetime(i,0,day.to_pydatetime(),date)
            transactions.write_row(i,1,[product,region,qty])
            transactions.write_number(i,4,price,money)
            transactions.write_formula(i,5,f"=D{i+1}*E{i+1}",money,value)
        transactions.autofilter(0,0,len(data),5)
        transactions.freeze_panes(1,0);transactions.set_column("A:F",18)
        overview.write_row(0,0,["Região","Registros","Unidades","Valor de vendas"],head)
        for i,(region,g) in enumerate(data.groupby("Região"),1):
            overview.write(i,0,region)
            r=i+1
            overview.write_formula(i,1,f"=COUNTIF(Vendas!C:C,A{r})",None,len(g))
            for col,letter,value,style in [(2,"D",int(g.Quantidade.sum()),None),(3,"F",float(g.Valor.sum()),money)]:
                overview.write_formula(i,col,f"=SUMIF(Vendas!C:C,A{r},Vendas!{letter}:{letter})",style,value)
        chart=wb.add_chart({"type":"column"})
        end=data["Região"].nunique()+1
        chart.add_series({"categories":f"=Resumo!$A$2:$A${end}","values":f"=Resumo!$D$2:$D${end}","fill":{"color":"#246965"}})
        chart.set_title({"name":"Valor de vendas por região (R$)"});chart.set_legend({"none":True})
        overview.insert_chart("A9",chart);overview.set_column("A:D",22)
    return result


def commerce(path):
    with ZipFile(path) as z:
        orders=pd.read_csv(z.open("olist_orders_dataset.csv"))
        customers=pd.read_csv(z.open("olist_customers_dataset.csv"))
        items=pd.read_csv(z.open("olist_order_items_dataset.csv"))
    items_order=items.groupby("order_id",as_index=False).agg(mercadorias=("price","sum"),unidades=("price","size"))
    delivered=orders.loc[orders.order_status.eq("delivered")].merge(items_order,on="order_id",validate="one_to_one")
    delivered=delivered.merge(customers[["customer_id","customer_state"]],on="customer_id",validate="many_to_one")
    delivered["mes"]=pd.to_datetime(delivered.order_purchase_timestamp).dt.to_period("M").astype(str)
    regions={}
    summary=delivered.groupby(["mes","customer_state"],as_index=False).agg(pedidos=("order_id","size"),unidades=("unidades","sum"),mercadorias=("mercadorias","sum"))
    summary["mercadorias"]=summary.mercadorias.round(2)
    summary.rename(columns={"customer_state":"uf"}).to_csv(ROOT/"estudos/ecommerce.csv",index=False)
    for region,g in [("Brasil",summary),*summary.groupby("customer_state")]:
        stats=g.groupby("mes")[["pedidos","unidades","mercadorias"]].sum().round(2)
        regions[region]=[[m,int(r.pedidos),int(r.unidades),float(r.mercadorias)] for m,r in stats.iterrows()]
    return regions


def package_power_bi():
    project = ROOT / "PowerBi Portfolio/E-commerce no Kaggle"
    target = OUT / "arquivos/Comercio.zip"
    target.parent.mkdir(exist_ok=True)
    files = [project / "Comercio.pbip"]
    for folder in ["Comercio.Report", "Comercio.SemanticModel"]:
        files.extend(p for p in sorted((project / folder).rglob("*"))
                     if p.is_file() and ".pbi" not in p.parts and not p.name.startswith("."))
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as archive:
        for file in files:
            archive.write(file, file.relative_to(project))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("olist_zip")
    args=parser.parse_args()
    data={"energia":energy(),"vendas":sales(),"ecommerce":commerce(args.olist_zip)}
    (OUT/"dados.json").write_text(json.dumps(data,ensure_ascii=False,allow_nan=False),encoding="utf8")
    package_power_bi()
