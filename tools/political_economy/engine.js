// 所有流量按季，所有末值在下一季开始时才可用。金额、商品、人数均为标准化单位。
const {min,max}=Math, clip=(x,a=0,b=1)=>min(b,max(a,x))
const labels={free:'自由采用',limit:'放缓替代',cash:'现金保障',goods:'公共服务',watch:'数字监控',mixed:'服务与监控',auto:'跟随工业家'}
const opt={
 start:['初始自动化 %',0,85,10],tech:['每年技术前沿推进 / 百分点',0,12,2],invest:['利润再投资 %',0,85,35],jobs:['每百元投资增加岗位',0,40,8],speed:['用工调整比例 %',5,100,50],export:['外部订单 / 季',0,70,37],consume:['工资家庭消费倾向 %',40,100,95],priceAdj:['价格响应 %',0,60,18],
 tax:['工资税 %',0,40,12],div:['私人分红税 %',0,65,20],public:['公共分红份额 %',0,100,55],cash:['补偿失去工资的比例 %',0,100,55],buy:['季度采购上限',0,45,20],budget:['初始国库',0,600,180],credit:['信用上限',0,500,120],rate:['年息 %',0,30,5],fixed:['常规开支 / 季',0,25,6],
 level:['监控机构等级',0,5,4],cost:['满级监控成本 / 预期产值 %',0,20,5],power:['可用供电 %',20,150,100],cpu:['全国算力',10,200,100],outage:['断供起始年 · 0 关闭',0,30,0],length:['断供持续季度',1,12,3],organize:['基础组织能力',0,100,70],risk:['冲突对资本的损失权重 %',0,100,55],home:['内销企业权重 %',0,100,55],platform:['其余企业中平台占比 %',0,100,40],friction:['转向所需净优势',0,15,2]}
