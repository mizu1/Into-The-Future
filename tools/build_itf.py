"""Build the playable Victoria 3 1.15.3 files from the reviewed design tables."""
from pathlib import Path
import re,json,collections,os,graphlib
mod=Path(__file__).resolve().parents[1]
game=Path(os.environ.get('VIC3_GAME','E:/Steam/steamapps/common/Victoria 3/game'))
root=game/'common'
loc=dict(re.findall(r'^\s*([\w-]+):\s*"([^"]+)"',(game/'localization/simp_chinese/inventions_l_simp_chinese.yml').read_text(encoding='utf-8-sig'),re.M))
base={}
for f in sorted((game/'common/technology/technologies').glob('*.txt')):
 t=re.sub('#.*','',f.read_text(encoding='utf-8-sig'))
 for k,b in re.findall(r'^([\w-]+)\s*=\s*\{(.*?)^\}',t,re.S|re.M):
  parents=re.search(r'unlocking_technologies\s*=\s*\{([^}]*)',b)
  base[k]=(loc.get(k,k),int(re.search(r'era\s*=\s*era_(\d+)',b)[1]),parents[1].split() if parents else [],f.name[:2],bool(re.search(r'can_research\s*=\s*no',b)))

def blocks(f):
 t=re.sub('#.*','',f.read_text(encoding='utf-8-sig'))
 return dict(re.findall(r'^([\w-]+)\s*=\s*\{(.*?)^\}',t,re.S|re.M))
goods={k:int(re.search(r'\bcost\s*=\s*(\d+)',v)[1]) for k,v in blocks(root/'goods/00_goods.txt').items() if re.search(r'\bcost\s*=\s*(\d+)',v)}
wage={k:float(re.search(r'wage_weight\s*=\s*([\d.]+)',v)[1]) for f in (root/'pop_types').glob('*.txt') for k,v in blocks(f).items() if 'wage_weight' in v}
pm={k:dict(re.findall(r'(?:goods_|building_employment_)(\w+?)_add\s*=\s*(-?[\d.]+)',v)) for f in (root/'production_methods').glob('*.txt') for k,v in blocks(f).items()}

pages=json.loads((mod/'docs/科技树数据.json').read_text(encoding='utf8'))
eco=json.loads((mod/'docs/经济配方.json').read_text(encoding='utf8'))
P=eco['P']
out={}; zh={}; en={}
def emit(folder,body,name='zz_itf'):
    out[f'common/{folder}/{name}.txt']=body.strip()+'\n'
def label(k,v,english=None):
    zh[k]=v
    if english:en[k]=english
def icon(f):
    assert ((mod if f.startswith('gfx/itf/') else game)/f).is_file(), f
    return '"'+f+'"'
def section(k,lines):
    return k+' = {\n'+'\n'.join('\t'+l for l in lines.splitlines() if l.strip())+'\n}\n'
def one(k,s): return k+' = { '+s+' }'
def fields(d):return '\n'.join(f'{k} = {v:g}' for k,v in d.items() if v)
def defs(folder):return {k:b for f in (root/folder).glob('*.txt') for k,b in blocks(f).items()}
def attr(obj,k):
    m=re.search(r'\b'+k+r'\s*=\s*"?([^"\s{}]+)',obj)
    return m[1] if m else ''
def listing(obj,k):
    m=re.search(r'\b'+k+r'\s*=\s*\{([^}]*)',obj)
    return m[1].split() if m else []

# The standard start changes nothing. Both opt-in paths share a country effect.
emit('game_rules','''itf_technology_start = {
    default = itf_historical
    itf_historical = {}
    itf_players = { flag = blocks_achievements }
    itf_world = { flag = blocks_achievements }
}''')
emit('scripted_effects',section('itf_grant_industrial_eras','\n'.join(f'add_era_researched = era_{i}' for i in range(1,6))+'\n# add_era_researched skips technologies with can_research = no.\nif = { limit = { NOT = { has_technology_researched = sericulture } } add_technology_researched = sericulture }\nset_variable = itf_industrial_eras_granted'))
emit('on_actions','''on_game_started = {
    on_actions = { itf_schedule_technology }
}

# Some direct starts bypass the lobby. Delay on a country, never on an empty scope.
itf_schedule_technology = {
    trigger = { OR = { has_game_rule = itf_players has_game_rule = itf_world } }
    effect = {
        random_country = {
            limit = { is_country_alive = yes }
            trigger_event = { id = itf_start.1 days = 1 }
        }
    }
}

on_game_started_after_lobby = {
    on_actions = { itf_start_technology }
}

itf_start_technology = {
    effect = { itf_apply_technology_rule = yes }
}''')
out['events/itf_start.txt']='''namespace = itf_start

itf_start.1 = {
    type = country_event
    hidden = yes
    immediate = { itf_apply_technology_rule = yes }
}
'''
out['common/scripted_effects/zz_itf.txt']+='''\nitf_apply_technology_rule = {
    if = {
        limit = { has_game_rule = itf_players }
        every_country = {
            limit = { is_player = yes NOT = { has_variable = itf_industrial_eras_granted } }
            itf_grant_industrial_eras = yes
        }
    }
    else_if = {
        limit = { has_game_rule = itf_world }
        every_country = {
            limit = { NOT = { has_variable = itf_industrial_eras_granted } }
            itf_grant_industrial_eras = yes
        }
    }
}
'''
emit('decisions','''itf_skip_victorian_technology = {
    is_shown = {
        is_player = yes
        NOT = { has_variable = itf_industrial_eras_granted }
    }
    possible = { is_player = yes }
    when_taken = {
        custom_tooltip = itf_grant_tech_tt
        hidden_effect = { itf_grant_industrial_eras = yes }
    }
    ai_chance = { value = 0 }
}''')
label('rule_itf_technology_start','走向未来：开局科技','Into the Future: starting research')
for k,n,d,nn,dd in [
('historical','正常开局','保留起始科技。也可在游戏内使用一次本国决议。','Historical','Use starting technology. A one-time national decision remains available.'),
('players','跳过原版科技（仅玩家）','进入新战局时，各玩家国家完成第Ⅰ至Ⅴ时代研究。日期与产业不变。','Skip vanilla research (players)','Players start with eras I to V. The date and economy are unchanged.'),
('world','跳过原版科技（全球）','开局所有现存国家完成第Ⅰ至Ⅴ时代研究。可能造成短时卡顿和产业需求剧变。','Skip vanilla research (world)','All existing countries start with eras I to V. This may cause a temporary pause.')]:
    label('setting_itf_'+k,n,nn);label('setting_itf_'+k+'_desc',d,dd)
label('itf_skip_victorian_technology','走向未来：一键完成原版科技','Into the Future: complete vanilla research')
label('itf_skip_victorian_technology_desc','仅本国一次性完成第Ⅰ至Ⅴ时代全部研究。保留当前日期、法律和建筑，后续科技仍须研究。','Complete eras I to V once for this country only. Keep the current date, laws and buildings.')
label('itf_grant_tech_tt','立即完成本国第Ⅰ至Ⅴ时代研究，包括其他模组放入这些时代的科技。','Complete eras I to V, including any technologies other mods add to these eras.')
# The wider military graph places its first rows beyond the vanilla viewport.
# Shift only this tab. Its reset button uses the same NGUI setting.
emit('defines','NGame = { END_DATE = "2050.1.1" }\nNGUI = { TECH_TREE_MILITARY_INITIAL_POSITION = { -2000 30 } }')
emit('technology/eras','\n'.join(one('era_'+str(i),'technology_cost = '+str(5000+2500*i)) for i in range(6,11)))
ids={v[0]:k for k,v in base.items()}
names=[
'gas_turbine transistor computer industrial_control cnc trucking fission cold_chain integrated_circuit microprocessor switching expert_system industrial_arm container solar instrumentation warehouse vlsi internet distributed_computing machine_learning flexible_manufacturing mobile_radio smart_logistics smart_grid accelerators cloud mobile_internet deep_learning compute_cluster foundation_model vision embodiment autonomous_compute agi autonomous_science general_robot autonomous_transport synthetic_rubber',
'assault_rifles motor_logistics armor_group self_propelled rocket_artillery jets radar carrier_group close_support mechanized main_tank electronic_warfare satnav ship_defense nuclear_navy composite guided stealth digital_infantry drone datalink active_protection network_fire joint_command information_infantry unmanned_ship remote_armor command_ai augmented_infantry joint_platform',
'structuralism critical_theory rights welfare_state development operations mass_market modern_banking deconstruction identity_politics postindustrial systems securitization human_capital dependency ecology network_society intersectionality lifelong knowledge digital_state global_finance trade_liberalization accelerationism privacy post_work platform algorithms fintech ethics ai_safety automation_economics social_dividend ai_state ai_finance liability functionalism']
for p,line in zip(pages,names):
    for o,k in zip([v for v in p['ns'] if v['y']],line.split(),strict=True):
        ids[o['n']]='itf_'+k
