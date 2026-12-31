"""Compile visible terminal research from the audited material & slot requirements."""
import csv,graphlib,re,json,collections
from functools import lru_cache
import itf_dependencies as dep

# Same-era developments have their own dependencies. Keep sector-specific
# bottlenecks out of general research (in particular AGI, ML and the internet).
LINKS="""
cold_chain baking_powder
integrated_circuit computer
instrumentation computer
industrial_arm cnc instrumentation
solar computer
smart_logistics @yard
vision distributed_computing
deep_learning distributed_computing
foundation_model cloud
smart_logistics industrial_arm
mass_market elevator electrical_generation
platform postindustrial
ai_state liability
ai_finance liability
synthetic_rubber electrical_generation
ai_finance @credit
transistor rubber_mastication
container concrete_dockyards computer
smart_grid industrial_arm
warehouse industrial_arm
mobile_radio transistor
composite compression_ignition rubber_mastication
remote_armor composite
joint_platform liability
guided dynamite
jets compression_ignition rubber_mastication
"""
# Each row names a concrete application. Keep generation technologies parallel:
# operating solar power should never require a nuclear reactor.
APPS="""
fusion 生产 可控核聚变 - agi smart_grid
fusion_auto 生产 聚变堆自主运维 - @fusion @factory
assembly 生产 数控机电装配 d01
prefab 生产 预制构件工程 x1
heavy 生产 重型机械自动化 m1 fe1 cu1 pb1 su1 o1 mot1 @assembly
builder 生产 建筑机器人施工 x2 @prefab
process 生产 化工过程测控 fer1 exp1
bore 生产 随钻测量 cr1
steel 生产 电炉过程测控 l1
furnace 生产 电炉闭环控制 l2 @steel
polymer 生产 连续橡胶聚合 sr2
nuclear 生产 核电机组工程 e2
pv 生产 光伏电站工程 e3
gasgrid 生产 燃气机组并网调度 g1
nucgrid 生产 核电并网调度 g2 @nuclear
pvgrid 生产 光伏并网调度 g3 @pv
gaswatch 生产 燃机预测维护 pg1 @gasgrid
nucwatch 生产 核电预测维护 pn1 @nucgrid
pvwatch 生产 光伏预测维护 ps1 @pvgrid
gasauto 生产 燃气电站自主运行 pg2 @gaswatch @factory
nucauto 生产 核电站自主运行 pn2 @nucwatch @factory
pvauto 生产 光伏电站自主运行 ps2 @pvwatch @factory
data 社会 公共经济数据整合 - digital_state cloud
dispatch 社会 智能经济核算 - operations foundation_model @data
allocation 社会 自主经济调度 - @dispatch @agent
agent 社会 自主代理问责 k5 sw6 agi liability @ops
factory 生产 无人化生产线 f3 el2 d5 r5 t3 pap3 cf2 ua4 c5 o2 mot2 @agent @quality @heavy
continuous 生产 自主流程工业 fer3 exp3 @factory @react
smelt 生产 自主冶炼 l3 @factory @furnace
rubbot 生产 自主聚合生产 rub2 @factory @rubber
mine 生产 自主采掘与施工 m2 fe2 cu2 pb2 su2 @factory @heavy
works 生产 自主施工系统 x4 @factory @site
retail 社会 零售需求建模 s2
checkout 生产 自助识别结算 s6 @retail
store 社会 移动商业 s3
service 社会 对话式客户服务 s4
selfservice 社会 自治服务平台 s5 v3 @agent @service
forms 社会 行政数据处理 h1
rules 社会 行政规则引擎 h2 @forms
tax 社会 联网政务申报 h3 h7 @forms
review 社会 行政辅助决策 h4 @rules @tax
limited 社会 公共算法审计 h5 @review
state 社会 自治行政系统 h6 @limited @agent
lab 生产 科学计算 b1
campus 社会 云端教育 b3 @lab
research 生产 自主实验室 b2 sw7 @agent @lab
credit 社会 算法授信与追责 q3
precision 生产 精准农业 w1 gz1 ky1 im1 or1 lv1
farm 生产 农场协同作业 w2 gz2 ky2 im2 or2 @precision
fields 生产 自主农牧业 w3 gz3 ky3 im3 or3 lv2 @factory @farm
plantation 生产 种植园机械化管理 ch1 ct1 dg1 ub1 uz1 uo1 dy1 op1 zr1 @precision
harvest 生产 自主种植与采收 ch2 ct2 dg2 ub2 uz2 uo2 dy2 op2 zr2 @plantation @factory
feedback 生产 自适应过程控制 cf1 ua2
fish 生产 渔业自动作业 uy1 @feedback
fleet 生产 自主渔业船队 uy2 @fish @factory
yard 生产 自动化堆场 n2
lowgrade 生产 低品位矿石分选 - @heavy vision
signals 生产 铁路电子信号 j1
trains 生产 铁路运行图优化 j2 @signals
driver 生产 无人运输责任认证 z2
rail 生产 列车自主运行 j3 @driver @trains
site 生产 智能工地调度 x3 @builder
quality 生产 机器人在线质检 el1 pap2 t2 @feedback
ops 生产 自主运维与审计 k4 sw5
react 生产 化工反应过程优化 fer2 exp2 @process @quality
rubber 生产 智能聚合控制 rub1 @polymer @feedback
arms 军事 自动化枪械装配 arm1
gunbot 军事 自主军械生产 arm2 @arms @factory
missiles 军事 制导弹药装配 mun1
ordnance 军事 自主弹药生产 mun2 @missiles @factory
"""

