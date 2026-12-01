const el = id => document.getElementById(id);
const repo = "https://github.com/CodeTrius/dados-estudos/";
const titles = {
 energia:["Consumo de energia","EPE · Brasil · 2024","Quanto cada classe consumiu ao longo do ano?","Região geográfica","Consumo mensal (GWh)","Consumo de energia elétrica na rede. Conversão de MWh para GWh por divisão por mil.","Abrir análise em Python",repo+"tree/main/Python/AnaliseEnergia"],
 vendas:["Vendas por região","Planilha de estudo · 2025","Como o valor das vendas se distribui entre as regiões?","Região","Valor de vendas por mês (R$)","Cada linha da planilha é um registro de venda. O valor é a quantidade multiplicada pelo preço unitário.","Baixar resumo em Excel",repo+"raw/refs/heads/main/Excel/DashBoardVendasInterativo/Resumo_Vendas.xlsx"],
 ecommerce:["Pedidos da Olist","E-commerce brasileiro · 2016–2018","Como variam o valor dos itens e o ticket médio por destino?","UF de destino","Valor das mercadorias por mês (R$)","Pedidos entregues com itens. O mês é o da compra. O valor exclui frete; o ticket divide o valor total dos itens pelo número de pedidos. A tabela mostra meses com registros no recorte.","Abrir projeto do Power BI",repo+"tree/main/PowerBi%20Portfolio/E-commerce%20no%20Kaggle"]
};
const fmt=(x,d=0)=>x.toLocaleString("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d});
const money=x=>"R$ "+fmt(x,2);
const month=s=>s.slice(5)+"/"+s.slice(0,4);
function plot(values,labels){
 const c=el("grafico"),w=c.clientWidth,h=c.clientHeight,scale=devicePixelRatio||1;
 c.width=w*scale;c.height=h*scale;const ctx=c.getContext("2d");ctx.scale(scale,scale);
 const max=Math.max(...values,1),step=(w-24)/values.length,stride=Math.ceil(values.length/Math.max(2,Math.floor(w/66)));
 ctx.font="12px system-ui";ctx.textAlign="center";
 values.forEach((v,i)=>{const bar=(h-38)*v/max,x=12+step*i;ctx.fillStyle="#26735e";ctx.fillRect(x+step*.12,h-23-bar,step*.76,bar);if(i%stride===0){ctx.fillStyle="#304a47";ctx.fillText(labels[i],Math.max(28,Math.min(w-28,x+step/2)),h-5);}});
}
async function start(){
 const r=await fetch("dados.json");if(!r.ok)throw Error();const all=await r.json();
 let key,values=[],labels=[];
 function render(){
  const item=all[key][el("local").value],energy=key==="energia";
  let cards,headers,rows;
  if(energy){
    values=item[el("setor").value].map(x=>x/1000);
    labels=["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"];
    const peak=Math.max(...values);
    cards=[["Consumo anual (GWh)",fmt(values.reduce((a,b)=>a+b),1)],["Mês de maior consumo",labels[values.indexOf(peak)]],["Consumo nesse mês (GWh)",fmt(peak,1)]];
    headers=["Mês","Consumo (GWh)"];rows=labels.map((m,i)=>[m,fmt(values[i],2)]);
  }else{
    const sales=key==="vendas",count=sales?"Registros":"Pedidos";
    const sums=[1,2,3].map(i=>item.reduce((sum,row)=>sum+row[i],0));
    cards=[[count,fmt(sums[0])],["Valor dos itens",money(sums[2])],[sales?"Média por registro":"Ticket médio",money(sums[2]/sums[0])]];
    headers=["Mês",count,"Unidades","Valor dos itens",sales?"Média por registro":"Ticket médio"];
    rows=item.map(([m,n,u,v])=>[month(m),fmt(n),fmt(u),money(v),money(v/n)]);
    labels=item.map(r=>month(r[0]));values=item.map(r=>r[3]);
  }
  el("numeros").replaceChildren();for(const [name,value] of cards){const a=document.createElement("article"),b=document.createElement("strong");b.textContent=value;a.append(name,b);el("numeros").append(a);}
  el("head").replaceChildren();const head=el("head").insertRow();for(const label of headers){const th=document.createElement("th");th.textContent=label;head.append(th);}
  el("body").replaceChildren();for(const row of rows){const tr=el("body").insertRow();for(const val of row)tr.insertCell().textContent=val;}
  plot(values,labels);
 }
 function switchStudy(){
  const hash=location.hash.slice(1);key=Object.hasOwn(titles,hash)?hash:"energia";
  const [title,source,question,label,series,method,link,url]=titles[key];
  for(const [id,v] of Object.entries({titulo:title,fonte:source,pergunta:question,nomeFiltro:label,serie:series,metodo:method,material:link}))el(id).textContent=v;
  el("material").href=url;document.title=title+" · CodeTrius";
  for(const a of document.querySelectorAll("nav a")){if(a.hash==="#"+key)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");}
  el("local").replaceChildren(...Object.keys(all[key]).map(x=>new Option(x,x)));
  el("classe").hidden=key!=="energia";render();
 }
 const classes={TOTAL:"Todas",RESIDENCIAL:"Residencial",INDUSTRIAL:"Industrial",COMERCIAL:"Comercial",OUTROS:"Outros"};
 el("setor").replaceChildren(...Object.entries(classes).map(([k,v])=>new Option(v,k)));
 el("local").onchange=render;el("setor").onchange=render;window.addEventListener("hashchange",switchStudy);
 switchStudy();new ResizeObserver(()=>plot(values,labels)).observe(el("grafico"));
}
start().catch(()=>el("erro").textContent="Falha ao carregar o estudo. Atualize a página.");
