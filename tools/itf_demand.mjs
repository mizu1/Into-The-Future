import fs from 'node:fs/promises';
import {SpreadsheetFile,Workbook,FileBlob} from '@oai/artifact-tool';
const out='outputs/itf-mandate-06',file=out+'/信息化服务供需与全工艺明细.xlsx';
await fs.mkdir(out,{recursive:true});
const {P}=JSON.parse(await fs.readFile('docs/经济配方.json','utf8'));
const raw=(await fs.readFile('docs/试玩版生产方式.csv','utf8')).trim().split(/\r?\n/).slice(1).map(s=>s.split(','));
if(raw.length!==110||raw.some(r=>r.length!==31))throw Error('CSV fields');
const infos=raw.map(r=>({...P[r[29]],title:r[1],requirements:r[2],law:r[30],raw:r}));
const buyers=infos.filter(a=>a.I.信息化服务).sort((a,b)=>a.b.localeCompare(b.b,'zh-CN')||a.id.localeCompare(b.id));
const vendors=infos.filter(a=>a.O.信息化服务);
if(buyers.length!==24||vendors.length!==7)throw Error('unexpected count');
const w=Workbook.create();
let names=['信息化服务买家','软件公司','全部工艺'],[d,s,t]=names.map(n=>w.worksheets.add(n));
function format(sh,cols,last,title,subtitle,heads,h=45){
 const C=String.fromCharCode(65+cols.length),get=a=>sh.getRange(a);
 sh.showGridLines=false;
 get('A1:A'+last).format.columnWidthPx=18;
 get('B2:'+C+last).format={font:{name:'Microsoft YaHei',size:10,color:'#1E3F40'},verticalAlignment:'center',rowHeightPx:h,wrapText:true};
 cols.forEach((v,i)=>get(String.fromCharCode(66+i)+'2').format.columnWidthPx=v);
 for(const [r,str,bg,col,size] of [[2,title,'#153F43','#FFFFFF',15],[3,subtitle,'#E3EFEC','#244A4D',10]]){
 const band=get('B'+r+':'+C+r);band.merge();get('B'+r).values=[[str]];
 band.format={fill:bg,font:{name:'Microsoft YaHei',color:col,size,bold:r===2},rowHeightPx:38,verticalAlignment:'center',horizontalAlignment:'left',wrapText:true};
 }
 get('B4:'+C+'4').format.rowHeightPx=32;
 get('B5:'+C+'5').values=[heads];get('B5:'+C+'5').format={fill:'#17695F',font:{name:'Microsoft YaHei',size:10,bold:true,color:'#FFFFFF'},rowHeightPx:34,verticalAlignment:'center',wrapText:true};
 for(let r=6;r<=last;r+=2)get('B'+r+':'+C+r).format.fill='#F0F6F3';
 sh.freezePanes.freezeRows(5);
}
format(d,[62,133,169,92,82,96,272,250],29,'信息化服务的 24 种买家工艺','蓝色列填写实际启用的建筑等级。默认示例为 9 级电子制表。满员计算，同一建筑的互斥工艺请分开填报。',['编号','建筑','生产方式','每级用量','启用等级','每周采购','所需科技','可用责任法（任选）'],49);
d.getRange('B6:I29').values=buyers.map(a=>[a.id,a.b,a.title,a.I.信息化服务,a.id==='H1'?9:0,null,a.requirements,a.law||'无额外限制']);
d.getRange('G6:G29').formulas=buyers.map((a,i)=>['=E'+(i+6)+'*F'+(i+6)]);
d.getRange('F6:F29').format.fill='#E4EFFF';d.getRange('F6:F29').format.font={name:'Microsoft YaHei',color:'#1451AF',bold:true,size:10};
d.getRange('B4:C4').merge();d.getRange('B4').values=[['每周采购合计']];d.getRange('D4').formulas=[['=SUM(G6:G29)']];
d.getRange('E4:F4').merge();d.getRange('E4').values=[['定制开发所需整级']];d.getRange('G4').formulas=[["=ROUNDUP(D4/'软件公司'!E6,0)"]];
d.getRange('B4:G4').format.font={name:'Microsoft YaHei',color:'#106458',bold:true,size:11};
format(s,[60,164,250,90,84,75,100,185,270],12,'软件公司  ·  供给与用工','每级满员的周产量与岗位。后三档需去责任化。公司建设成本为 500 建造力，占用 2 基础设施。',['编号','工艺','每级投入','每级产量','工程师','职员','需求整级','所需科技','可用责任法（任选）'],70);
s.getRange('B6:J12').values=vendors.map(a=>[a.id,a.title,a.raw[3],a.O.信息化服务,a.J.工程师,a.J.职员,null,a.requirements,a.law||'无额外限制']);
s.getRange('H6:H12').formulas=vendors.map((a,i)=>["=ROUNDUP('信息化服务买家'!$D$4/E"+(i+6)+",0)"]);
s.getRange('F9:F12').format.fill='#FBEAC4';
format(t,[62,128,149,88,212,264,185,160,79,85,86,214],115,'全部 110 种生产方式  ·  每级满员','来源为 Into The Future 0.6.0 的试玩版生产方式和经济配方。信息化服务一栏只列采购量。产出列另列各工艺的产品。',['编号','建筑','工艺','信息化服务','所需科技','商品投入','商品产出','其他效果','工程师','职员','总岗位','可用责任法（任选）'],68);
t.getRange('B6:M115').values=infos.map(a=>[a.id,a.b,a.title,a.I.信息化服务||0,a.requirements,a.raw[3],a.raw[4],a.m||'—',a.J.工程师||0,a.J.职员||0,+a.raw[7],a.law||'无额外限制']);
t.getRange('E6:E115').format.numberFormat='0;[Red](0);"—"';
for(const [i,a] of infos.entries())if(a.I.信息化服务)t.getRange('E'+(i+6)).format.fill='#FBEAC4';
for(const [name,range,idx] of [[names[0],'A1:I13',0],[names[1],'A1:J12',1],[names[2],'A1:M10',2]]){
const preview=await w.render({sheetName:name,range,scale:.8,format:'png'});
await fs.writeFile('E:/Victoria3-ITF/Sheet06/preview'+idx+'.png',new Uint8Array(await preview.arrayBuffer()));
}
const x=await SpreadsheetFile.exportXlsx(w);await x.save(file);
const check=await SpreadsheetFile.importXlsx(await FileBlob.load(file));
for(let n of names){let sh=check.worksheets.getItem(n);console.log(n,sh.getRange('B2').values)}
console.log(check.worksheets.getItem(names[0]).getRange('D4:G4').values,check.worksheets.getItem(names[1]).getRange('E12:H12').values);