def generate(emit,section,one,label,zh,en,loc,mod,out,dag,categories,eras,bridges,required_tech,new_buildings,game):
    tree='common/technology/technologies/zz_itf_'
    effects='common/scripted_effects/zz_itf_methods.txt'
    methods='common/production_methods/zz_itf.txt'
    gates=dict((k,v.split()) for k,v in re.findall(r'^(itf_gate_\w+) = \{[^}]+?# requires: (.+)',out[tree+'methods.txt'],re.M))
    def blocks(text):return dict(re.findall(r'^(pm_itf_\w+) = \{(.*?)^\}',text,re.M|re.S))
    def unlock(body):return re.search(r'unlocking_technologies = \{ (\w+) \}',body)[1]
    old=blocks(out[methods])
    req={}
    for key,body in old.items():
        if key.startswith('pm_itf_abatement_'):continue
        t=unlock(body)
        req[key[7:]]=gates.get(t,[t])
    def key(s):
        if s.startswith('@'):return 'itf_app_'+s[1:]
        return 'itf_'+s if 'itf_'+s in dag else s
    for tech,name,english in [('cold_chain','食品冷链配送','Refrigerated food distribution'),('fission','核裂变与燃料循环','Fission and the fuel cycle'),('solar','光伏电池','Solar cells')]:
        label('itf_'+tech,name,english)
    for row in LINKS.strip().splitlines():
        child,*links=map(key,row.split())
        dag[child]=list(dict.fromkeys(dag[child]+links))
    apps={}; finish={"i3":"itf_mobile_internet"}; icons={}
    tabs=dict(zip('生社军',['production','society','military']))
    for row in APPS.strip().splitlines():
        slug,cat,title,*parts=row.split()
        node=key('@'+slug)
        categories[node]=tabs[cat[0]]
        codes=[p for p in parts if p in req]
        more=[key(p) for p in parts if p not in req and p!='-']
        assert codes or slug in ['dispatch','lowgrade','data','allocation','fusion','fusion_auto']
        for code in codes:
            assert code not in finish,code
            finish[code]=node
        apps[node]=codes
        dag[node]=sorted(set(more).union(*(req[c] for c in codes)))
        label(node,title,slug.replace('_',' ').title())
        icons[node]='pm_itf_'+codes[0] if codes else {'fusion':'itf_fission','fusion_auto':'pm_itf_pn2','lowgrade':'pm_itfd_ore_complex','dispatch':'pm_itfd_learn','data':'pm_itfd_data','allocation':'pm_itfd_agi'}[slug]
    assert not {v for vs in dag.values() for v in vs if v not in dag}
    order=list(graphlib.TopologicalSorter(dag).static_order())
    @lru_cache(None)
    def anc(t):return {t}.union(*(anc(x) for x in dag[t]))
    def frontier(ts):return [x for x in ts if not any(x!=y and x in anc(y) for y in ts)]
    for node in order:
        if node in apps:
            dag[node]=frontier(dag[node])
            eras[node]=max(eras[t] for t in dag[node])
    unbound={}
    for code,needs in req.items():
        if code not in finish:
            f=frontier(needs)
            if len(f)!=1:unbound[code]=f
            else:finish[code]=f[0]
    assert not unbound,unbound
    for code,node in finish.items():
        assert set(req[code])<=anc(node) and node.startswith('itf_'),(code,node)
    for code in required_tech:required_tech[code]=[finish[code.lower()]]
    # Preserve base game category rules; cross-tab icons are mirrored by a single effect.
    primary=collections.defaultdict(list)
    for code,node in finish.items():primary[node].append(code)
    for node in categories:
        if not node.startswith('itf_'):continue
        cat=categories[node]
        path=tree+cat+'.txt'
        links=one('unlocking_technologies',' '.join(t if categories[t]==cat else dep.bridge(cat,t) for t in dag[node]))
        if node in apps:
            out[path]+='\n'+section(node,f'era = era_{eras[node]}\ncategory = {cat}\ntexture = "gfx/itf/{icons[node]}.dds"\n'+links+'\nai_weight = { value = 1 }')
            label(node+'_desc','国家经济计算中心可采用智能核算。' if node.endswith('_dispatch') else '',en[node]+'.')
        else:
            start=out[path].index(node+' = {')
            end=out[path].index('\n}',start)
            body,n=re.subn('unlocking_technologies = [^{]*\\{[^}]*\\}',links,out[path][start:end])
            assert n==1,node
            out[path]=out[path][:start]+body+out[path][end:]
            zh[node+'_desc']=zh[node+'_desc'].split('\n参与解锁')[0].split('\n还需完成')[0]
            en[node+'_desc']=en[node+'_desc'].split('\nAlso requires')[0]
    for k,text in {
        'agi':'通用推理。研究速度 +300%，每周创新力上限 +15。自主运维还需明确代理的责任边界。',
        'fission':'提供核燃料。核电站发电还需完成核电机组工程。',
        'solar':'研究光伏发电原理。并入电厂前先完成光伏电站工程。',
        'instrumentation':'传感器与工业测量。钢厂、油井和化工厂分别研究本行业的过程控制。',
        'smart_grid':'统一输配电标准。燃气、核电与光伏各自研究并网调度，再升级至预测维护。',
        'vision':'识别部件与缺陷。工具厂的自动检验还需机器人在线质检。',
        'app_dispatch':'国家经济计算中心可采用智能经济规划。',
        'app_agent':'明确自主代理的责任边界，允许在监督条件下运行通用智能服务。',
        'app_data':'国家经济计算中心可采用大数据分析。',
        'app_allocation':'国家经济计算中心可采用 AGI 经济调度。'
    }.items():zh['itf_'+k+'_desc']=text
    label('itf_app_fusion','可控核聚变','Controlled nuclear fusion')
    label('itf_app_fusion_auto','聚变堆自主运维','Autonomous fusion operations')
    label('itf_app_fusion_desc','利用通用人工智能优化磁约束和等离子体控制。发电厂可改用磁约束聚变发电，每级供电 720，免用裂变核燃料，持续消耗铜、钢、发动机、计算设备、算力和信息化服务。','Unlocks magnetic confinement fusion at power plants. Produces 720 electricity per level without fission fuel.')
    label('itf_app_fusion_auto_desc','解锁聚变堆机器人巡检。每级额外供电 240，减少技工 360 人和工程师 240 人，需允许自主决策的责任法。','Robotic inspection adds 240 electricity, removing 360 machinist and 240 engineer jobs. Requires autonomous decision authority.')
    label('pm_itf_fusion','磁约束聚变发电','Magnetic confinement fusion')
    label('pm_itf_fusion_auto','聚变堆机器人巡检','Robotic fusion reactor inspection')
    emit('production_methods',section('pm_itf_fusion','''
texture = "gfx/itf/itf_fission.dds"
unlocking_technologies = { itf_app_fusion }
disallowing_laws = { law_industry_banned }
building_modifiers = {
    workforce_scaled = {
        goods_input_steel_add = 24
        goods_input_copper_add = 18
        goods_input_engines_add = 20
        goods_input_itf_computers_add = 8
        goods_input_itf_compute_add = 5
        goods_input_itf_software_add = 4
        goods_output_electricity_add = 720
    }
    level_scaled = {
        building_employment_machinists_add = 420
        building_employment_engineers_add = 300
    }
}''')+section('pm_itf_fusion_auto','''
texture = "gfx/itf/pm_itf_pn2.dds"
unlocking_technologies = { itf_app_fusion_auto }
unlocking_production_methods = { pm_itf_fusion }
unlocking_laws = { law_itf_system law_itf_corporate law_itf_person }
disallowing_laws = { law_industry_banned }
building_modifiers = {
    workforce_scaled = {
        goods_input_itf_robots_add = 4
        goods_input_itf_ai_services_add = 4
        goods_input_itf_compute_add = 4
        goods_input_itf_software_add = 2
        goods_output_electricity_add = 240
    }
    level_scaled = {
        building_employment_machinists_add = -360
        building_employment_engineers_add = -240
    }
}'''),'zz_itf_fusion')
    slots='common/production_method_groups/zz_itf.txt'
    for anchor,code in [('pm_itf_g3','pm_itf_fusion'),('pm_itf_ps2','pm_itf_fusion_auto')]:
        line='\t\t'+anchor+'\n'
        assert out[slots].count(line)==1
        out[slots]=out[slots].replace(line,line+'\t\t'+code+'\n')
    newfx=dep.emit_bridges(categories,dag,emit,section,label,zh,en,loc,eras)
    for node,icon in icons.items():out[tree+'dependencies.txt']=out[tree+'dependencies.txt'].replace('/'+node+'.dds','/'+icon+'.dds')
    for t in categories:
        if not t.startswith('itf_'):continue
        n=[zh[x] for x in dag if x.startswith('itf_') and t in dag[x]]
        zh[t+'_desc']=re.sub(r'\n参与解锁：.*','',zh[t+'_desc'])
        if n:zh[t+'_desc']+='\n后续研究：'+'、'.join(n)+'。'
    for t,codes in primary.items():
        names=list(dict.fromkeys(zh['pm_itf_'+c] for c in codes))
        zh[t+'_desc']=(zh[t+'_desc']+'\n完成研究即可解锁工艺：'+'、'.join(names)+'。').strip()
        en[t+'_desc']+='\nUnlocks: '+', '.join(en['pm_itf_'+c] for c in codes)+'.'
    # Keep old hidden technology IDs for loaded games, retire the per-research checks.
    migration=''
    for t in order:
        if t not in apps or t.startswith("itf_app_fusion"):continue
        checks=sorted(x for x in anc(t) if x not in apps and x.startswith('itf_')) + sorted(x for x in anc(t) if x not in apps and not x.startswith('itf_'))
        migration+=section('if',section('limit','NOT = { has_technology_researched = '+t+' }\n'+'\n'.join('has_technology_researched = '+x for x in checks))+'add_technology_researched = '+t)
    emit('scripted_effects',section('itf_upgrade_routes',migration),'zz_itf_upgrade')
    migrate='if = { limit = { has_variable = itf_methods_v140 NOT = { has_variable = itf_methods_v150 } } itf_upgrade_routes = yes }'
    out[effects]=section('itf_reconcile_methods','set_variable = itf_in_method_check\n'+migrate+'\n'+newfx+'remove_variable = itf_in_method_check\nset_variable = itf_methods_v150')
    hooks='common/on_actions/zz_itf_methods.txt'
    out[hooks]=out[hooks].replace('v140','v150')
    for code,node in finish.items():
        k='pm_itf_'+code;body=old[k]
        changed=body.replace(one('unlocking_technologies',unlock(body)),one('unlocking_technologies',node)+'\n\t# prior: '+' '.join(req[code]))
        assert changed!=body
        out[methods]=out[methods].replace(k+' = {'+body+'}',k+' = {'+changed+'}')
    build='common/buildings/zz_itf.txt'
    for code,(slug,*_) in new_buildings.items():
        k='building_itf_'+slug+' = {'
        body=out[build].split(k,1)[1].split('\n}',1)[0]
        out[build]=out[build].replace(k+body,k+body.replace(unlock(body),finish[code.lower()]))
    assert not any('itf_gate_' in v for k,v in out.items() if '/technologies/' not in k and '/scripted_effects/zz_itf_upgrade' not in k),[ (k,re.findall(r'itf_gate_\w+',v)[:2]) for k,v in out.items() if 'itf_gate_' in v and '/technologies/' not in k ]

    for pm,tech in [('ore_deep','heavy'),('ore_complex','lowgrade')]:
        path='common/production_methods/zz_itf_distribution.txt'
        body=out[path].split('pm_itfd_'+pm+' = {',1)[1].split('\\n}',1)[0]
        out[path]=out[path].replace(body,body.replace(unlock(body),key('@'+tech)))
        zh[key('@'+tech)+'_desc']+='\\n解锁铜矿工艺：'+zh['pm_itfd_'+pm]+'。'
    # 1.15 sorts eras by technology_cost. Vanilla V costs 17,500.
    costs={era:18000+(era-6)*1000 for era in range(6,11)}
    assert list(costs.values())==sorted(set(costs.values())) and costs[6]>17500
    emit('technology/eras','\n'.join(one('era_'+str(e),'technology_cost = '+str(c)) for e,c in costs.items()))
    vanilla_names={}
    for file in ('production_methods','laws'):
        path=game/'localization/simp_chinese'/(file+'_l_simp_chinese.yml')
        if path.exists():
            vanilla_names.update(re.findall(r'^\s*([\w-]+):\d*\s*"([^"]+)"',path.read_text(encoding='utf-8-sig'),re.M))
    def title(t):
        text=zh.get(t,loc.get(t,vanilla_names.get(t,t)))
        for _ in range(5):
            if '$' not in text:break
            text=re.sub(r'\$(\w+)\$',lambda m:vanilla_names.get(m[1],m[0]),text)
        return text
    def tier(t):return {'production':'生产','society':'社会','military':'军事'}[categories[t]]
    catalog={t:dict(p=dag[t],era=eras[t],cat=categories[t],name=title(t),tab=tier(t),jobs=[]) for t in order}
    with (mod/'docs/工艺研究路线.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['生产方式','科技页','时代','最后一项研究','直接前置（全部）','法律（任选）','配套生产方式','脚本键'])
        for path,data in out.items():
            if not path.startswith('common/production_methods/'):continue
            for pm,body in re.findall(r'^(pm_itf\w+) = \{(.*?)^\}',data,re.S|re.M):
                if 'unlocking_technologies =' not in body:continue
                t=unlock(body)
                assert t in catalog,(pm,t)
                assert len(re.search(r'unlocking_technologies = \{([^}]+)\}',body)[1].split())==1
                def values(k):
                    v=re.search(k+r' = \{([^}]+)\}',body)
                    return ' / '.join(title(i) for i in v[1].split()) if v else ''
                law=values('unlocking_laws')
                slots=values('unlocking_production_methods')
                job=title(pm)
                catalog[t]['jobs'].append([job,law,slots,pm])
                writer.writerow([job,tier(t),eras[t],title(t),' + '.join(title(x) for x in dag[t]),law,slots,pm])
    with (mod/'docs/科技前置与效果.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['分页','时代','研究','直接前置（全部）','直接解锁工艺','说明','基础研究成本'])
        for t,v in catalog.items():
            if t.startswith('itf_'):writer.writerow([tier(t),eras[t],title(t),' + '.join(title(x) for x in dag[t]),'、'.join(j[0] for j in v['jobs']),zh[t+'_desc'].replace('\n',' '),costs[eras[t]]])
    txt=json.dumps(catalog,ensure_ascii=False,separators=(',',':'))
    (mod/'docs/研究路线.json').write_text(txt,encoding='utf8')
    page=(mod/'tools/research.html').read_text('utf8')
    (mod/'docs/未来科技树.html').write_text(page.replace('/*NODES*/',txt),encoding='utf8')
