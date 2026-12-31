'use strict'
const $=id=>document.getElementById(id),fmt=v=>typeof v==='number'?v.toFixed(2):v==null?'—':labels[v]||v,plus=x=>(x>0?'+':'')+fmt(x)
const button=(s,a,c='')=>'<button class="'+c+'" onclick="'+a+'">'+s+'</button>'
const colors=['#a5c9da','#d9b7fa','#77aaff','#65eac6','#ffab6e','#f5db7f','#ea91b9']
const groups=[['自动化和市场','start tech invest jobs speed export consume priceAdj'],['分配和财政','tax div public cash buy budget credit rate fixed'],['监控、供电和算力','level cost power cpu outage length'],['政治组织和利益','organize risk home platform friction']]
const cases=[
 ['01　同国六条路','watch',{},60,'D','比较不满和公开动员。只开监控能否创造消费订单？'],
 ['02　突然断供','watch',{outage:23,length:3},90,'review','第 89–91 季供电降至平时的 45%。固定对照为同样断供、从未启用监控。',{},'free'],
 ['03　算力竞争','mixed',{cpu:65},40,'procure','固定对照只开公共服务。监控优先占用算力，剩余能力影响采购。',{},'goods'],
 ['04　财政吃紧','auto',{tech:4,export:29,public:25,fixed:8},60,'arrears','加快替代并降低外需与公共分红。未付账款和国库分开显示。'],
 ['05　谁能游说成功','auto',{home:100},30,'visible','内销企业占全部权重。固定对照改为外向企业，其他条件保持一致。',{home:0,platform:0},'auto'],
 ['06　分配还是监控','free',{},12,'privateQ','向下查看工业家评分。拖到第 40 季，比较内销和外向企业对现金保障、数字监控的评分差距。'],
 ['07　组织受阻','watch',{level:5},40,'progress','与零级对照。查看革命每次推进剩余比例，再切到社会不满。监控不直接减少激进派。',{level:0},'watch']]