const init=Object.fromEntries(Object.entries(opt).map(([k,v])=>[k,v[3]]))
const policies=Object.keys(labels).slice(0,-1)
const fields={t:'季度',plan:'当季路线',choice:'工业家首选',next:'下季路线',front:'技术前沿',auto:'自动化率',capital:'生产资本',investment:'再投资',extra:'新增岗位存量',employed:'就业',unemp:'失业率',wages:'总工资',cash:'现金补偿',income:'劳动家庭可支配额',privateQ:'国内订单',exports:'外部订单',expected:'预期订单',total:'总订单',capacity:'产能',output:'产出',sales:'成交量',price:'价格指数',revenue:'销售额',profit:'企业利润',laborShare:'劳动份额',privateD:'私人净分红',publicD:'公共分红',taxes:'税收',interest:'利息',carry:'期初国库',balance:'国库',arrears:'未付账款',net:'季度收支',procure:'采购量',spend:'采购开支',given:'配给发放',stock:'物资库存',waste:'仓损及溢出',service:'实际保障',energy:'实际供电',security:'监控开支',compute:'监控占用算力',available:'服务可用算力',effective:'联网等级',U:'失业压力',I:'分配压力',S:'基本品缺口',E:'生活成本压力',D:'社会不满',M:'动员能力',R:'监控强度',P:'潜在危机',visible:'公开动员压力',activism:'运动活跃度减幅（百分点）',growth:'活跃度增长剩余 %',progress:'革命每次推进剩余 %',review:'半年危机检查',alarm:'危机触发',damage:'本季冲突损失率'}
function initial(p){return {auto:p.start,capital:100,extra:0,employed:100,expected:100,price:100,privateD:0,balance:p.budget,arrears:0,stock:0,visible:0,P:0,alarm:0,plan:'free',D:0,visible0:0}}
function quarter(p,s,t,plan){
 const watch=plan==='watch'||plan==='mixed',goods=plan==='goods'||plan==='mixed'
 const outage=p.outage>0&&t>4*(p.outage-1)&&t<=4*(p.outage-1)+p.length
 const energy=min(1,p.power/100)*(outage ? .45 : 1), supply=p.cpu*energy
 const price=s.price/100, interest=max(0,-s.balance)*p.rate/400
 const head=max(0,s.balance+p.credit-s.arrears-p.fixed-interest)
 const desired=watch?p.level:0
 // 监控成本基于季初预期产值，受支付能力、供电与算力限制；公共品使用剩余算力。
 const unit=max(10,s.expected)*price*p.cost/500
 const effective=min(desired*energy,supply/9,unit?head/unit:5), R=.12*desired+.08*effective
 const security=unit*effective, compute=9*effective,available=max(0,supply-compute)
 const front=min(95,p.start+p.tech*t/4)
 const resistance=clip(1-s.visible/110,.15,1)
 const adoption=(plan==='limit' ? .15 : 1)*resistance*min(1,s.capital/100)*energy
 const auto=s.auto+(front-s.auto)*.35*adoption
 const a=auto/100,damage=s.alarm?12:0
 const capacity=(100+65*a+.25*(s.capital-100))*energy*(1-damage/100)
 const target=clip(min(s.expected,capacity)*(1-a)+s.extra,0,100)
 const employed=clip(s.employed+(target-s.employed)*p.speed/100,0,100),unemp=100-employed
 const wages=.8*employed, wageTax=wages*p.tax/100
 const cash=plan==='cash'?min(head,.8*unemp*p.cash/100):0
 const income=wages-wageTax+cash, privateQ=(income*p.consume/100+.35*s.privateD)/price
 const output=max(0,min(capacity,s.expected,max(0,employed-s.extra)/(1-a)+4))
 const spare=max(0,output-privateQ-p.export)
 const procure=goods&&price<=1.03?min(spare,p.buy,available/4,max(0,head-security-cash)/price):0
 const spend=procure*price,total=privateQ+p.export+procure,sales=min(output,total)
 const revenue=sales*price,profit=revenue-wages-output*.17-2
 const investment=max(0,profit)*p.invest/100, pool=max(0,profit)-investment
 const publicD=pool*p.public/100,divTax=(pool-publicD)*p.div/100,privateD=pool-publicD-divTax
 const taxes=wageTax+divTax,net=taxes+publicD-p.fixed-interest-security-spend-cash
 const free=s.balance-s.arrears+net,balance=max(-p.credit,free),arrears=max(0,balance-free)
 // 标准化的最低消费篮子。外需和家庭按同一满足比例分货，公共采购只买余量。
 const actual=income*p.consume/100/price*min(1,output/max(.001,privateQ+p.export))
 const lack=max(0,60-actual), store=s.stock*.96+procure
 const given=min(lack,store),stock=min(40,store-given),waste=s.stock+procure-stock-given
 const service=100*clip((cash/price+given)/max(1,.8*unemp))
 const laborShare=100*wages/max(.001,wages+max(0,profit))
 const U=unemp,I=100-laborShare,S=100*clip((lack-given)/60),E=100*clip((price-1)/.5)
 const D=.30*U+.25*I+.25*S+.20*E
 const activism=6*desired+4*effective,growth=100-9*desired-6*effective,progress=100-14*desired-4*effective
 const M=clip(p.organize+.2*unemp-activism,0,100)
 const visible=D*M/100
 const P=clip(.97*s.P+.04*D*R-.03*service,0,100)
 // 半年复核，积压风险在动员能力恢复时更明显。革命速度只供单独观察。
 const review=t%2===0?clip(visible+P*M/100,0,100):null
 const alarm=review!==null&&review>=45?1:0
 const capital=clip(s.capital*.985+investment,0,250)
 const extra=min(55,s.extra*.98+p.jobs*investment/100)
 return {t,plan,front,auto,capital,investment,extra,employed,unemp,wages,cash,income,privateQ,exports:p.export,expected:s.expected,total,capacity,output,sales,price:s.price,revenue,profit,laborShare,privateD,publicD,taxes,interest,carry:s.balance,balance,arrears,net,procure,spend,given,stock,waste,service,energy:100*energy,security,compute,available,effective,U,I,S,E,D,M,R:R*100,P,visible,activism,growth,progress,review,alarm,damage}
}
function payoffs(p,r){
 // 分数按一个季度的模型金额计，非实际游戏效用。保护资产的动机随资本存量变化。
 const loss=p.risk/100*r.capital*(r.visible+.35*r.P*r.M/100)/100
 const budget=(.18+.65*clip(-r.balance/max(1,p.credit)))*max(0,-r.net)+.06*min(50,r.arrears)
 const base=r.privateD+.45*r.investment-loss-budget
 const domestic=base+.24*(r.privateQ+r.procure)
 const offshore=base+.21*r.auto
 const platform=base+.12*r.auto+.27*r.security+.06*r.compute
 const score=(domestic*p.home+(offshore*(1-p.platform/100)+platform*p.platform/100)*(100-p.home))/100
 return {domestic,offshore,platform,loss,budget,score}
}
function simulate(p,mode='mixed',years=30){
 let s=initial(p),plan=mode==='auto'?'free':mode,rows=[]
 for(let t=1;t<=years*4;t++){
  const r=quarter(p,s,t,plan)
  const after={...r,price:100*clip(r.price/100*(1+p.priceAdj/100*(r.total-r.output)/max(30,r.output)),.55,1.6),expected:clip(.6*r.expected+.4*r.total,0,180)}
  // 不递归搜索。各路线从同一实际季末起步，进行一季静态对照。
  const offers=policies.map(k=>({plan:k,...payoffs(p,quarter(p,after,t+1,k))})).sort((a,b)=>b.score-a.score)
  const best=offers[0],gap=best.score-offers.find(a=>a.plan===plan).score
  r.choice=best.plan;r.next=mode==='auto'&&gap>p.friction?best.plan:plan
  r.offers=offers;r.gap=gap;rows.push(r);plan=r.next
  s=after
 }
 return rows
}
if(typeof module!=='undefined')module.exports={simulate,quarter,initial,init,opt,labels,fields}

