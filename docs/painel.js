const el = id => document.getElementById(id);
const repo = "https://github.com/CodeTrius/dados-estudos/";
const titles = {
 energia:["Consumo de energia","EPE · Brasil · 2024","Quanto cada classe consumiu ao longo do ano?","Região geográfica","Consumo mensal (GWh)","Consumo de energia elétrica na rede. Conversão de MWh para GWh por divisão por mil.","Abrir análise em Python",repo+"blob/main/Python/AnaliseEnergia/sample.ipynb"],
 vendas:["Vendas por região","Planilha de estudo · 1º de janeiro a 19 de julho de 2025","Como o valor das vendas se distribui entre as regiões?","Região","Valor de vendas por mês (R$)","Julho inclui somente os primeiros 19 dias. Cada linha da planilha é um registro de venda. O valor é a quantidade multiplicada pelo preço unitário.","Baixar resumo em Excel","https://raw.githubusercontent.com/CodeTrius/dados-estudos/main/Excel/DashBoardVendasInterativo/Resumo_Vendas.xlsx"],
 ecommerce:["Pedidos da Olist","E-commerce brasileiro · 2016–2018","Como variam o valor dos itens e o ticket médio por destino?","UF de destino","Valor das mercadorias por mês (R$)","Pedidos entregues com itens. O mês é o da compra. O valor exclui frete; o ticket divide o valor total dos itens pelo número de pedidos. Um traço indica mês sem pedidos elegíveis na base.","Baixar projeto do Power BI (.zip)","arquivos/Comercio.zip"]
};
const fmt=(x,d=0)=>x.toLocaleString("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d});
const money=x=>"R$ "+fmt(x,2);
const month=s=>s.slice(5)+"/"+s.slice(0,4);
function monthRange(start, end) {
  const periods = [];
  let [year, month] = start.split("-").map(Number);
  let period = start;
  while (period <= end) {
    periods.push(period);
    if (++month === 13) { year++; month = 1; }
    period = year + "-" + String(month).padStart(2, "0");
  }
  return periods;
}

function plot(values, labels) {
  const canvas = el("grafico");
  const width = canvas.clientWidth, height = canvas.clientHeight, ratio = devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const left = 68, right = 15, bottom = height - 30, top = 14;
  const step = (width - left - right) / values.length;
  const max = Math.max(...values, 1);
  const unit = 10 ** Math.floor(Math.log10(max / 4));
  const tick = Math.ceil(max / (4 * unit)) * unit;
  const y = value => bottom - value / (4 * tick) * (bottom - top);
  ctx.font = "12px system-ui";
  ctx.textAlign = "right";
  for (let i = 0; i <= 4; i++) {
    const value = i * tick;
    ctx.strokeStyle = "#d4ded8";
    ctx.beginPath(); ctx.moveTo(left, y(value)); ctx.lineTo(width-right, y(value)); ctx.stroke();
    ctx.fillStyle = "#3c5049";
    ctx.fillText(value.toLocaleString("pt-BR",{notation:"compact",maximumFractionDigits:2}), left-6, y(value)+4);
  }
  const stride = Math.ceil(labels.length / Math.max(2, Math.floor((width-left-right)/62)));
  const ink = getComputedStyle(document.body).getPropertyValue("--ink").trim();
  ctx.textAlign = "center";
  values.forEach((value,i) => {
    const x = left + i * step;
    ctx.fillStyle = ink;
    if (value !== null) ctx.fillRect(x+step*.13,y(value),step*.74,bottom-y(value));
    if (i % stride === 0) ctx.fillText(labels[i],Math.min(width-24,x+step/2),height-7);
  });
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
    const national = all[key][sales ? "Todas" : "Brasil"];
    const periods = monthRange(national[0][0], national[national.length-1][0]);
    const byPeriod = new Map(item.map(row => [row[0], row]));
    rows = periods.map(period => {
      const row = byPeriod.get(period);
      if (!row) return [month(period),"—","—","—","—"];
      const [,count,units,amount] = row;
      return [month(period),fmt(count),fmt(units),money(amount),money(amount/count)];
    });
    labels = periods.map(month);
    values = periods.map(period => byPeriod.get(period)?.[3] ?? null);
  }
  el("numeros").replaceChildren();for(const [name,value] of cards){const a=document.createElement("article"),b=document.createElement("strong");b.textContent=value;a.append(name,b);el("numeros").append(a);}
  el("head").replaceChildren();const head=el("head").insertRow();for(const label of headers){const th=document.createElement("th");th.textContent=label;head.append(th);}
  el("body").replaceChildren();for(const row of rows){const tr=el("body").insertRow();for(const val of row)tr.insertCell().textContent=val;}
  plot(values,labels);
 }
 function switchStudy(){
  const hash=location.hash.slice(1);key=Object.hasOwn(titles,hash)?hash:"energia";
  document.body.dataset.estudo=key;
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