let p,mode,metric,idx,year,lock,series,com,liveTimer,active
const names=Object.keys(labels),keys=Object.keys(fields).filter(k=>!['plan','choice','next','t'].includes(k))
const time=t=>'第 '+Math.ceil(t/4)+' 年 · Q'+((t-1)%4+1)
const table=(cols,rows)=>'<div class=wide><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
function stop(){clearInterval(liveTimer);liveTimer=null;$('play').innerText='播放'}
function load(i){
 stop();active=i;let [n,m,params,t,k,tip,ref,rm]=cases[i]
 p={...init,...params};mode=m;idx=t-1;year=30;metric=k;lock=ref?{params:{...p,...ref},mode:rm}:null
 $('mode').value=mode;$('years').value=year;$('metric').value=k
 $('levers').innerHTML='<p id="tip">'+tip+'</p>'+groups.map(([title,g],gi)=>'<details '+(gi===(i===4||i===5?3:2)?'open':'')+'><summary>'+title+'</summary>'+g.split(' ').map(key=>{
 let [n,lo,hi]=opt[key];return '<label for="'+key+'">'+n+'<output id="o'+key+'">'+p[key]+'</output></label><input id="'+key+'" type=range min="'+lo+'" max="'+hi+'" value="'+p[key]+'">'
 }).join('')+'</details>').join('')
 $('cases').innerHTML=cases.map(([n],j)=>button(n,'load('+j+')',j===active?'on':'')).join('')
 update()
}
function update(){
 stop();idx=min(year*4-1,idx);$('time').max=year*4
 series=names.map(n=>simulate(p,n,year));com=lock?simulate(lock.params,lock.mode,year):series[0];draw()
}
function pick(k){metric=k;$('metric').value=k;draw()}
function go(i){mode=names[i];$('mode').value=mode;draw()}
function seek(i){idx=clip(i,0,year*4-1);draw()}
function plot(){
 const chosen=names.indexOf(mode),lines=[...series],cols=[...colors];if(lock){lines.push(com);cols.push('#ffffff')}
 let vals=lines.flatMap(r=>r.map(x=>x[metric])).filter(x=>x!=null)
 let lo=min(0,...vals),hi=max(1,...vals)
 const X=q=>86+872*q/(year*4-1),Y=v=>234-201*(v-lo)/(hi-lo)
 let svg='<svg viewBox="0 0 1000 282" font-size="16" fill="#adc3cf" role="img" aria-label="'+fields[metric]+'随季度变化">'
 if(p.outage>0&&p.outage<=year)svg+='<rect x="'+X(4*(p.outage-1))+'" y="31" width="'+(X(p.length)-X(0))+'" height="203" fill="#8c4f38" opacity=".45"/>'
 for(let j=0;j<=4;j++){
  let v=lo+(hi-lo)*j/4,y=Y(v)
  svg+='<path stroke="#304c5c" d="M85 '+y+'H963"/><text x="5" y="'+(y+5)+'">'+fmt(v)+'</text>'
 }
 for(let j=0;j<=5;j++){let q=max(0,year*4*j/5-1);svg+='<text x="'+(X(q)-12)+'" y="265">'+(j?year*j/5+'年':'首季')+'</text>'}
 for(let i of [...lines.keys()].filter(j=>j!==chosen).concat(chosen)){
  let pts=lines[i].map((r,j)=>r[metric]==null?'':X(j)+','+Y(r[metric])).join(' ')
  svg+='<polyline points="'+pts+'" fill="none" stroke="'+cols[i]+'" stroke-width="'+(i===chosen?4:2.4)+'" '+(i===7?'stroke-dasharray="7 6"':'')+' opacity="'+(i===chosen||i===7?1:.68)+'"/>'
 }
 svg+='<path stroke="#e9eff4" d="M'+X(idx)+' 29v205"/>'
 for(let i=0;i<lines.length;i++){let v=lines[i][idx][metric];if(v!=null)svg+='<circle cx="'+X(idx)+'" cy="'+Y(v)+'" r="'+(i===chosen?7:4)+'" fill="'+cols[i]+'"/>'}
 $('plot').innerHTML=svg+'</svg>'
 $('legend').innerHTML=lines.map((s,i)=>'<span style="color:'+cols[i]+'">'+(i===7?'┄ 固定':'━ '+labels[names[i]])+' '+fmt(s[idx][metric])+'　</span>').join('')
}
function draw(){
 const path=series[names.indexOf(mode)],r=path[idx],q=com[idx],last=path[idx-1]
 $('time').value=idx+1;$('when').innerText=time(idx+1)
 $('status').innerText=labels[r.plan]+'　'+fields[metric]+' '+fmt(r[metric])
 $('cards').innerHTML=['unemp','D','M','P','visible','balance'].map(k=>button(fields[k]+'<strong>'+fmt(r[k])+'</strong>',"pick('"+k+"')",k===metric?'on':'')).join('')
 plot()
 let diff=lock?Object.keys(p).filter(k=>lock.params[k]!==p[k]).map(k=>opt[k][0]+' '+lock.params[k]+'→'+p[k]).join('，'):''
 let first=path.findIndex((v,i)=>v[metric]!=null&&Math.abs(v[metric]-com[i][metric])>.00001)
 $('focus').innerHTML='与'+(lock?'固定的'+labels[lock.mode]:'同步参数的自由采用')+'对照，'+fields[metric]+(r[metric]==null?'本季未检查':'相差 <b>'+plus(r[metric]-q[metric])+'</b>')+'。'+(first<0?'全程无差异。':'首次分开在'+time(first+1)+'。')+(diff?'<br>'+diff:'')+(metric==='review'?' 图中只连接半年检查点。':'')+(p.outage?' 棕色区间标示断供。':'')
 $('compare').innerHTML=table(['切换观察路线','实际政策','自动化 %','就业','不满 D','公开压力','潜在危机 P','国库','欠款','累计触发'],series.map((a,i)=>{
 let x=a[idx];return [button(labels[names[i]],'go('+i+')',names[i]===mode?'on':''),labels[x.plan],...[x.auto,x.employed,x.D,x.visible,x.P,x.balance,x.arrears].map(fmt),a.slice(0,idx+1).reduce((n,v)=>n+v.alarm,0)]
 }))
 let node=k=>button(fields[k]+' '+fmt(r[k]),"pick('"+k+"')",metric===k?'on':'')
 $('flow').innerHTML=[['auto','−→','employed','＋→','wages','＋→','privateQ','＋→','total','↷ 下季预期'],['profit','＋→','investment','＋→','capital','↷ 下季采用','auto'],['effective','＋→','compute','−→','available','＋→','procure','＋→','given','−→','S'],['D','＋→','visible','←＋','M','←−','R'],['D','×','R','→','P','←−','service']].map(row=>'<div class=flow>'+row.map(k=>fields[k]?node(k):k.startsWith('↷')?'<span class=dash>'+k+'</span>':k).join(' ')+'</div>').join('')
 $('diagnosis').innerHTML='不满 D = 30% × '+fmt(r.U)+'（失业）＋ 25% × '+fmt(r.I)+'（分配）＋ 25% × '+fmt(r.S)+'（基本品缺口）＋ 20% × '+fmt(r.E)+'（物价）。<br>监控联网 '+fmt(r.effective)+' 级，占用 '+fmt(r.compute)+' 点算力，花费 '+fmt(r.security)+'。活跃度下降 '+fmt(r.activism)+' 个百分点，增长剩余 '+fmt(r.growth)+'%，革命每次推进剩余 '+fmt(r.progress)+'%。<br>国库 '+fmt(r.carry)+' − 上季欠款 '+fmt(last?.arrears||0)+' ＋ 本季收支 '+fmt(r.net)+' = 净头寸 '+fmt(r.balance-r.arrears)+'。<br><em>'+(r.review==null?'本季不进行半年危机检查。':'半年检查 '+fmt(r.review)+(r.alarm?' 达到 45，下季产能减损 12%。':' 未达 45。'))+(r.damage?' 上季触发的冲击正在生效。':'')+'</em>'
 $('vote').innerHTML='<p>从同一季末分别试算下一季。首选 <b>'+labels[r.choice]+'</b>，相对当前路线的分差为  '+fmt(r.gap)+'，转向门槛 '+p.friction+'。'+(mode==='auto'?'下季实行 '+labels[r.next]+'。':'固定路线只记录意向。')+'</p>'+table(['下季政策','内销','外向','平台','政治损失','财政压力','加权分'],r.offers.map(x=>[labels[x.plan],...[x.domestic,x.offshore,x.platform,x.loss,x.budget,x.score].map(fmt)]))+threshold(r)
 $('ledger').innerHTML=table(['指标','当前','上季','对照'],keys.map(k=>[fields[k],fmt(r[k]),fmt(last?.[k]),fmt(q[k])]))
}
$('mode').innerHTML=names.map(k=>'<option value="'+k+'">'+labels[k]+'</option>').join('')
$('metric').innerHTML=keys.map(k=>'<option value="'+k+'">'+fields[k]+'</option>').join('')
$('metric').onchange=e=>pick(e.target.value)
$('mode').onchange=e=>go(names.indexOf(e.target.value))
$('years').onchange=e=>{year=+e.target.value;update()}
$('levers').oninput=e=>{let k=e.target.id;p[k]=+e.target.value;$('o'+k).value=p[k];update()}
$('time').oninput=e=>seek(+e.target.value-1)
$('pin').onclick=()=>{lock={params:{...p},mode};update()}
$('unpin').onclick=()=>{lock=null;update()}
$('plot').onclick=e=>{let b=$('plot').querySelector('svg').getBoundingClientRect();seek(Math.round(((e.clientX-b.left)*1000/b.width-86)*(year*4-1)/872))}
$('play').onclick=()=>{if(liveTimer)return stop();if(idx>=year*4-1)seek(0);$('play').innerText='暂停';liveTimer=setInterval(()=>{seek(idx+1);if(idx>=year*4-1)stop()},350)}
$('step').onclick=()=>{stop();seek(idx+1)}
function csv(){
 let head=['观察组',...Object.values(fields),...Object.values(opt).map(x=>x[0])]
 let rows=[head.join(',')]
 function add(path,id,params){for(let r of path)rows.push([id,...Object.keys(fields).map(k=>labels[r[k]]||r[k]),...Object.keys(opt).map(k=>params[k])].join(','))}
 series.forEach((a,i)=>add(a,labels[names[i]],p));if(lock)add(com,'固定'+labels[lock.mode],lock.params)
 return '\ufeff'+rows.join('\r\n')
}
$('save').onclick=()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv;charset=utf-8'}));a.download='季度政治经济对照.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
function threshold(r){
 const a=r.offers.find(o=>o.plan==='cash'),b=r.offers.find(o=>o.plan==='watch')
 const h=a.domestic-b.domestic,g=p.platform/100
 const e=(1-g)*(a.offshore-b.offshore)+g*(a.platform-b.platform)
 const cross=Math.abs(h-e)>1e-8?-100*e/(h-e):null
 const diff=a.score-b.score
 let detail=cross!=null&&cross>=0&&cross<=100?'内销企业权重'+(h>e?'超过':'低于')+' <b>'+fmt(cross)+'%</b> 时，现金分数更高。':(Math.abs(e)+Math.abs(h)<1e-8?'两者得分相同。':'在全部内销权重下，'+(diff>0?'现金':'监控')+'得分更高。')
 return '<div class=note><b>只比较现金与监控</b>　现金减监控的分差为 '+plus(diff)+'。<br>内销企业分差 '+plus(h)+'，其他企业分差 '+plus(e)+'。'+detail+'<br><small>此处固定当前季末状态、平台占比和其他参数，仅重新加权下一季收益。全局第一名仍可能是其他路线。门槛只影响是否换政策。</small></div>'
}

load(0)