assert len(ids)==len(base)+106
dag={k:v[2] for k,v in base.items()}
te=defs('technology/technologies')
pics=['electrical_generation','nco_training','analytical_philosophy','electrical_capacitors','radio','central_banking','mobile_armor','conveyors','international_exchange_standards','macroeconomics']
modifiers={
'结构主义':'country_tech_spread_mult = 0.02','批判理论':'country_weekly_innovation_add = 1','现代人权理论':'state_radicals_from_political_movements_mult = -0.02','福利国家':'state_welfare_payments_mult = 0.03 state_building_itf_material_board_max_level_add = 5','发展经济学':'building_electrics_industry_throughput_add = 0.03','运筹学':'country_bureaucracy_mult = 0.02','解构主义':'country_weekly_innovation_add = 1','身份政治':'country_law_enactment_speed_mult = 0.02','人力资本理论':'state_pop_qualifications_mult = 0.05','依附理论':'country_production_tech_research_speed_mult = 0.02','生态主义':'state_mortality_mult = -0.01','网络社会':'country_tech_spread_mult = 0.03 state_pop_qualifications_mult = 0.05 state_education_access_add = 0.05','交叉性理论':'state_education_access_add = 0.01','知识经济':'country_weekly_innovation_mult = 0.02','金融全球化':'country_loan_interest_rate_mult = -0.02','贸易自由化':'country_tech_spread_mult = 0.02','加速主义':'country_production_tech_research_speed_mult = 0.03','数字权利':'state_radicals_from_political_movements_mult = -0.02','后劳动理论':'state_welfare_payments_mult = 0.03','机器伦理':'country_society_tech_research_speed_mult = 0.02','自动化经济学':'state_pop_qualifications_mult = 0.05'}
modifiers.update({
    '电子计算机': 'country_tech_research_speed_mult = 0.05',
    '互联网': 'country_tech_spread_mult = 0.10 state_education_access_add = 0.02 country_institution_home_affairs_max_investment_add = 1 country_tech_research_speed_mult = 0.10',
    '移动互联网': 'state_education_access_add = 0.03',
    '移动通信': 'building_trade_center_throughput_add = 0.10 state_education_access_add = 0.05',
    '终身教育': 'state_literacy_growth_add = 0.0001',
    '深度学习': 'country_tech_research_speed_mult = 0.10',
    '基础模型': 'country_tech_research_speed_mult = 1.05',
    '通用人工智能': 'country_weekly_innovation_max_add = 15 country_institution_home_affairs_max_investment_add = 1 country_tech_research_speed_mult = 3.00',
    '机器学习': 'country_institution_home_affairs_max_investment_add = 1',
    '电子政务': 'country_institution_home_affairs_max_investment_add = 1',
    '大规模算力集群': 'country_institution_home_affairs_max_investment_add = 1',
    '大规模自主计算': 'country_tech_research_speed_mult = 5.00',
    '自主科研': 'country_tech_research_speed_mult = 1.10',
})
import itf_dependencies as dep
cats=['production','military','society']
categories={k:cats[int(v[3])//10-1] for k,v in base.items()}
categories.update({ids[o['n']]:c for c,p in zip(cats,pages) for o in p['ns'] if o['y']})
for cat,p in zip(cats,pages):
    body=''
    for o in p['ns']:
        if not o['y']: continue
        n=o['n']; key=ids[n]; pre=[ids[v] for v in o['p']];dag[key]=pre
        # Victoria 3 only accepts direct links inside one technology category.
        links=[dep.bridge(cat,t) if categories[t]!=cat else t for t in pre]
        txt=f"era = era_{o['y']+5}\ncategory = {cat}\ntexture = "+icon(attr(te[pics[o['icon']]],'texture'))+'\n'+one('unlocking_technologies',' '.join(links))
        effect=modifiers.get(n)
        if cat=='military':
            if any(s in n for s in ('舰','航母')):effect='ship_hull_damage_mult = 0.025'
            elif any(s in n for s in ('指挥','协同','通信','数据链','后勤','导航')):effect='military_formation_organization_gain_mult = 0.025'
            elif any(s in n for s in ('防护','装甲','雷达','电子','隐身','侦察')):effect='unit_army_defense_mult = 0.02'
            else:effect='unit_army_offense_mult = 0.02'
        if key=='itf_command_ai':effect=None
        if effect:txt+='\n'+one('modifier',effect)
        txt+='\n'+one('ai_weight','value = 2' if cat=='production' else 'value = 1')
        body+=section(key,txt)+'\n'
        label(key,n,key[4:].replace('_',' ').title())
        label(key+'_desc',o['u']+'。'+(o['d'].split('。')[0]+'。' if cat=='production' else '研究效果见下方。'),en[key]+'.')
    emit('technology/technologies',body,'zz_itf_'+cat)
zh['itf_functionalism_desc']=pages[2]['ns'][-1]['d']
en['itf_functionalism_desc']='Can different physical systems realize the same mental state? Study minds by their causal roles in perception, inference and action.'
zh['itf_liability_desc']='把逐案追究个人过失，改为预先指定审批者、运营系统、企业或独立财产承担赔偿。研究后仍需通过授权法。'
zh['itf_synthetic_rubber_desc']='解锁合成橡胶厂。与工业仪表共同开放石油连续聚合。'
zh['itf_modern_banking_desc']='建立统一的发行与贴现制度。解锁现代银行管理，以及日志中的铸币和国债利率决议。'
zh['itf_command_ai_desc']='研究指挥辅助系统，为无人作战平台提供前置知识。无人平台生产须另获法律授权。'
# Laws are alternatives. Multi-tech recipes are compiled by itf_methods below.
auth=['law_itf_'+k for k in ['manual','review','system','corporate','person']]
gates={i:auth[1:] for i in ['H4','Q3','SW5']}
gates.update({i:auth[2:] for i in ['H5','K4','V3','S5','F3','J3','Z2','Q4','B2','R4']})
gates['H6']=[auth[2],auth[4]]
gates.update({i:auth[2:] for i in 'C5 D5 R5 K5 L3 M2 O2 X4 T3 FE2 CU2 PB2 SU2 SW6 SW7 PAP3 FER3 EXP3 MOT2 ARM2 MUN2 RUB2 W3 GZ3 KY3 IM3 OR3 LV2 CF2 CH2 CT2 DG2 UB2 UZ2 UO2 DY2 OP2 ZR2 UY2 UA4 EL2 PG2 PN2 PS2'.split()})

assert all(v in dag for ps in dag.values() for v in ps)
list(graphlib.TopologicalSorter(dag).static_order())

# Commodity names and generated input/output modifier metadata
gloc=dict(re.findall(r'^\s*(\w+):\s*"([^"]+)"',(game/'localization/simp_chinese/goods_l_simp_chinese.yml').read_text(encoding='utf-8-sig'),re.M))
gkeys={v:k for k,v in gloc.items() if k in goods}
gkeys['电话']='telephones'
roles=dict(zip(eco['roles'],'laborers machinists engineers clerks shopkeepers farmers bureaucrats academics capitalists'.split()))
gtext=mt=''
for (n,price),slug,pic in zip(eco['new'].items(),'chips computers robots compute ai_services nuclear_fuel software uav'.split(),'copper radios locomotives electricity telephones sulfur paper radios'.split(),strict=True):
    k='itf_'+slug; gkeys[n]=k
    label(k,'计算设备' if n=='设备' else n,'Drones' if n=='无人机' else slug.replace('_',' ').title())
    tex=icon('gfx/interface/icons/goods_icons/'+pic+'.dds')
    opts='local = yes' if n=='算力' else 'traded_quantity = 4'
    gtext+=section(k,f'texture = {tex}\ncost = {price}\ncategory = industrial\n{opts}\nprestige_factor = 3')
    for side,color,suffix in [('input','bad','投入'),('output','good','产出')]:
        m=f'goods_{side}_{k}_add'
        mt+=section(m,f'decimals = 1\ncolor = {color}\ngame_data = {{ ai_value = 0 }}')
        label(m,n+suffix,en[k]+' '+side);label(m+'_desc','建筑每级满员时的'+n+suffix+'量。',en[m]+' at full employment.')
emit('goods',gtext);emit('modifier_type_definitions',mt)

# Single dedicated production group per new factory, built from existing economic groups.
new_buildings={
 'SW1':('software','building_government_administration',500,2),
 'SR1':('rubber','chemicals_industry',700,3),
 'C1':('chips','electrics_industry',800,4),'D1':('computers','electrics_industry',600,3),
 'R1':('robotics','motor_industry',800,4),'K1':('datacenter','power_plant',1000,5),
 'A0':('models','building_government_administration',500,2),'U1':('fuel','chemicals_industry',900,4),
 'V1':('business','building_trade_center',200,1),'Z1':('freight','building_railway',300,2),'UA1':('uav','electrics_industry',700,3)}
groups=defs('production_method_groups')
pmdefs=defs('production_methods')
extra=collections.defaultdict(list)
custom={};buildings=bg=pmtext=groups_out=sv=''
new_building_pmgs={}
for i,(slug,pic,cost,infra) in new_buildings.items():
    rec=P[i];key='building_itf_'+slug;group='pmg_itf_'+slug;custom[rec['b']]=group
    label(key,rec['b'],slug.title()+' facility');label(group,rec['b']+'工艺',slug.title()+' process')
    typ='light_industry' if i in ('V1','A0','Z1','SW1') else 'heavy_industry'
    bg+=section('bg_itf_'+slug,f'parent_group = bg_{typ}\ninfrastructure_usage_per_level = {infra}')
    sv+=f'itf_build_{slug} = {cost}\n'
    tx=icon(f'gfx/interface/icons/building_icons/{pic}.dds')
    back=icon(f'gfx/interface/icons/building_icons/backgrounds/building_panel_bg_{typ}.dds')
    requirement='possible = { has_building = building_lead_mine }' if i=='U1' else ''
    pm_groups=group+(' pmg_itf_automation_rubber' if i=='SR1' else '')
    new_building_pmgs[key]=pm_groups.split()
    buildings+=section(key,f'''building_group = bg_itf_{slug}
icon = {tx}
city_type = city
levels_per_mesh = 50
unlocking_technologies = {{ {ids[rec['t']]} }}
{requirement}
production_method_groups = {{ {pm_groups} }}
required_construction = itf_build_{slug}
ai_value = {{ value = 1000 }}
ownership_type = self
background = {back}''')
    for suffix,desc in [('throughput_add','吞吐量'),('construction_efficiency_add','建造效率')]:
        label(key+'_'+suffix,rec['b']+desc,slug+' '+suffix)
label('building_itf_uav','无人机厂','Drone factory');label('pmg_itf_uav','无人机厂工艺','Drone factory process')
building_inject_groups={
 'building_chemical_plant':['pmg_itf_automation_building_chemical_plant'],
 'building_explosives_factory':['pmg_itf_automation_building_explosives_factory'],
 'building_electrics_industry':['pmg_itf_automation_electrics_industry'],
 'building_power_plant':['pmg_itf_automation_power_plant'],
}
def render_building_injects():
    return ''.join(section('INJECT:'+b,section('production_method_groups',' '.join(gs))) for b,gs in building_inject_groups.items())
building_injects=render_building_injects()
emit('buildings',buildings+'\n'+building_injects);emit('building_groups',bg);emit('script_values',sv)
for g,cn,eng in [('pmg_itf_automation_building_chemical_plant','肥料厂自动化工艺','Fertilizer plant automation'),('pmg_itf_automation_building_explosives_factory','炸药厂自动化工艺','Explosives factory automation'),('pmg_itf_automation_rubber','合成橡胶厂自动化工艺','Synthetic rubber automation'),('pmg_itf_automation_electrics_industry','电子厂自动化工艺','Electronics factory automation'),('pmg_itf_automation_power_plant','发电厂自动化工艺','Power plant automation')]:
    label(g,cn,eng)
for g in ('pmg_itf_automation_building_chemical_plant','pmg_itf_automation_building_explosives_factory','pmg_itf_automation_rubber','pmg_itf_automation_electrics_industry','pmg_itf_automation_power_plant'):extra[g].append('pm_automation_disabled')

def template(a):
    while a['pre']:a=P[a['pre']]
    return a['src'].split(' + ')
def vector(i):
    a=P[i]
    return {'goods_input_'+gkeys[k]+'_add':v for k,v in a['I'].items()}|{'goods_output_'+gkeys[k]+'_add':v for k,v in a['O'].items()}|{'building_employment_'+roles[k]+'_add':v for k,v in a['J'].items()}
def parse_pm(k):
    return {('goods_'+n if n.startswith(('input_','output_')) else 'building_employment_'+n)+'_add':float(v) for n,v in pm[k].items()}
def sub(a,b):
    v=a.copy()
    for k,x in b.items():v[k]=v.get(k,0)-x
    return {k:x for k,x in v.items() if x}
def groupof(k):
    gs=[g for g,obj in groups.items() if k in listing(obj,'production_methods')]
    assert len(gs)==1,(k,gs)
    return gs[0]
# When the baseline has multiple PM slots, subtract the ones that stay active.
# Replace the automation slot instead of stacking two labour reductions.
overrides={'M1':'pmg_steam_automation_building_coal_mine','L2':'pmg_automation_building_steel_mill','O1':'pmg_automation_building_automotive_industry','W1':'pmg_harvesting_process_building_wheat_farm'}
overrides.update({'M2':overrides['M1'],'O2':overrides['O1'],'L3':overrides['L2']})
overrides['T3']='pmg_automation_building_tooling_workshop'
for prefix,ore in [('FE','iron'),('CU','copper'),('PB','lead'),('SU','sulfur')]:
    for level in ('1','2'):
        overrides[prefix+level]=f'pmg_steam_automation_building_{ore}_mine'
# Autonomous haulage replaces vanilla rail haulage in fully automated mines.
haul_info={
    'HAUL_M':('pmg_train_automation_building_coal_mine','pm_diesel_pump_building_coal_mine'),
    'HAUL_FE':('pmg_train_automation_building_iron_mine','pm_diesel_pump_building_iron_mine'),
    'HAUL_CU':('pmg_train_automation_building_copper_mine','pm_diesel_pump_building_copper_mine'),
    'HAUL_PB':('pmg_train_automation_building_lead_mine','pm_diesel_pump_building_lead_mine'),
    'HAUL_SU':('pmg_train_automation_building_sulfur_mine','pm_diesel_pump_building_sulfur_mine'),
}
mine_haul={'M2':'HAUL_M','FE2':'HAUL_FE','CU2':'HAUL_CU','PB2':'HAUL_PB','SU2':'HAUL_SU'}
automation_en={'PAP1':'DCS and online quality control','PAP2':'Robotic roll handling and smart logistics','PAP3':'Autonomous paper mill','FER1':'Instrumentation and distributed control','FER2':'Advanced process control and robotic packaging','FER3':'Autonomous fertilizer plant','EXP1':'Continuous nitration and remote control','EXP2':'Robotic hazardous operations and in-line inspection','EXP3':'Unmanned explosives plant','MOT1':'Robotic machining and assembly','MOT2':'Autonomous engine plant','ARM1':'Robotic small-arms line','ARM2':'Autonomous arms factory','MUN1':'Robotic loading and in-line inspection','MUN2':'Autonomous ammunition plant','RUB1':'Advanced process control and robotic finishing','RUB2':'Autonomous polymerization unit',
 'W1':'Precision agriculture','W2':'Autonomous field machinery','W3':'Lights-out farm','GZ1':'Precision agriculture','GZ2':'Autonomous field machinery','GZ3':'Lights-out farm','KY1':'Precision agriculture','KY2':'Autonomous field machinery','KY3':'Lights-out farm','IM1':'Precision agriculture','IM2':'Autonomous field machinery','IM3':'Lights-out farm','OR1':'Precision agriculture','OR2':'Autonomous field machinery','OR3':'Lights-out farm','LV1':'Automated feeding and processing','LV2':'Lights-out ranch','CF1':'Precision cultivation and mechanized harvesting','CF2':'Autonomous plantation','CH1':'Precision cultivation and mechanized harvesting','CH2':'Autonomous plantation','CT1':'Precision cultivation and mechanized harvesting','CT2':'Autonomous plantation','DG1':'Precision cultivation and mechanized harvesting','DG2':'Autonomous plantation','UB1':'Precision cultivation and mechanized harvesting','UB2':'Autonomous plantation','UZ1':'Precision cultivation and mechanized harvesting','UZ2':'Autonomous plantation','UO1':'Precision cultivation and mechanized harvesting','UO2':'Autonomous plantation','DY1':'Precision cultivation and mechanized harvesting','DY2':'Autonomous plantation','OP1':'Precision cultivation and mechanized harvesting','OP2':'Autonomous plantation','ZR1':'Precision cultivation and mechanized harvesting','ZR2':'Autonomous plantation','UY1':'Sonar fish-finding and automated trawling','UY2':'Unmanned fishing fleet and processing mothership','UA1':'Remote-control and survey drones','UA2':'Agricultural and consumer drones','UA3':'Intelligent drones','UA4':'Autonomous drone-swarm production line','EL1':'Robotic assembly and in-line inspection','EL2':'Autonomous electronics factory','PG1':'Predictive maintenance and robotic inspection (gas)','PG2':'Unattended gas power plant','PN1':'Predictive maintenance and robotic inspection (nuclear)','PN2':'Unattended nuclear power plant','PS1':'Predictive maintenance and robotic inspection (solar)','PS2':'Unattended solar power plant'}
supply=dep.supply_checker(P,ids,dag,new_buildings,listing,pmdefs)
changes={}
active={}; required_tech={}
for i,a in P.items():
    if a['t']=='原版' or i.startswith('HAUL'):continue
    code=i; key='pm_itf_'+code.lower()
    label(key,P[code]['n'],{'SW1':'Custom programming','SW2':'Packaged software','SW3':'Cloud enterprise applications',
        'SW4':'AI-assisted development','SW5':'Agent-assisted operations','SW6':'AGI operations','SW7':'Autonomous software operations','SR1':'Coal-based synthesis','SR2':'Continuous petrochemical polymerization'}.get(code,automation_en.get(code,code+' '+a['b'])))
    v=vector(i); techs=[ids[t] for t in a['t'].split('+')]
    automation='anchor' in a
    is_new=a['b'] in custom and not automation
    keep=[];basepm=None
    if automation:
        g=a['g']; basepm=None; keep=a.get('anchors',[a['anchor']]); is_new=False
        tex=attr(te['vulcanization'],'texture')
        if a['anchor'].startswith('pm_itf_'):
            bcode=a['anchor'][len('pm_itf_'):].upper()
            v=sub(v,vector(bcode))
            if len(keep)==1:
                techs+=required_tech.get(bcode,[ids[t] for t in P[bcode]['t'].split('+')])
        else:
            v=sub(v,parse_pm(a['anchor']))
            techs+=listing(pmdefs[a['anchor']],'unlocking_technologies')
    elif is_new:
        g=custom[a['b']]
        tex=attr(te["vulcanization"],"texture") if i.startswith("SR") else attr(te[pics[next(o['icon'] for p in pages for o in p['ns'] if o['n']==a['t'].split('+')[0])]],'texture')
    else:
        old=template(a); basepm=old[0] if i.startswith('H') else old[-1]
        tex=attr(pmdefs[basepm],'texture')
        g=overrides.get(i) or groupof(basepm)
        keep=old if i in overrides else [x for x in old if x!=basepm]
        for x in keep:v=sub(v,parse_pm(x))
        if i in mine_haul:
            # The endgame mine requires autonomous haulage; its delta is also
            # removed from this PM so the combined recipe matches P[i].
            hc=mine_haul[i]
            v=sub(v,sub(vector(hc),parse_pm(basepm)))
            keep=['pm_itf_'+hc.lower()]
        techs+=listing(pmdefs[basepm],'unlocking_technologies')
        if i in ('L2','L3','T3'):
            # The automation slot supplies only the difference over the active base.
            anchor='T2' if i=='T3' else 'L1'
            keep=['pm_itf_'+anchor.lower()]
            v=sub(vector(i),vector(anchor))
        if i.startswith('H'):keep=[] # professionalism is an independent, selectable slot
    if code in gates:techs.append('itf_liability')
    supply_keep=[] if len(keep)>1 else keep
    missing=supply(i,techs,supply_keep)
    if missing:
        changes[key]=missing
        techs+=missing
    extra[g].append(key)
    required_tech[i]=list(dict.fromkeys(techs))
    txt='texture = '+icon(tex)+'\n'+one('unlocking_technologies',' '.join(required_tech[i]))+'\n'
    if code in gates:txt+=one('unlocking_laws',' '.join(gates[code]))+'\n'
    if keep:txt+=one('unlocking_production_methods',' '.join(keep))+'\n'
    if i.startswith(('F','Y')) or i in overrides or automation or a.get('ban'):txt+=one('disallowing_laws','law_industry_banned')+'\n'
    # Preserve essential original non-economic outputs, e.g. construction and bureaucracy.
    state={};country={};shares={}
    pollution=a.get('pol')
    if pollution is not None:
        assert isinstance(pollution,(int,float)) and pollution>=0,(i,pollution)
        if pollution:state['state_pollution_generation_add']=pollution
    elif basepm and i not in overrides:
        # Do not silently inherit emissions from a vanilla base PM (e.g. solar
        # and nuclear once copied the oil-fired plant's 40 pollution).
        assert not re.search(r'state_pollution_generation_add\s*=\s*[1-9]',pmdefs[basepm]),('missing explicit pol',i,basepm)
    if i.startswith('H'):
        country['country_bureaucracy_add'],state['state_tax_capacity_add']=map(int,re.findall(r'\d+',a['m']))
    if i in ('B1','B2','B3'):
        country['country_weekly_innovation_add'],qual=map(int,re.findall(r'\d+',a['m']))
        state['state_pop_qualifications_mult']=qual/100
    if i[0] in ('N','J'):state['state_infrastructure_add']=int(re.search(r'\d+',a['m'])[0])
    if i.startswith('X'):
        country['country_construction_add']=float(re.search(r'[\d.]+',a['m'])[0])
        state['state_construction_mult']=.01
    if i.startswith('Q'):
        shares={'building_capitalists_shares_add':10,'building_shopkeepers_shares_add':1}
    if state:txt+=section('state_modifiers',section('workforce_scaled',fields(state)))
    if country:txt+=section('country_modifiers',section('workforce_scaled',fields(country)))
    bmods=''
    for k,vs in [('workforce_scaled',{k:v for k,v in v.items() if k.startswith('goods_')}),('level_scaled',{k:v for k,v in v.items() if k.startswith('building_')}),('unscaled',shares)]:
        if vs:bmods+=section(k,fields(vs))
    txt+=section('building_modifiers',bmods)
    if not is_new or i in ('SW3','SW4','SW5','SW6','SW7'):
        for mat in a['I']:
            if mat in ('算力','电力') and v.get('goods_input_'+gkeys[mat]+'_add',0)>0:txt+='required_input_goods = '+gkeys[mat]+'\n'
    pmtext+=section(key,txt)+'\n'
    active[i]=(g,key,v)
# Helper PMs injected into vanilla train-automation groups. They carry no output
# of their own; P[haul] is a full recipe over the diesel-pump base only so the
# generic reconstruction and economics checks stay comparable.
for hc,(hg,hbase) in haul_info.items():
    ha=P[hc]; hk='pm_itf_'+hc.lower()
    label(hk,ha['n'],'Autonomous haulage')
    hd=sub(vector(hc),parse_pm(hbase))
    htxt='texture = '+icon(attr(pmdefs['pm_rail_transport_mine'],'texture'))+'\n'
    htechs=[ids[t] for t in ha['t'].split('+')]
    missing=supply(hc,htechs,[hbase])
    if missing:changes[hk]=missing
    htxt+=one('unlocking_technologies',' '.join(htechs+missing))+'\n'
    htxt+=one('unlocking_production_methods',hbase)+'\n'
    htxt+=one('disallowing_laws','law_industry_banned')+'\n'
    hb=''
    for k,vs in [('workforce_scaled',{x:y for x,y in hd.items() if x.startswith('goods_')}),
                 ('level_scaled',{x:y for x,y in hd.items() if x.startswith('building_')})]:
        if vs:hb+=section(k,fields(vs))
    htxt+=section('building_modifiers',hb)
    if hd.get('goods_input_electricity_add',0)>0:htxt+='required_input_goods = electricity\n'
    pmtext+=section(hk,htxt)+'\n'
    extra[hg].append(hk)
# Opt-in end-of-pipe abatement: available only while a building runs a PM
# whose base pollution is at least 5. Do not change any existing PM recipe.
abatement_min_pollution=5
def pm_blocks(text):
    return dict(re.findall(r'^([\w-]+)\s*=\s*\{(.*?)^\}',text,re.S|re.M))
abatement_pollution={}
for k,body in {**pmdefs,**pm_blocks(pmtext)}.items():
    m=re.search(r'state_pollution_generation_add\s*=\s*(-?[\d.]+)',body)
    if m:abatement_pollution[k]=float(m[1])
explicit_pol={}
for code,entry in P.items():
    if 'pol' in entry and not code.startswith('HAUL'):
        explicit_pol['pm_itf_'+code.lower()]=float(entry['pol'])
abatement_pollution.update(explicit_pol)
def pm_list(body):
    m=re.search(r'production_methods\s*=\s*\{([^}]*)\}',body)
    return m.group(1).split() if m else []
abatement_groups={g:pm_list(body) for g,body in groups.items()}
for g,keys in extra.items():
    abatement_groups.setdefault(g,[]).extend(keys)
vanilla_buildings=defs('buildings')
abatement_buildings={}
for b,body in vanilla_buildings.items():
    m=re.search(r'production_method_groups\s*=\s*\{([^}]*)\}',body)
    if m:abatement_buildings[b]=m.group(1).split()
for b,lst in building_inject_groups.items():
    abatement_buildings.setdefault(b,[]).extend(lst)
abatement_buildings.update({b:list(gs) for b,gs in new_building_pmgs.items()})
def read_loc(path):
    f=game/path
    return dict(re.findall(r'^\s*([\w-]+):\s*"([^"]+)"',f.read_text(encoding='utf-8-sig'),re.M)) if f.is_file() else {}
vbuild_loc=read_loc('localization/simp_chinese/buildings_l_simp_chinese.yml')
vpm_loc=read_loc('localization/simp_chinese/production_methods_l_simp_chinese.yml')
abatement_clean=[];abatement_audit=[];abatement_default=False
for b in sorted(abatement_buildings):
    pmgs=abatement_buildings[b]
    qual=[];seen=set()
    bn=zh.get(b,vbuild_loc.get(b,b))
    for g in pmgs:
        for pmk in abatement_groups.get(g,[]):
            val=abatement_pollution.get(pmk)
            if val is None:continue
            if pmk not in seen:
                seen.add(pmk)
                abatement_audit.append([b,bn,g,pmk,zh.get(pmk,vpm_loc.get(pmk,pmk)),f'{val:g}','是' if val>=abatement_min_pollution else '否','是' if pmk.startswith('pm_itf_') else '否'])
            if val>=abatement_min_pollution and pmk not in qual:qual.append(pmk)
    if not qual:continue
    slug=b.removeprefix('building_')
    grp='pmg_itf_abatement_'+slug
    clean='pm_itf_abatement_'+slug
    if not abatement_default:
        pmtext+=section('pm_itf_abatement_none','texture = '+icon('gfx/interface/icons/production_method_icons/no_automation.dds'))+'\n'
        label('pm_itf_abatement_none','无末端治理','No abatement')
        abatement_default=True
    label(grp,'末端治理工艺','Abatement process')
    label(clean,'末端治理','End-of-pipe abatement')
    ctxt='texture = '+icon('gfx/itf/itf_ecology.dds')+'\n'
    ctxt+=one('unlocking_technologies','itf_ecology')+'\n'
    ctxt+=one('unlocking_production_methods',' '.join(qual))+'\n'
    ctxt+=one('disallowing_laws','law_industry_banned')+'\n'
    ctxt+='required_input_goods = electricity\n'
    ctxt+=section('state_modifiers',section('workforce_scaled','state_pollution_generation_add = -5'))
    ctxt+=section('building_modifiers',section('workforce_scaled','goods_input_electricity_add = 2'))
    pmtext+=section(clean,ctxt)+'\n'
    extra[grp].extend(['pm_itf_abatement_none',clean])
    if b in new_building_pmgs:
        new_building_pmgs[b].append(grp)
        pat=re.compile(r'('+re.escape(b)+r' = \{.*?production_method_groups = \{ )[^}]*(\})',re.S)
        buildings,n=pat.subn(lambda m:m.group(1)+' '.join(new_building_pmgs[b])+' '+m.group(2),buildings,count=1)
        assert n==1,('abatement new building inject',b)
    else:
        building_inject_groups.setdefault(b,[]).append(grp)
    abatement_clean.append((b,grp,clean,qual))
assert abatement_clean
building_injects=render_building_injects()
import csv
with (mod/'docs/反污染生产方式清单.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['建筑键','建筑名称','生产方式组','生产方式键','生产方式名称','污染生成值','达到5','是否模组PM'])
    w.writerows(abatement_audit)
with (mod/'docs/模组污染值.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['编号','建筑','生产方式','污染生成值'])
    for code,entry in P.items():
        if 'pol' in entry:
            w.writerow([code,entry['b'],zh.get('pm_itf_'+code.lower(),entry['n']),entry['pol']])
for g,keys in extra.items():
    if g.startswith('pmg_itf_'):
        groups_out+=section(g,'texture = '+icon('gfx/interface/icons/generic_icons/mixed_icon_base.dds')+'\n'+section('production_methods','\n'.join(keys)))
    else:
        groups_out+=section('INJECT:'+g,section('production_methods','\n'.join(keys)))
emit('production_method_groups',groups_out)


# AI governance: always retain a human-only fallback. The four alternatives
# all require the same technology, including on direct, late-game starts.
group='lawgroup_itf_liability'
emit('law_groups',section(group,'law_group_category = power_structure\nbase_enactment_days = 140\nideological_opinion_impact = 0.5'))
label(group,'智能决策与责任','Automated decisions and liability')
laws=''
for k,(name,english,pic,level,requires,mods,description) in zip(auth,[
 ('人工决策','Human decisions','appointed_bureaucrats',0,'',{},'保留人工决定权。可以使用计算、检索、规则核验和普通机械自动化。'),
 ('人机协同责任','Human approval','elected_bureaucrats',20,'itf_liability',{'country_bureaucracy_mult':-0.01,'state_pop_qualifications_mult':0.02},'系统提出建议，签字人可以否决并承担责任。开放人工签字和算法金融，保留人工复核成本。'),
 ('系统责任','System liability','regulatory_bodies',40,'itf_liability itf_ai_safety',{'country_bureaucracy_mult':-0.05,'state_radicals_from_political_movements_mult':-0.03},'运营者先通过强制保险和公共基金赔付，再追偿。允许有限和广泛自主决策，审计与赔付管理占用行政力。'),
 ('法人责任','Corporate liability','corporate_state',35,'itf_liability itf_modern_banking',{'state_capitalists_investment_pool_efficiency_mult':-0.05},'部署企业对外负责，预留赔偿准备金。可委托商业决策和有限行政，公共裁决仍由人类终审。'),
 ('AI人格化','Electronic personhood','technocracy',50,'itf_liability itf_ai_safety itf_agi',{'country_bureaucracy_mult':-0.02,'state_radicals_from_political_movements_mult':0.04},'登记的电子主体以专属财产承担责任，运营方承担不足部分。允许广泛自主，合法性争议加剧。')
],strict=True):
    lines=[f'group = {group}','icon = '+icon('gfx/interface/icons/law_icons/'+pic+'.dds'),f'progressiveness = {level}']
    if requires:lines.append(one('unlocking_technologies',requires))
    if mods:lines.append(section('modifier',fields(mods)))
    laws+=section(k,'\n'.join(lines+[one('ai_enact_weight_modifier','value = 0')]))
    label(k,name,english);label(k+'_desc',description,english+'.')
# Parties have distinct preferences, rather than arbitrary unconditional support.
stances={'liberal':[0,2,1,-1,-2],'proletarian':[0,1,2,-1,-2],'laissez_faire':[0,1,-1,2,1],
         'paternalistic':[2,0,-1,-1,-2],'materialist':[-1,0,1,0,2],'interventionist':[0,1,2,0,-1]}
opinions=['strongly_disapprove','disapprove','neutral','approve','strongly_approve']
welfare_votes={'liberal':[2,1],'interventionist':[1,2],'materialist':[1,0],'laissez_faire':[-1,0]}
ideology_text=''
security_stances={'liberal':'strongly_disapprove','proletarian':'disapprove','laissez_faire':'strongly_disapprove','paternalistic':'approve','materialist':'approve','interventionist':'approve'}
for ideol,scores in stances.items():
    opinion=section(group,'\n'.join(f'{k} = {opinions[v+2]}' for k,v in zip(auth,scores,strict=True)))
    if ideol in welfare_votes:
        opinion+=section('lawgroup_welfare','\n'.join(f'law_itf_{k} = {opinions[v+2]}' for k,v in zip(['income_support','services'],welfare_votes[ideol],strict=True)))
    if ideol in security_stances:
        opinion+=section('lawgroup_internal_security','law_itf_digital_surveillance = '+security_stances[ideol])
    ideology_text+=section('INJECT:ideology_'+ideol,opinion)
emit('ideologies',ideology_text)
security_support={
 'authoritarian':'strongly_approve','fascist':'strongly_approve','integralist':'strongly_approve','despotic_utopian':'strongly_approve','managerial':'strongly_approve','technocratic':'strongly_approve','military_absolutist':'strongly_approve','tokugawa_loyalist_movement':'strongly_approve','tokugawa_loyalist_movement_2':'strongly_approve',
 'militarist':'approve','militant':'approve','meritocratic':'approve','positivist':'approve','loyalist':'approve','corporatist':'approve',
 'patriotic':'disapprove','communist':'disapprove','vanguardist':'disapprove','anti_communist_movement':'disapprove',
 'liberal_modern':'strongly_disapprove','liberal_leader':'strongly_disapprove','liberal_movement':'strongly_disapprove','liberal_republican_movement':'strongly_disapprove','national_liberal_movement':'strongly_disapprove','radical':'strongly_disapprove','radical_movement':'strongly_disapprove','humanitarian':'strongly_disapprove','ilustrado':'strongly_disapprove','universalist':'strongly_disapprove','universalist_modern':'strongly_disapprove',
}
security_text=''
for ideol,stance in security_support.items():
    security_text+=section('INJECT:ideology_'+ideol,section('lawgroup_internal_security','law_itf_digital_surveillance = '+stance))
emit('ideologies',security_text,'zz_itf_security')
# Seed a baseline for new countries only when no member of the group is in force.
absent=one('NOR',' '.join('has_law = law_type:'+k for k in auth))
emit('on_actions','on_game_started = { on_actions = { itf_seed_law } }\n'+section('itf_seed_law',section('effect',section('every_country',one('limit',absent)+'\nactivate_law = law_type:'+auth[0]))),'zz_itf_law')
for k,n,eng,pic,tech,level,inst,mods,desc,edesc in [
 ('income_support','全民基本收入（差额保障）','Basic income floor','old_age_pension','itf_post_work',110,{'state_welfare_payments_add':.10,'state_dependent_wage_mult':.10},{},'国库补足符合原版条件的低收入或失业劳动力；每级福利额外增加正常工资10个百分点，并提高受扶养人口收入10%。未实现按人头等额支付。','Raises the means-tested welfare floor by 10 points per level and increases dependent income by 10% per level. Not a flat per-capita payment.'),
 ('services','全民基本服务','Universal basic services','public_health_insurance','itf_welfare_state itf_rights',105,{'state_education_access_add':.02,'state_mortality_mult':-.02,'state_food_security_add':.02,'state_pop_qualifications_mult':.02,'state_pollution_generation_add':-1},{'country_bureaucracy_mult':-.03},'将增量用于教育、医疗、食品与人力资本：每级受教育机会 +2%、死亡率 −2%、粮食安全 +2%、人口资格 +2%，并使污染生成 −1（满级 −5）；连同机构基础粮食安全，满级粮食安全合计 +20%。保留基础福利，公共网络占用行政力。','Adds education, health, food and qualifications per level: +2% education access, -2% mortality, +2% food security, +2% qualifications and -1 generated pollution (-5 at level 5); with the institution baseline, food security reaches +20% at level 5. Uses administrative capacity.'),
 ]:
    key='law_itf_'+k
    lines=['group = lawgroup_welfare','icon = '+icon('gfx/interface/icons/law_icons/'+pic+'.dds'),f'progressiveness = {level}',one('unlocking_technologies',tech),'institution = institution_social_security',section('institution_modifier',fields(inst))]
    if mods:lines.append(section('modifier',fields(mods)))
    laws+=section(key,'\n'.join(lines+[one('ai_enact_weight_modifier','value = 0')]))
    label(key,n,eng);label(key+'_desc',desc,edesc)
laws+=section('law_itf_dividend','''group = lawgroup_economic_system
parent = law_cooperative_ownership
icon = "gfx/interface/icons/law_icons/cooperative_ownership.dds"
progressiveness = 110
unlocking_technologies = { itf_social_dividend }
disallowing_laws = { law_serfdom law_women_in_the_fields }
modifier = {
    country_private_construction_allocation_mult = 0.35
    country_government_dividends_efficiency_add = 0.65
    building_company_government_dividends_add = 1.0
    country_free_charters_add = 1
    building_group_bg_manufacturing_allowed_collectivization_add = 1.0
    building_group_bg_extraction_allowed_collectivization_add = 1.0
    building_group_bg_power_allowed_collectivization_add = 1.0
    building_group_bg_private_infrastructure_allowed_collectivization_add = 1.0
    building_group_bg_arts_allowed_collectivization_add = 1.0
}
ai_enact_weight_modifier = { value = 0 }''')
label('law_itf_dividend','全民基本分红','Universal basic dividend')
label('law_itf_dividend_desc','公司总部政府分红 +100 个百分点，取消本法的职工额外分红和强制再投资。计入基础和科技后，国有分红效率达到 100%。公共收益进入国库。物资配给由福利法「全民基本服务」解锁，无需通过本法。','Company government dividends +100 points, 100% public dividend efficiency including base and technology. No extra worker share or mandatory reinvestment. Existing ownership is unchanged. Rationing requires Universal basic services, independently of this law.')
laws+=section('law_itf_digital_surveillance', '''group = lawgroup_internal_security
icon = "gfx/interface/icons/law_icons/secret_police.dds"
progressiveness = -25
unlocking_technologies = { itf_internet }
institution = institution_home_affairs
modifier = {
	country_institution_home_affairs_max_investment_add = -5
}
institution_modifier = {
	political_movement_radicalism_add = -0.06
	political_movement_activism_growth_mult = -0.09
	country_revolution_progress_mult = -0.04
}
ai_enact_weight_modifier = { value = 0 }''')
label('law_itf_digital_surveillance','数字监控','Digital surveillance')
label('law_itf_digital_surveillance_desc','监控妨碍政治组织，激进派人数照常变化。每级国内安全体系使运动活跃度降低 6 个百分点、活跃度增长降低 9%、革命时钟每次推进量降低 14%（含原版机构的 10%）。每个联网等级额外降低 4 个百分点、6%、4%，占用 1% 行政力和 5% 公共调配能力。满级联网合计降低 50 个百分点、75%、90%。互联网、机器学习、电子政务、大规模算力集群、通用人工智能各增加一级上限。供电、算力和财政状况按季核定，详见自动化与社会压力季报。','Surveillance impedes organization without directly changing radical numbers. Per level, activism falls by 6 points, activism growth by 9% and revolution progress per tick by 14% (including the original 10%). Each connected level adds reductions of 4 points, 6% and 4%, costing 1% bureaucracy and 5% of dispatch capacity. Fully connected totals are 50 points, 75% and 90%. Internet, machine learning, digital government, compute clusters and AGI each unlock one level. Resources are reviewed quarterly.')
assert 'radicals_from' not in laws.split('law_itf_digital_surveillance = {',1)[1].split('\n}',1)[0]
assert 'country_institution_home_affairs_max_investment_add = -5' in laws.split('law_itf_digital_surveillance = {',1)[1].split('\n}',1)[0]
assert 'parent = law_secret_police' not in laws.split('law_itf_digital_surveillance = {',1)[1].split('\n}',1)[0]
for tech_name,file in [('itf_internet','production'),('itf_machine_learning','production'),('itf_digital_state','society'),('itf_compute_cluster','production'),('itf_agi','production')]:
    body=out['common/technology/technologies/zz_itf_'+file+'.txt'].split(tech_name+' = {',1)[1].split('\n}',1)[0]
    assert 'country_institution_home_affairs_max_investment_add = 1' in body,tech_name
assert 'country_institution_home_affairs_max_investment_add = 1' not in out['common/technology/technologies/zz_itf_production.txt'].split('itf_computer = {',1)[1].split('\n}',1)[0]
# Vic3 pops have no age attribute; the closest engine-native proxy for old-age
# support is dependents. Cancel general workforce welfare payments while the
# vanilla pension law is active, keeping its dependent-wage and related effects.
laws+=section('INJECT:law_old_age_pension',section('institution_modifier',fields({'state_welfare_payments_add':-0.3})))
assert 'INJECT:law_old_age_pension' in laws and 'state_welfare_payments_add = -0.3' in laws
emit('laws',laws)

# Two independent temporary instruments. Each expires automatically, so effects
# cannot accumulate and a dormant country doesn't require monthly scripts.
policies=[
 ('issue','货币发行','Issuance',[
 ('expand','增发货币','Expand issuance',{'country_minting_mult':.20,'country_loan_interest_rate_mult':.10,'state_tax_collection_mult':-.03},'铸币收入修正 +20%，国债利率修正 +10%。税收征集修正 −3%，模拟征收滞后。'),
 ('reserve','收缩发行','Restrict issuance',{'country_minting_mult':-.15,'country_loan_interest_rate_mult':-.08},'铸币收入修正 −15%，国债利率修正 −8%。减少当期收入换取融资信用。')]),
 ('rate','利率政策','Interest rates',[
 ('cut','降息','Lower rates',{'country_loan_interest_rate_mult':-.20,'country_minting_mult':-.05},'国债利率修正 −20%，铸币收入修正 −5%。财政让出部分收入以压低融资成本。'),
 ('raise','加息','Raise rates',{'country_loan_interest_rate_mult':.20,'state_capitalists_investment_pool_efficiency_mult':.05},'国债利率修正 +20%，资本家投资池效率 +5%。用较高国债成本换取储蓄动员。')])]
md=ds=''
for axis,cn,eng,choices in policies:
    lock=one('NOR',' '.join('has_modifier = itf_'+suffix for suffix,*_ in choices))
    for suffix,n,english,mods,desc in choices:
        key='itf_'+suffix
        md+=section(key,'icon = '+icon('gfx/interface/icons/timed_modifier_icons/modifier_statue_positive.dds')+'\n'+fields(mods))
        label(key,n,english);label(key+'_desc',desc,english+' for 180 days.')
        dec='itf_policy_'+suffix
        ds+=section(dec,'\n'.join([one('is_shown','is_player = yes has_technology_researched = itf_modern_banking'),one('possible',lock),one('when_taken',one('add_modifier',f'name = {key} days = 180')),one('ai_chance','value = 0')]))
        label(dec,cn+'：'+n,eng+' - '+english)
        label(dec+'_desc',desc+' 持续180天，同组到期前不能重选。',english+' for 180 days. The other instrument remains independent.')
emit('decisions',ds,'zz_itf_finance')
emit('static_modifiers',md)
import itf_mandate
itf_mandate.generate(emit,section,one,label,out,defs,P)
import itf_law_axes
axes=itf_law_axes.generate(emit,section,one,label,out,zh,opinions,root)
import itf_accelerationism
itf_accelerationism.generate(emit,section,one,label,out)
import itf_liability_events
itf_liability_events.generate(emit,section,one,label,out)
import itf_ai_events
itf_ai_events.generate(emit,section,one,label,out)
import itf_abundant_depression
itf_abundant_depression.generate(emit,section,one,label,out)
zh['itf_software_desc']='软件公司提供的程序、平台和运维。电子制表每级采购2单位。查看日志中的「查看信息化服务买家」。'
en['itf_software_desc']='Business software, hosted applications and maintenance. See the software buyers decision.'
# Resolve the earliest usable era from all hard prerequisites (including laws).
import sys
art={}
eras={key:v[1] for key,v in base.items()}
eras.update({ids[o['n']]:5+o['y'] for p in pages for o in p['ns'] if o['y']})
import itf_methods,itf_cavalry
bridges=dep.emit_bridges(categories,dag,emit,section,label,zh,en,loc,eras)
pmtext=itf_methods.generate(emit,section,one,label,zh,en,loc,eras,pmtext,bridges,changes)
# No new building should open with an unavailable default production method.
for i,(slug,*_) in new_buildings.items():
    initial='pm_itf_'+i.lower()
    if initial not in changes:continue
    first=pmtext.split(initial+' = {',1)[1].split('\n}',1)[0]
    key='building_itf_'+slug
    old=buildings.split(key+' = {',1)[1].split('\n}',1)[0]
    before=one('unlocking_technologies',ids[P[i]['t']])
    after=one('unlocking_technologies',listing(first,'unlocking_technologies')[0])
    assert before in old
    buildings=buildings.replace(old,old.replace(before,after))
emit('buildings',buildings+'\n'+building_injects)
with (mod/'docs/工艺供应前置.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    import csv
    audit=csv.writer(fp)
    audit.writerow(['编号','建筑或产线','工艺','补充的必要科技','参考投入'])
    for key,extras in changes.items():
        code=key.removeprefix('pm_itf_').upper()
        rec=P[code]
        audit.writerow([code,rec['b'],rec['n'],'、'.join(zh.get(t,loc.get(t,t)) for t in extras),'、'.join(('计算设备' if n=='设备' else n)+f'{q:g}' for n,q in rec['I'].items())])
print('Additional supply requirements:',len(changes))
emit('production_methods',pmtext)
itf_cavalry.generate(emit,section,one,label,zh)
def decorate(k,kind,era):
    art[k]=(kind,era,zh[k])
for key,era in axes.items():decorate(key,'law',era)
for k in dag:
    if k not in base:decorate(k,'tech',eras[k])
for k,n in zip(auth+['law_itf_income_support','law_itf_services','law_itf_dividend'],[5,9,10,9,10,9,6,10],strict=True):
    decorate(k,'law',n)
decorate('law_itf_digital_surveillance','law',6)
for n in eco['new']:
    decorate(gkeys[n],'goods',min(max(eras[t] for t in required_tech[i]) for i in active if n in P[i]['O']))
for i,(slug,*_) in new_buildings.items():
    for kind in ('building','pmg'):decorate(kind+'_itf_'+slug,kind,eras[ids[P[i]['t']]])
for g,era in [('pmg_itf_automation_building_chemical_plant',7),('pmg_itf_automation_building_explosives_factory',7),('pmg_itf_automation_rubber',8),('pmg_itf_automation_electrics_industry',9),('pmg_itf_automation_power_plant',9)]:decorate(g,'pmg',era)
for i,(_,k,_) in active.items():
    limits=[eras[t] for t in required_tech[i]]
    if i in gates:limits.append(min(art[x][1] for x in gates[i]))
    decorate(k,'pm',max(limits))
import itf_board
board_icons={}
itf_board.generate(emit,section,label,zh,en,goods,art,board_icons)
import itf_receipts
itf_receipts.generate(emit,section,label,mod,out,goods,game)
import itf_distribution
itf_distribution.generate(emit,section,label,zh,en,goods,art,board_icons,out,mod,game)
itf_distribution.reference(mod/'docs/消费补贴商品表.csv',goods)
if '--icons' in sys.argv or '--board-icons' in sys.argv:
    import itf_icons
    itf_icons.designs.update(board_icons)
    itf_icons.build(art, only=None if '--icons' in sys.argv else board_icons)
    if '--icons' in sys.argv:itf_cavalry.build_icons()
import itf_pressure
itf_pressure.generate(emit,label)
import itf_routes
itf_routes.generate(emit,section,one,label,zh,en,loc,mod,out,dag,categories,eras,bridges,required_tech,new_buildings,game)
import itf_future
itf_future.generate(emit,section,one,label,zh,en,out,game,mod)
bound=set()
def attach(match):
    k=match[2]
    if k not in art:return match[0]
    bound.add(k)
    return match[1]+'"gfx/itf/'+k+'.dds"'
for file,body in out.items():
    out[file]=re.sub(r'^((\w+) = \{\n(?:\t[^\n]*\n)*?\t(?:texture|icon) = )"gfx/[^"]+"',attach,body,flags=re.M)
assert bound==art.keys(),art.keys()-bound
for lang,labels in [('simp_chinese',zh),('english',en)]:
    out['localization/'+lang+'/itf_l_'+lang+'.yml']='l_'+lang+':\n'+''.join(' '+k+': '+json.dumps(v,ensure_ascii=False)+'\n' for k,v in labels.items())
for name,s in out.items():
    if name.startswith('events/'):
        from itf_story import illustrate
        s=out[name]=illustrate(s)
    assert s.count('{')==s.count('}'),name
    for path in re.findall(r'"(gfx/[^"]+)"',s):icon(path)
    for key in re.findall(r'^\s*(\w+)\s*=\s*\{',s,re.M):
        if key.startswith(('pm_itf','building_itf','pmg_itf','law_itf')):assert key in zh,key
# Verify the boundaries of the skip and the reachability of the goods chain.
assert set(v[1] for v in base.values()) == set(range(1,6)), "Recheck the vanilla era range"
grant=out['common/scripted_effects/zz_itf.txt']
assert re.findall(r'add_era_researched = era_(\d+)',grant)==list('12345')
assert 'default = itf_historical' in out['common/game_rules/zz_itf.txt']
assert 'has_variable = itf_industrial_eras_granted' in out['common/decisions/zz_itf.txt']
assert set(re.findall(r'era = era_(\d+)', '\n'.join(v for k,v in out.items() if '/technologies/' in k)))=={str(i) for i in range(6,11)}
assert len(active)==len({row[1] for row in active.values()})==176
assert all(groups_out.count('\n\t\t'+k+'\n')==1 for _,k,_ in active.values())
for i,(g,k,v) in active.items():
    assert set(P[i]['t'].split('+'))<=ids.keys(), i
    assert all(n>=0 for n in P[i]['J'].values()), i
    assert g in groups or g.startswith('pmg_itf_'),g
    assert all(name in zh and name in en for name in [k,*[ids[t] for t in P[i]['t'].split('+')]]),i
    # Reconstruct each displayed factory from the actual emitted modifiers and
    # the groups left in place. H includes the professional bureaucracy slot.
    block=pmtext.split(k+' = {',1)[1].split('\n}',1)[0]
    combined=collections.Counter()
    for key,val in re.findall(r'^\s*((?:goods_(?:input|output)|building_employment)_\w+_add) = (-?[\d.]+)',block,re.M):
        combined[key]+=float(val)
    baseline=listing(block,'unlocking_production_methods')
    if 'anchors' in P[i]:baseline=[P[i]['anchor']]
    if i.startswith('H'):baseline=template(P[i])[1:]
    for ref in baseline:
        combined.update(vector(ref[7:].upper()) if ref.startswith('pm_itf_') else parse_pm(ref))
    assert {n:x for n,x in combined.items() if x}=={n:x for n,x in vector(i).items() if x}, (i,combined,vector(i))
    if g.startswith('pmg_steam_automation_building_'):
        if i in mine_haul:
            hc=mine_haul[i]
            hdelta=sub(vector(hc),parse_pm(haul_info[hc][1]))
            assert 'pm_itf_'+hc.lower() in baseline, i
            assert P[i]['J']['劳工']+float(hdelta.get('building_employment_laborers_add',0))>=0,i
        else:
            assert P[i]['J']['劳工']+float(pm['pm_rail_transport_mine']['laborers'])>=0,i
    if i.startswith('T') and i!='T3':
        assert P[i]['J']['劳工']+float(pm['pm_assembly_lines_building_tooling_workshop']['laborers'])>=0,i

def economics(a):
    inputs,revenue=(sum(eco['prices'][n]*q for n,q in a[side].items()) for side in ('I','O'))
    expense=inputs+.08*sum(eco['weights'][r]*n for r,n in a['J'].items())
    if revenue:
        return expense/revenue,(revenue-inputs)/sum(a['J'].values()),revenue-expense
    return expense/float(re.search(r'[\d.]+',a['m'])[0]),0,0

for i in active:
    if i.startswith('Q'):continue  # Ownership has no saleable output.
    a=P[i]
    cost,productivity,surplus=economics(a)
    if a['O']:assert surplus>0 and abs(a['net']-surplus)<.001,i
    if a['pre']:
        old,per_worker,margin=economics(P[a['pre']])
        assert cost<old and (not a['O'] or (productivity>per_worker and surplus>margin)),i
assert len(eco['new'])==8 and len(new_buildings)==11
assert [P['SW'+str(j)]['J']['工程师'] for j in range(4,8)]==[400,180,80,35]
assert sum('信息化服务' in P[k]['I'] for k in active)==92
assert P['SW4']['O']=={'信息化服务':80} and all(P['SW'+str(j)]['O']=={'信息化服务':98} for j in range(5,8))
assert not any(n in P['SW1']['I'] for n in ['算力','智能服务','信息化服务'])
needed=set(eco['new'])
assert needed <= {mat for i in active for mat in P[i]['I']}
available=set(gkeys)-needed
for _ in range(len(needed)):
    available.update({mat for i in active if set(P[i]['I'])<=available for mat in P[i]['O']})
assert needed<=available,needed-available
print('Tech:',len(base),'vanilla +',len(dag)-len(base),'new. PMs:',len(active),'Groups:',len(extra))
for k,v in extra.items():print(k,len(v))
for name,s in out.items():
    f=mod/name; f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(s,encoding='utf-8-sig')


# Publish full reference configurations alongside the in-game slot deltas.
import csv
def amounts(d):
    return '、'.join(('计算设备' if k=='设备' else k)+f' {v:g}' for k,v in d.items() if v) or '无'
with (mod/'docs/试玩版生产方式.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['参考建筑或产线','生产方式','最后解锁科技','参考投入','参考产出','其他效果（设计表）','对照配方','总岗位','净变化',*eco['roles'],*['增减·'+j for j in eco['roles']],'生产方式组','脚本键','试算表编号','法律前置（任选一项）'])
    for i,(g,k,v) in active.items():
        a=P[i]; pre=a['pre']
        before=P[pre]['J'] if pre else {}
        js=[a['J'].get(j,0) for j in eco['roles']]
        delta=[x-before.get(j,0) for x,j in zip(js,eco['roles'])]
        writer.writerow([a['b'],zh[k],' + '.join(zh.get(t,loc.get(t,t)) for t in required_tech[i]),amounts(a['I']),amounts(a['O']),a['m'],P[pre]['n'] if pre else '未建厂',sum(js),sum(delta),*js,*delta,g,k,i,' / '.join(zh[x] for x in gates.get(i,[]))])

    # Both rows describe complete power stations, including the base method.
    for auto in (False,True):
        code='fusion_auto' if auto else 'fusion'
        jobs=[0,60,60,0,0,0,0,0,0] if auto else [0,420,300,0,0,0,0,0,0]
        before=[0,420,300,0,0,0,0,0,0] if auto else [P['G2']['J'].get(j,0) for j in eco['roles']]
        diff=[x-y for x,y in zip(jobs,before)]
        req='钢 24、铜 18、发动机 20、计算设备 8、'+('算力 9、信息化服务 6、机器人 4、智能服务 4' if auto else '算力 5、信息化服务 4')
        writer.writerow(['发电厂',zh['pm_itf_'+code],zh['itf_app_'+code],req,'电力 960' if auto else '电力 720','',zh['pm_itf_fusion'] if auto else zh['pm_itf_g2'],sum(jobs),sum(diff),*jobs,*diff,'pmg_itf_automation_power_plant' if auto else 'pmg_base_building_power_plant','pm_itf_'+code,'FU2' if auto else 'FU1','系统责任 / 法人责任 / AI人格化' if auto else ''])
