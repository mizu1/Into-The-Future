"""Currency backing scenarios in game units. Run directly for the reproducible report."""
import csv, json
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
P=json.loads((ROOT/'docs/经济配方.json').read_text(encoding='utf8'))['P']
K={f'K{i}':(P[f'K{i}']['O']['算力'],P[f'K{i}']['I']['电力']) for i in range(1,6)}
# Percent modifiers to minting, interest. Neutral starting gold at zero debt/reserves.
LAW={
 'metal':('贵金属本位','Precious metal standard','',5,[(-7,4),(-3,0),(0,0),(5,-6)]),
 'fiat':('信用货币','Fiat money','itf_modern_banking',6,[(-8,12),(0,6),(6,0),(9,-4)]),
 'power':('能源本位','Energy standard','itf_modern_banking itf_smart_grid',9,[(-10,9),(-3,4),(6,-3),(10,-5)]),
 'compute':('算力本位','Compute standard','itf_modern_banking itf_compute_cluster',9,[(-14,14),(-5,6),(8,-2),(14,-4)]),
 'output':('生产力本位','Productivity standard','itf_modern_banking itf_smart_grid itf_compute_cluster itf_agi itf_automation_economics',10,[(-16,16),(-6,7),(9,-4),(16,-7)])}
THRESHOLDS=[.45,.85,1.20]
BANDS=['失锚','偏紧','稳定','充足']
def local(power,demand,compute,orders,robots,pm):
    c,e=K[pm]
    # Demand includes the power used by the centre. Never charge it twice.
    available=max(0,power-max(0,demand-compute*e/c))
    usable=min(compute,available*c/e,orders+.2*compute)
    grid=min(power,demand+.2*power,power*min(1,power/max(1,demand)))
    return grid,usable,robots

def scores(gdp,reserves,gold,debt,balance,states,population=1,access=None):
    size=max(.25,gdp) # annual GDP in millions
    flows=[local(*s) for s in states]
    grid,compute,robot=(sum(col) for col in zip(*flows))
    access=access if access is not None else [1]*len(states)
    capacity=sum((p/100+a/50+r/4)*m/3 for (p,a,r),m in zip(flows,access,strict=True) if p>0)/max(1,population)
    return [.85+.40*min(1,reserves)+.35*min(1,gold/(size*5))-.50*debt,
        .96+min(.35,max(-.35,4*balance))-.72*debt,grid/(size*100),compute/(size*50),
        min(2,capacity)]

def band(s):return sum(s>=v for v in THRESHOLDS)
def run():
    normal=(140,130,82,74,6,'K2')
    cases=[
        ('起步',1,0,0,0,0,[(0,0,0,0,0,'K1')]),
        ('金矿和储备',1,.70,6,0,.01,[(0,0,0,0,0,'K1')]),
        ('财政稳健',1,.1,0,0,.07,[(45,42,0,0,0,'K1')]),
        ('高债赤字',1,0,0,.92,-.06,[normal]),
        ('工业齐备',1,.2,0,0,0,[normal]),
        ('供电受损',1,.2,0,0,0,[(112,130,82,74,6,'K2')]),
        ('非机房负荷吃满供电',1,.2,0,0,0,[(103,130,82,74,6,'K2')]),
        ('两州错配',1,.2,0,0,0,[(103,130,82,74,6,'K2'),(150,0,0,0,0,'K2')]),
        ('闲置机房',1,.2,0,0,0,[(140,130,82,0,6,'K2')]),
        ('自动化不足',1,.2,0,0,0,[(140,130,82,74,1,'K2')]),
        ('等比放大',2,.2,0,0,0,[normal,normal],2),
        ('零分母',0,0,0,0,0,[(0,0,0,0,0,'K1')])]
    all_scores=[scores(*c[1:]) for c in cases]
    model=dict(laws=list(LAW.values()),K=K,cuts=THRESHOLDS,names=BANDS,cases=cases,
               pms=[P[key]['n'] for key in K])
    template=(ROOT/'tools/currency.html').read_text(encoding='utf8')
    (ROOT/'docs/货币锚定制度试算.html').write_text(
        template.replace('__MODEL__',json.dumps(model,ensure_ascii=False)),encoding='utf8')
    assert all_scores[4]==all_scores[10]
    assert all_scores[6][3]==all_scores[7][3]==0
    assert scores(*cases[4][1:],access=[0])[4]==0
    assert scores(0,*cases[4][2:])[4]==all_scores[4][4]
    assert all_scores[4][3]>all_scores[5][3]>0 and all_scores[8][3]<.45
    assert all_scores[9][3]>1.2 and 0<all_scores[9][4]<all_scores[4][4]
    assert band(all_scores[0][0])==2 and band(all_scores[3][1])==0
    for k,(c,e) in K.items():
        assert abs(local(e+75,e+75,c,c,0,k)[1]-c)<1e-7
        assert local(75,e+75,c,c,0,k)[1]==0
    path=ROOT/'docs/货币锚定压力测试.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['情景','GDP（百万）','储备占上限','周产金','债务占上限','年化固定结余占GDP','人口（百万）','各州[发电,总用电,算力,算力需求,机器人投入,工艺]','货币锚','覆盖率%','档位','铸币修正%','国债利率修正%'])
        for case,raw in zip(cases,all_scores):
            for (_,info),s in zip(LAW.items(),raw):
                w.writerow([*case[:6],case[7] if len(case)>7 else 1,json.dumps(case[6]),info[0],round(s*100,2),BANDS[band(s)],*info[4][band(s)]])
    mixes=[]
    for info,idx,issue,rate in product(LAW.values(),range(4),[(0,0),(20,10),(-15,-8)],[(0,0),(-5,-20),(0,20)]):
        mint,interest=info[4][idx]
        mixes.append((mint+issue[0]+rate[0],interest+issue[1]+rate[1]))
    assert len(mixes)==180 and min(min(pair) for pair in mixes)>-50
    print('12 scenarios, 60 evaluations, 180 policy mixes',[(min(x),max(x)) for x in zip(*mixes)])
    for c,s in zip(cases,all_scores):print(c[0],[round(v*100,1) for v in s])
if __name__=='__main__':run()
