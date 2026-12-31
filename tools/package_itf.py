"""Package only runtime data. Optional --stage writes an unpacked upload folder."""
import argparse, json, re, zipfile, csv
from pathlib import Path
root = Path(__file__).resolve().parents[1]
meta = json.loads((root/'.metadata/metadata.json').read_text(encoding='utf-8-sig'))
version = meta['version']
assert re.fullmatch(r'\d+\.\d+\.\d+', version)
parser = argparse.ArgumentParser()
parser.add_argument('--stage', type=Path)
args = parser.parse_args()
files = [root/'.metadata/metadata.json']
for folder,match in [('common','zz_itf*.txt'),('events','itf_*.txt'),('localization','itf_l_*.yml')]:
    files += sorted((root/folder).rglob(match))
assert not (root/"common/buy_packages/00_buy_packages.txt").exists()
files.append(root/"gui/journal_entry_widgets/itf_distribution.gui")
files.append(root/"gui/journal_entry_widgets/itf_receipts.gui")
files.append(root/"gui/shared/character.gui")
files.append(root/"gui/character_panel.gui")
data = {p.relative_to(root).as_posix():p.read_bytes() for p in files}
for key,blob in data.items():
    s = blob.decode('utf-8-sig')
    assert not re.search(r'([a-zA-Z]:[\\/]|QA02_|debug_log|ITF_CHECK_)',s.replace('event:/SFX/', '')), key
    assert key.endswith('.json') or blob.startswith(b'\xef\xbb\xbf'),key
    assert s.count('{')==s.count('}'),key
pm = data['common/production_methods/zz_itf.txt'].decode('utf-8-sig')
rows=list(csv.reader((root/'docs/试玩版生产方式.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
fusion_rows=[r for r in rows if r[-2] in ('FU1','FU2')]
rows=[r for r in rows if r not in fusion_rows]
assert len(fusion_rows)==2
raw_pm_keys=set(re.findall(r'^(pm_itf_\w+) =',pm,re.M))
abatement_keys={k for k in raw_pm_keys if k.startswith('pm_itf_abatement_')}
pm_keys=raw_pm_keys-abatement_keys
gate_text=data['common/technology/technologies/zz_itf_methods.txt'].decode('utf-8-sig')
gate_fx=data['common/scripted_effects/zz_itf_methods.txt'].decode('utf-8-sig').replace('\r\n','\n')
gates={}
for name,body in re.findall(r'^(itf_gate_\w+) = \{(.*?)^\}',gate_text,re.M|re.S):
    assert 'can_research = no' in body
    gates[name]=set(re.search(r'# requires: (.+)',body)[1].split())
def required(block):
    keys=re.search(r'unlocking_technologies = \{([^}]+)\}',block)[1].split()
    assert len(keys)==1
    assert keys[0].startswith("itf_") and keys[0] not in gates
    return set(re.search(r'# prior: (.+)',block)[1].split())
requirements={k:required(pm.split(k+' = {',1)[1].split('\n}',1)[0]) for k in pm_keys}
assert requirements['pm_itf_p1']=={'baking_powder','itf_cold_chain'}
assert all(any(t.startswith('itf_') for t in req) for req in requirements.values())
assert sum(len(s)>1 for s in requirements.values())==155
assert len(gates)==len(set(map(frozenset,gates.values())))==118
assert 'itf_gate_' not in pm
assert all(req in gates.values() for req in requirements.values() if len(req)>1)
assert gates['itf_gate_planning']=={'itf_operations','itf_machine_learning','itf_foundation_model'}
abatement_groups_text=data['common/production_method_groups/zz_itf.txt'].decode('utf-8-sig').replace('\r\n','\n')
abatement_groups=set(re.findall(r'^(pmg_itf_abatement_\w+) =',abatement_groups_text,re.M))
assert len(abatement_keys)==len(abatement_groups)+1
assert 'pm_itf_abatement_none' in abatement_keys
for key in abatement_keys-{'pm_itf_abatement_none'}:
    block=pm.split(key+' = {',1)[1].split('\n}',1)[0]
    assert 'unlocking_technologies = { itf_ecology }' in block,key
    assert 'state_pollution_generation_add = -5' in block and 'goods_input_electricity_add = 2' in block,key
    assert 'required_input_goods = electricity' in block and 'disallowing_laws = { law_industry_banned }' in block,key
    assert re.search(r'unlocking_production_methods = \{ [^}]+ \}',block),key
for key,body in re.findall(r'^(pmg_itf_abatement_\w+) = \{(.*?)^\}',abatement_groups_text,re.M|re.S):
    pms=re.search(r'production_methods = \{([^}]*)\}',body)[1].split()
    assert pms[0]=='pm_itf_abatement_none' and len(pms)==2,key
bridges=data['common/technology/technologies/zz_itf_dependencies.txt'].decode('utf-8-sig')
bridge_ids=set(re.findall(r'^(itf_\w+) =',bridges,re.M))
assert len(bridge_ids)==bridges.count('can_research = no')>=35
assert gate_fx.count('add_technology_researched = ')==len(bridge_ids)
trees='\n'.join(data['common/technology/technologies/zz_itf_'+cat+'.txt'].decode('utf-8-sig') for cat in ('society','military','production'))
import graphlib,functools
catalog=json.loads((root/'docs/研究路线.json').read_text(encoding='utf8'))
graph={k:v['p'] for k,v in catalog.items()}
list(graphlib.TopologicalSorter(graph).static_order())
nodes=dict(re.findall(r'^(itf_\w+) = \{(.*?)^\}',trees,re.M|re.S))
assert set(nodes)=={k for k in graph if k.startswith('itf_')}
assert len(nodes)==106+sum(k.startswith('itf_app_') for k in nodes)
for tech,body in nodes.items():
    node=catalog[tech]
    assert 'era = era_'+str(node['era']) in body and 'category = '+node['cat'] in body
    links=[]
    for t in node['p']:
        assert catalog[t]['era']<=node['era']
        if catalog[t]['cat']==node['cat']:links.append(t)
        else:
            marker='itf_'+node['cat']+'_'+t.removeprefix('itf_')
            assert marker in bridge_ids and 'has_technology_researched = '+t+'\n' in gate_fx.split('add_technology_researched = '+marker+'\n')[0].rsplit('if = {',1)[1]
            links.append(marker)
    assert 'unlocking_technologies = { '+' '.join(links)+' }' in body,tech
@functools.lru_cache(None)
def closure(t):return {t}.union(*(closure(parent) for parent in graph[t]))
for k,needs in requirements.items():
    t=re.search(r'unlocking_technologies = \{ (\w+) \}',pm.split(k+' = {',1)[1].split('\n}',1)[0])[1]
    assert t in nodes and needs<=closure(t),k
assert 'itf_methods_v150' in gate_fx and 'itf_upgrade_routes' in gate_fx
for marker in bridge_ids:
    assert marker in trees
    assert gate_fx.count('add_technology_researched = '+marker+'\n')==1
for tech,parents in [('network_society','itf_mass_market itf_systems itf_society_internet'),
                     ('knowledge','itf_human_capital itf_systems itf_society_internet'),
                     ('digital_state','itf_systems identification_documents itf_society_internet'),
                     ('fintech','itf_securitization itf_systems itf_society_machine_learning itf_society_switching'),
                     ('ethics','itf_functionalism itf_society_expert_system'),
                     ('functionalism','analytical_philosophy behaviorism itf_society_computer')]:
    block=trees.split('itf_'+tech+' = {')[1].split('\n}')[0]
    assert 'unlocking_technologies = { '+parents+' }' in block,tech
for code,needs in [('a0','distributed_computing'),('n2','industrial_arm'),('ua2','microprocessor')]:
    assert 'itf_'+needs in requirements['pm_itf_'+code]
assert not re.search(r'\b(?:OR|NOR|NAND)\s*=',gate_fx)
hooks=data['common/on_actions/zz_itf_methods.txt'].decode('utf-8-sig')
for hook in ('on_acquired_technology','on_game_started','on_monthly_pulse_country'):
    assert hook+' = {' in hooks
units=data['common/combat_unit_types/zz_itf_cavalry.txt'].decode('utf-8-sig')
assert units.count('group = combat_unit_group_cavalry')==2
for slug,item,primary,secondary in [('uav','uav','drone','microprocessor'),('remote','robots','remote_armor','industrial_arm')]:
    body=units.split('combat_unit_type_itf_'+slug+' = {',1)[1].split('\n}',1)[0]
    assert 'goods_input_itf_'+item+'_add' in body and 'group = combat_unit_group_cavalry' in body
    assert 'unlocking_technologies = { itf_'+primary+' }' in body
    assert 'can_build = { has_technology_researched = itf_'+secondary+' }' in body
haul_keys={k for k in pm_keys if k.startswith('pm_itf_haul_')}
assert len(rows)==176 and {r[-3] for r in rows}==pm_keys-haul_keys and len(haul_keys)==5
for r in rows:
    assert int(r[7])==sum(map(int,r[9:18])) and int(r[8])==sum(map(int,r[18:27])),r
    block=pm.split(r[-3]+' = {')[1].split('\n}')[0]
    assert bool(r[-1])==('unlocking_laws =' in block)==('itf_liability' in requirements[r[-3]])
assert sum(bool(r[-1]) for r in rows)==58
recipes=json.loads((root/'docs/经济配方.json').read_text(encoding='utf-8'))['P']
assert len([a for a in recipes.values() if a['I'].get('信息化服务')])==92
for row in rows:
    recipe=recipes[row[-2]]
    block=pm.split(row[-3]+' = {')[1].split('\n}')[0]
    for script,side in [('input','I'),('output','O')]:
        values=re.findall(r'goods_'+script+r'_itf_software_add\s*=\s*([0-9.]+)',block)
        assert sum(map(float,values))==recipe[side].get('信息化服务',0),row[-2]
    if row[-2].startswith('SW'):
        for key,column in [('engineers',11),('clerks',12)]:
            assert int(re.search('building_employment_'+key+r'_add\s*=\s*(\d+)',block)[1])==int(row[column])
assert [recipes['SW'+str(j)]['J']['工程师'] for j in range(4,8)]==[400,180,80,35]
assert [recipes['SW'+str(j)]['J']['职员'] for j in range(4,8)]==[220,160,140,110]
assert [recipes['SW'+str(j)]['O']['信息化服务'] for j in range(1,8)]==[18,36,65,80,98,98,98]

automation={
 'PAP1':('pmg_automation_building_paper_mill','pm_bleached_paper','PAP0'),
 'PAP2':('pmg_automation_building_paper_mill','pm_bleached_paper','PAP0'),
 'PAP3':('pmg_automation_building_paper_mill','pm_bleached_paper','PAP0'),
 'FER1':('pmg_itf_automation_building_chemical_plant','pm_nitrogen_fixation','FER0'),
 'FER2':('pmg_itf_automation_building_chemical_plant','pm_nitrogen_fixation','FER0'),
 'FER3':('pmg_itf_automation_building_chemical_plant','pm_nitrogen_fixation','FER0'),
 'EXP1':('pmg_itf_automation_building_explosives_factory','pm_brine_electrolysis','EXP0'),
 'EXP2':('pmg_itf_automation_building_explosives_factory','pm_brine_electrolysis','EXP0'),
 'EXP3':('pmg_itf_automation_building_explosives_factory','pm_brine_electrolysis','EXP0'),
 'MOT1':('pmg_automation_building_motor_industry','pm_itf_d01','MOT0'),
 'MOT2':('pmg_automation_building_motor_industry','pm_itf_d01','MOT0'),
 'ARM1':('pmg_automation_building_arms_industry','pm_itf_a01','ARM0'),
 'ARM2':('pmg_automation_building_arms_industry','pm_itf_a01','ARM0'),
 'MUN1':('pmg_automation_building_munition_plant','pm_itf_a11','MUN0'),
 'MUN2':('pmg_automation_building_munition_plant','pm_itf_a11','MUN0'),
 'RUB1':('pmg_itf_automation_rubber','pm_itf_sr2','RUB0'),
 'RUB2':('pmg_itf_automation_rubber','pm_itf_sr2','RUB0'),
 'EL1':('pmg_itf_automation_electrics_industry','pm_itf_i3','I3'),
 'EL2':('pmg_itf_automation_electrics_industry','pm_itf_i3','I3'),
 'PG1':('pmg_itf_automation_power_plant','pm_itf_g1','G1'),
 'PG2':('pmg_itf_automation_power_plant','pm_itf_g1','G1'),
 'PN1':('pmg_itf_automation_power_plant','pm_itf_g2','G2'),
 'PN2':('pmg_itf_automation_power_plant','pm_itf_g2','G2'),
 'PS1':('pmg_itf_automation_power_plant','pm_itf_g3','G3'),
 'PS2':('pmg_itf_automation_power_plant','pm_itf_g3','G3'),
}
endgame={'PAP3','FER3','EXP3','MOT2','ARM2','MUN2','RUB2','EL2','PG2','PN2','PS2'}
refs={v[2] for v in automation.values()}
for ref in refs:
    assert (recipes[ref]['t']=='原版' or ref in {'I3','G1','G2','G3'}) and sum(recipes[ref]['J'].values())>0,ref
for code,(group,anchor,ref) in automation.items():
    r=recipes[code]; key='pm_itf_'+code.lower()
    assert r['g']==group and r['anchor']==anchor and r['pre'] in recipes,(code,r)
    anchors=r.get('anchors',[anchor])
    block=pm.split(key+' = {',1)[1].split('\n}',1)[0]
    assert f'unlocking_production_methods = {{ {" ".join(anchors)} }}' in block,code
    assert 'disallowing_laws = { law_industry_banned }' in block,code
    assert 'required_input_goods = electricity' in block,code
    if code in endgame:
        assert 'unlocking_laws = { law_itf_system law_itf_corporate law_itf_person }' in block,code
        assert 'itf_liability' in requirements[key] and r['J'].get('小业主',0)==0,code
        ratio=sum(r['J'].values())/sum(recipes[ref]['J'].values())
        assert 0.05<=ratio<=0.10,(code,ratio)
    else:
        assert 'unlocking_laws =' not in block,code
assert 'pm_itf_pap1' in pm and len(automation)==25
agri_endgame={'W3':'W0','GZ3':'GZ0','KY3':'KY0','IM3':'IM0','OR3':'OR0','LV2':'LV0','CF2':'CF0','CH2':'CH0','CT2':'CT0','DG2':'DG0','UB2':'UB0','UZ2':'UZ0','UO2':'UO0','DY2':'DY0','OP2':'OP0','ZR2':'ZR0','UY2':'UY0'}
agri_codes='W1 W2 W3 GZ1 GZ2 GZ3 KY1 KY2 KY3 IM1 IM2 IM3 OR1 OR2 OR3 LV1 LV2 CF1 CF2 CH1 CH2 CT1 CT2 DG1 DG2 UB1 UB2 UZ1 UZ2 UO1 UO2 DY1 DY2 OP1 OP2 ZR1 ZR2 UY1 UY2'.split()
for code,ref in agri_endgame.items():
    ratio=sum(recipes[code]['J'].values())/sum(recipes[ref]['J'].values())
    assert 0.05<=ratio<=0.10,(code,ratio)
for code in agri_codes:
    assert code in recipes,code
    block=pm.split('pm_itf_'+code.lower()+' = {',1)[1].split('\n}',1)[0]
    assert 'disallowing_laws = { law_industry_banned }' in block,code
    assert 'required_input_goods = electricity' in block,code
    assert recipes[code]['I'].get('信息化服务',0)>0,code
for code in ('UA1','UA2','UA3','UA4'):
    assert code in recipes,code
    assert recipes[code]['I'].get('信息化服务',0)>0,code
    assert '无人机' in recipes[code]['O'],code
assert 0.05<=sum(recipes['UA4']['J'].values())/sum(recipes['UA1']['J'].values())<=0.10
assert recipes['UA4']['J']['小业主']==0 if '小业主' in recipes['UA4']['J'] else True
for code in ('W2','GZ2','KY2','IM2','OR2','W3','GZ3','KY3','IM3','OR3','LV2','CF2','CH2','CT2','DG2','UB2','UZ2','UO2','DY2','OP2','ZR2','UY2','X3','X4'):
    assert recipes[code]['I'].get('无人机',0)>0,code
groups=data['common/production_method_groups/zz_itf.txt'].decode('utf-8-sig').replace('\r\n','\n')
# Only the dedicated factory supplies drones. Keep jets on the automotive line.
assert 'A32' not in recipes and not any(b'itf_a32' in blob or b'itf_gate_a32' in blob for blob in data.values())
factory_keys={'pm_itf_ua'+str(i) for i in range(1,5)}
factory_group=groups.split('pmg_itf_uav = {',1)[1].split('\n}',1)[0]
assert set(re.findall(r'\bpm_itf_\w+',factory_group))==factory_keys
assert {k for k in pm_keys if 'goods_output_itf_uav_add' in pm.split(k+' = {',1)[1].split('\n}',1)[0]}==factory_keys
assert {k for k,v in recipes.items() if v['O'].get('无人机')}=={'UA1','UA2','UA3','UA4'}
air_group=groups.split('INJECT:pmg_aeroplanes = {',1)[1].split('\n}',1)[0]
assert re.findall(r'\bpm_itf_\w+',air_group)==['pm_itf_a31']
assert 'goods_input_itf_uav_add = 4' in units
for code,(group,anchor,ref) in automation.items():
    key='pm_itf_'+code.lower()
    assert groups.count('\n\t\t'+key+'\n')==1,code
    if group.startswith('pmg_itf_automation_'):
        body=groups.split(group+' = {',1)[1].split('\n}',1)[0]
        pms=re.search(r'production_methods = \{([^}]*)\}',body)[1].split()
        assert pms[0]=='pm_automation_disabled' and key in pms,(group,pms)
    else:
        assert f'INJECT:{group} = {{' in groups,group
buildings=data['common/buildings/zz_itf.txt'].decode('utf-8-sig')
assert 'INJECT:building_chemical_plant = {' in buildings
assert 'INJECT:building_explosives_factory = {' in buildings
assert 'INJECT:building_electrics_industry = {' in buildings
assert 'INJECT:building_power_plant = {' in buildings
assert 'production_method_groups = { pmg_itf_rubber pmg_itf_automation_rubber pmg_itf_abatement_itf_rubber }' in buildings
zh_loc=data['localization/simp_chinese/itf_l_simp_chinese.yml'].decode('utf-8-sig')
en_loc=data['localization/english/itf_l_english.yml'].decode('utf-8-sig')
for code in automation:
    key='pm_itf_'+code.lower()
    assert f' {key}: ' in zh_loc and f' {key}: ' in en_loc,code
for group in ('pmg_itf_automation_building_chemical_plant','pmg_itf_automation_building_explosives_factory','pmg_itf_automation_rubber','pmg_itf_automation_electrics_industry','pmg_itf_automation_power_plant'):
    assert f' {group}: ' in zh_loc and f' {group}: ' in en_loc,group
textures = re.findall(r'"(gfx/itf/[a-z0-9_]+\.dds)"', b'\n'.join(data.values()).decode('utf-8'))
from itf_story import SCENES
from itf_distribution import GOODS
order_keys=list(GOODS)
board_pms=data['common/production_methods/zz_itf_board.txt'].decode('utf-8-sig')
assert 'building_modifiers' not in board_pms
def distribution(folder):
    return data[f'common/{folder}/zz_itf_distribution.txt'].decode('utf-8-sig')
dp=distribution('production_methods')
dg=distribution('production_method_groups')
df=distribution('scripted_effects')
dv=distribution('script_values')
distribution_keys=set(re.findall(r'^((?:pm|pmg)_itfd_\w+) =',dp+'\n'+dg,re.M))|{'building_itf_board_center'}
distribution_keys.remove('pm_itfd_recursive')
assert all('gfx/itf/'+key+'.dds' in textures for key in distribution_keys)
assert 'can_deactivate = yes' in distribution('journal_entries')
assert 'name = itfd_issue max =' not in df and 'var:itfd_issue > itfd_issuance_cap' in df
assert df.count('every_scope_pop')==1 and 'every_scope_building' not in df
assert 'itfd_census = {' in df and 'itfd_issue' in df and 'itfd_debit = {' in df
from itf_distribution import STAGES, MAINT
assert 'pm_itfd_recursive' not in dg+df
assert 'pm_itfd_sleep pm_itfd_desk pm_itfd_net pm_itfd_data pm_itfd_learn pm_itfd_agi' in dg
assert 'pmg_itfd_center pmg_itfd_maintenance' in distribution('buildings')
def payroll(block):
    return sum(map(int,re.findall(r'building_employment_\w+_add = (\d+)',block)))
assert [payroll(dp.split('pm_itfd_'+k[0]+' = {')[1].split('\n}')[0]) for k in STAGES]==[2200,1350,750,330,45]
assert [payroll(dp.split('pm_itfd_maint_'+k[0]+' = {')[1].split('\n}')[0]) for k in MAINT]==[1050,580,310,140,35]
from check_itf_board import main as check_board_selectors
check_board_selectors()
assert 'pmg_itfd_copper' in data['common/buildings/zz_itf.txt'].decode()
for key,n in [('pm_itf_cu1',550),('pm_itf_cu2',1010),('pm_itfd_ore_deep',1200),('pm_itfd_ore_complex',3500)]:
    assert 'goods_output_copper_add = '+str(n) in (pm+dp).split(key+' = {')[1].split('\n}')[0]
assert 'country_tax_income_add' not in dp and 'state_lower_strata_standard_of_living_add' not in board_pms
for key,num in SCENES.items():
    script=data['events/'+key.split('.')[0]+'.txt'].decode('utf-8-sig')
    scene=script.split(key+' = {',1)[1].split('\n}',1)[0]
    assert f'gfx/itf/story_{num}.dds' in scene,key
    assert scene.count('default_option = yes')==1,key
for key in factory_keys | {'itf_uav','building_itf_uav','pmg_itf_uav','itf_drone','combat_unit_type_itf_uav'}:
    assert f'gfx/itf/{key}.dds' in textures,key
assert 'events/itf_mandate.txt' in data
assert 'events/itf_ai_events.txt' in data
assert 'common/on_actions/zz_itf_ai_events.txt' in data
ai_events=data['events/itf_ai_events.txt'].decode('utf-8-sig')
for nid in range(1,9):
    for expected in (
        f'itf_ai_events.{nid} = {{',
        f'title = itf_ai_events.{nid}.t',
        f'desc = itf_ai_events.{nid}.d',
        f'name = itf_ai_events.{nid}.a',
    ):
        assert expected in ai_events,expected
for nid in (1,2,3,5,7,8):
    assert f'name = itf_ai_events.{nid}.b' in ai_events,nid
for expected in (
    'custom_tooltip = itf_ai_events.4.a_tt',
    'custom_tooltip = itf_ai_events.6.a_tt',
    'custom_tooltip = itf_ai_events.7.a_tt',
    'custom_tooltip = itf_ai_events.7.b_tt',
    'custom_tooltip = itf_ai_events.8.a_tt',
    'custom_tooltip = itf_ai_events.8.b_tt',
    'add_modifier = { name = itf_ai_unmanned_lab days = 1825 }',
    'add_modifier = { name = itf_ai_embodied_robot days = 1825 }',
    'add_modifier = { name = itf_ai_abundant_intelligence days = 1825 }',
    'add_modifier = { name = itf_ai_governance_ready days = 1825 }',
    'add_technology_progress = { progress = 5000 technology = itf_agi }',
    'add_technology_progress = { progress = 5000 technology = itf_ai_safety }',
    'has_technology_researched = itf_autonomous_science',
    'has_technology_researched = itf_general_robot',
    'has_technology_researched = itf_knowledge',
    'has_technology_researched = itf_foundation_model',
    'has_technology_researched = itf_cloud',
    'has_technology_researched = itf_autonomous_compute',
):
    assert expected in ai_events,expected
assert ai_events.count('add_modifier')==5
ai_actions=data['common/on_actions/zz_itf_ai_events.txt'].decode('utf-8-sig')
assert 'on_acquired_technology' in ai_actions
for tech in ('itf_foundation_model','itf_internet','itf_autonomous_science','itf_general_robot','itf_knowledge','itf_cloud','itf_autonomous_compute'):
    assert f'has_technology_researched = {tech}' in ai_actions,tech
for event_id,days in (('1',1),('2',1),('3',1),('4',14),('5',7),('6',1),('7',1),('8',1)):
    assert f'trigger_event = {{ id = itf_ai_events.{event_id} days = {days} }}' in ai_actions,event_id
for key in ('itf_ai_events_unmanned_lab_seen','itf_ai_events_library_seen','itf_ai_events_embodied_robot_seen','itf_ai_events_abundant_intelligence_seen','itf_ai_events_singularity_seen'):
    assert f'set_variable = {key}' in ai_actions,key
assert 'common/static_modifiers/zz_itf_ai_events.txt' in data
ai_modifiers=data['common/static_modifiers/zz_itf_ai_events.txt'].decode('utf-8-sig')
for key,effect in (
    ('itf_ai_unmanned_lab','country_tech_research_speed_mult = 0.05'),
    ('itf_ai_embodied_robot','building_throughput_add = 0.03'),
    ('itf_ai_abundant_intelligence','state_pop_qualifications_mult = 0.05'),
    ('itf_ai_governance_ready','country_bureaucracy_mult = 0.03'),
    ('itf_ai_governance_ready','country_legitimacy_base_add = 5'),
):
    block=ai_modifiers.split(key+' = {',1)[1].split('\n}',1)[0]
    assert effect in block,key
for nid in range(1,9):
    for suffix in ('t','d'):
        key=f'itf_ai_events.{nid}.{suffix}'
        assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
    for suffix in (('a',) if nid in (4,6) else ('a','b')):
        key=f'itf_ai_events.{nid}.{suffix}'
        assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
for key in ('itf_ai_events.4.a_tt','itf_ai_events.6.a_tt','itf_ai_events.7.a_tt','itf_ai_events.7.b_tt',
            'itf_ai_events.8.a_tt','itf_ai_events.8.b_tt',
            'itf_ai_unmanned_lab','itf_ai_unmanned_lab_desc','itf_ai_embodied_robot','itf_ai_embodied_robot_desc',
            'itf_ai_abundant_intelligence','itf_ai_abundant_intelligence_desc',
            'itf_ai_governance_ready','itf_ai_governance_ready_desc'):
    assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
assert 'events/itf_abundant_depression.txt' in data
assert 'common/on_actions/zz_itf_abundant_depression.txt' in data
assert 'common/scripted_effects/zz_itf_abundant_depression.txt' in data
assert 'common/scripted_triggers/zz_itf_abundant_depression.txt' in data
assert 'common/script_values/zz_itf_abundant_depression.txt' in data
assert 'common/ideologies/zz_itf_abundant_depression.txt' in data
assert 'common/political_movements/zz_itf_abundant_depression.txt' in data
abundance_event=data['events/itf_abundant_depression.txt'].decode('utf-8-sig')
for expected in (
    'itf_abundant_depression.1 = {',
    'title = itf_abundant_depression.1.t',
    'desc = itf_abundant_depression.1.d',
    'name = itf_abundant_depression.1.a',
    'name = itf_abundant_depression.1.b',
    'name = itf_abundant_depression.1.c',
    'has_technology_researched = itf_post_work',
    'has_technology_researched = itf_social_dividend',
    'has_technology_researched = itf_welfare_state',
    'has_technology_researched = itf_rights',
    'create_political_movement = { type = movement_itf_basic_income }',
    'create_political_movement = { type = movement_itf_basic_services }',
):
    assert expected in abundance_event,expected
abundance_actions=data['common/on_actions/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
for expected in (
    'on_monthly_pulse_country',
    'itfp_month add = 1', 'itfp_quarter = yes',
    'itf_abundant_depression_onset_check = yes','itf_abundant_depression_recovery_check = yes',
    'has_technology_researched = itf_agi',
    'has_variable = itf_abundant_depression_active',
):
    assert expected in abundance_actions,expected
abundance_effects=data['common/scripted_effects/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
for expected in (
    'itf_abundant_depression_onset_check = {',
    'itf_abundant_depression_recovery_check = {',
    'itf_abundant_depression_end = {',
    'var:itf_abundant_depression_count >= 6',
    'set_variable = itf_abundant_depression_seen',
    'set_variable = itf_abundant_depression_active',
    'trigger_event = { id = itf_abundant_depression.1 days = 1 }',
    'itf_abundant_depression_unemployment_rate < 0.15',
    'itf_abundant_depression_lower_strata_sol > 20',
    'itf_abundant_depression_construction_per_million < 30',
    '>= 12',
):
    assert expected in abundance_effects,expected
abundance_values=data['common/script_values/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
assert 'every_scope_pop = { add = workforce }' in abundance_values
assert 'divide = itf_abundant_depression_workforce' in abundance_values
for expected in (
    'itf_abundant_depression_unemployment_rate = {',
    'itf_abundant_depression_construction_per_million = {',
    'modifier:country_construction_add',
    'itf_abundant_depression_lower_strata_sol = {',
    'standard_of_living',
    'itf_abundant_depression_lower_sol_drop_floor = {',
    'multiply = 0.85',
):
    assert expected in abundance_values,expected
abundance_triggers=data['common/scripted_triggers/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
for expected in (
    'itf_abundant_depression_initial_conditions = {',
    'has_technology_researched = itf_agi',
    'itf_abundant_depression_unemployment_rate > 0.30',
    'itf_abundant_depression_construction_per_million > 30',
    'itf_abundant_depression_lower_strata_sol < 15',
):
    assert expected in abundance_triggers,expected
abundance_movements=data['common/political_movements/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
from itf_story import verify_triggers
verify_triggers(ai_events,ai_actions,abundance_movements,data)
for expected in (
    'movement_itf_basic_income = {',
    'movement_itf_basic_services = {',
    'ideology = ideology_itf_basic_income_movement',
    'ideology = ideology_itf_basic_services_movement',
    'creation_trigger = {',
    'disband_trigger = {',
    'pop_support_weight = {',
):
    assert expected in abundance_movements,expected
abundance_ideologies=data['common/ideologies/zz_itf_abundant_depression.txt'].decode('utf-8-sig')
for expected in (
    'ideology_itf_basic_income_movement = {',
    'ideology_itf_basic_services_movement = {',
    'law_itf_income_support = strongly_approve',
    'law_itf_services = strongly_approve',
    'law_cooperative_ownership = strongly_approve',
):
    assert expected in abundance_ideologies,expected
for key in (
    'itf_abundant_depression.1.t','itf_abundant_depression.1.d',
    'itf_abundant_depression.1.a','itf_abundant_depression.1.b','itf_abundant_depression.1.c',
    'itf_abundant_depression.1.a_tt','itf_abundant_depression.1.b_tt','itf_abundant_depression.1.c_tt',
    'movement_itf_basic_income','movement_itf_basic_income_desc',
    'movement_itf_basic_services','movement_itf_basic_services_desc',
    'ideology_itf_basic_income_movement','ideology_itf_basic_income_movement_desc',
    'ideology_itf_basic_services_movement','ideology_itf_basic_services_movement_desc',
):
    assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
assert 'events/itf_liability_events.txt' in data
assert 'common/on_actions/zz_itf_liability_events.txt' in data
assert 'common/static_modifiers/zz_itf_liability_events.txt' in data
liability_events=data['events/itf_liability_events.txt'].decode('utf-8-sig')
for nid in range(3,13):
    for expected in (
        f'itf_liability_events.{nid} = {{',
        f'title = itf_liability_events.{nid}.t',
        f'desc = itf_liability_events.{nid}.d',
    ):
        assert expected in liability_events,expected
for expected in (
    'custom_tooltip = itf_liability_events.3.a_tt',
    'custom_tooltip = itf_liability_events.4.a_tt',
    'custom_tooltip = itf_liability_events.4.b_tt',
    'name = itf_liability_de_resp_justification days = 180',
    'name = itf_liability_penalize_button days = 180',
    'name = itf_liability_system_critique days = 180',
    'name = itf_liability_debate_boost days = 180',
    'name = itf_liability_debate_slow days = 180',
):
    assert expected in liability_events,expected
assert 'trigger_event = { id = itf_liability_events.4 days = 14 }' not in liability_events
liability_actions=data['common/on_actions/zz_itf_liability_events.txt'].decode('utf-8-sig')
assert 'on_law_enactment_started' in liability_actions
assert 'itf_liability_events_enact' in liability_actions
for target in ('law_itf_review','law_itf_system','law_itf_corporate','law_itf_person'):
    assert 'is_enacting_law = law_type:'+target in liability_actions,target
assert 'trigger_event = { id = itf_liability_events.5 days = 1 }' in liability_actions
assert 'itf_liability_events_pick = yes' in liability_actions
assert 'law_itf_manual' not in liability_actions
assert 'common/scripted_effects/zz_itf_liability_events.txt' in data
liability_effects=data['common/scripted_effects/zz_itf_liability_events.txt'].decode('utf-8-sig')
assert 'itf_liability_events_pick = {' in liability_effects
assert liability_effects.count('random_list = {') >= 6
for nid in (3,4,6,7,8,9,10,11,12):
    assert f'itf_liability_events_try_{nid} = {{' in liability_effects,nid
    assert f'trigger_event = {{ id = itf_liability_events.{nid} days = ' in liability_effects,nid
assert 'itf_liability_events_try_5' not in liability_effects
assert 'set_variable = { name = itf_liability_5_seen days = 1825 }' in liability_actions
assert 'has_law = law_type:law_itf_review' in liability_effects
assert 'has_law = law_type:law_itf_system' in liability_effects
assert 'has_law = law_type:law_itf_corporate' in liability_effects
liability_modifiers=data['common/static_modifiers/zz_itf_liability_events.txt'].decode('utf-8-sig')
for key,sign in (
    ('itf_liability_de_resp_justification','0.05'),
    ('itf_liability_penalize_button','-0.05'),
    ('itf_liability_system_critique','0.05'),
    ('itf_liability_debate_boost','0.05'),
    ('itf_liability_debate_slow','-0.05'),
):
    block=liability_modifiers.split(key+' = {',1)[1].split('\n}',1)[0]
    assert 'country_law_enactment_success_add = '+sign in block,key
assert '0.10' not in liability_modifiers and '-0.10' not in liability_modifiers
for nid in range(3,13):
    for suffix in ('t','d'):
        key=f'itf_liability_events.{nid}.{suffix}'
        assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
for key in ('itf_liability_events.3.a_tt','itf_liability_events.4.a_tt','itf_liability_events.4.b_tt'):
    assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
for nid in range(5,13):
    for suffix in ('a','b','a_tt','b_tt'):
        key=f'itf_liability_events.{nid}.{suffix}'
        assert ' '+key+': ' in zh_loc and ' '+key+': ' in en_loc,key
from itf_currency import LAW
axis=data['common/laws/zz_itf_axes.txt'].decode('utf-8-sig')
backing=data['common/static_modifiers/zz_itf_currency.txt'].decode('utf-8-sig')
assert axis.count('group = lawgroup_itf_currency')==5
assert axis.count('group = lawgroup_governance_principles')==1 and 'lawgroup_itf_head' not in axis
assert 'can_enact = { has_law = law_type:law_itf_person }' in axis
gov=data['common/government_types/zz_itf_axes.txt'].decode('utf-8-sig')
assert 'gov_itf_synthetic = {' in gov and 'has_law_or_variant = law_type:law_itf_synthetic' in gov
aide=data['common/ideologies/zz_itf_accelerationism.txt'].decode('utf-8-sig')
assert 'ideology_accelerationist = {' in aide and 'character_ideology = yes' in aide
for law in ('law_itf_synthetic','law_technocracy','law_itf_manual','law_itf_review','law_itf_system','law_itf_corporate','law_itf_person'):
    assert law in aide, law
assert 'law_slavery_banned' not in aide and 'law_protected_speech' not in aide
assert 'common/character_traits/zz_itf_accelerationism.txt' not in data
assert 'common/static_modifiers/zz_itf_accelerationism.txt' not in data
aeff=data['common/scripted_effects/zz_itf_accelerationism.txt'].decode('utf-8-sig')
assert aeff.count('set_ideology = ideology:ideology_accelerationist')==8
assert aeff.count('is_interest_group_type =')==8
aact=data['common/on_actions/zz_itf_accelerationism.txt'].decode('utf-8-sig')
assert 'on_acquired_technology' in aact and 'on_new_interest_group_leader' in aact and 'on_monthly_pulse_country' in aact
assert data['events/itf_mandate.txt'].count(b'has_law = law_type:law_itf_synthetic')==4
laws_all=data['common/laws/zz_itf.txt'].decode('utf-8-sig').replace('\r\n','\n')
ds_law=laws_all.split('law_itf_digital_surveillance = {',1)[1].split('\n}',1)[0]
assert 'group = lawgroup_internal_security' in ds_law and 'parent = law_secret_police' not in ds_law
assert 'unlocking_technologies = { itf_internet }' in ds_law and 'institution = institution_home_affairs' in ds_law
assert 'country_institution_home_affairs_max_investment_add = -5' in ds_law
assert 'radicals_from' not in ds_law
pressure=data['common/scripted_effects/zz_itf_pressure.txt'].decode('utf-8-sig')
bonus=data['common/static_modifiers/zz_itf_pressure.txt'].decode('utf-8-sig')
assert pressure.count('every_scope_state')==1 and 'every_scope_pop' not in pressure
assert 'add_radicals' not in pressure and 'radicals_from' not in bonus
for key,base,net in [('political_movement_radicalism_add','-0.06','-0.04'),('political_movement_activism_growth_mult','-0.09','-0.06'),('country_revolution_progress_mult','-0.04','-0.04')]:
    assert key+' = '+base in ds_law and key+' = '+net in bonus
assert 'common/institutions/zz_itf.txt' not in data
assert 'INJECT:law_old_age_pension = {' in laws_all
pension_inject=laws_all.split('INJECT:law_old_age_pension = {',1)[1].split('\n}',1)[0]
assert 'state_welfare_payments_add = -0.3' in pension_inject
inc=laws_all.split('law_itf_income_support = {',1)[1].split('\n}',1)[0]
assert 'state_welfare_payments_add = 0.1' in inc and 'state_dependent_wage_mult = 0.1' in inc
srv=laws_all.split('law_itf_services = {',1)[1].split('\n}',1)[0]
for line in ('state_education_access_add = 0.02','state_mortality_mult = -0.02','state_food_security_add = 0.02','state_pop_qualifications_mult = 0.02','state_pollution_generation_add = -1','country_bureaucracy_mult = -0.03'):
    assert line in srv,line
tech_text='\n'.join(data[k].decode('utf-8-sig').replace('\r\n','\n') for k in ('common/technology/technologies/zz_itf_production.txt','common/technology/technologies/zz_itf_society.txt'))
assert tech_text.count('country_institution_home_affairs_max_investment_add = 1')==5
for key in ('itf_internet','itf_machine_learning','itf_digital_state','itf_compute_cluster','itf_agi'):
    body=tech_text.split(key+' = {',1)[1].split('\n}',1)[0]
    assert 'country_institution_home_affairs_max_investment_add = 1' in body,key
assert 'country_institution_home_affairs_max_investment_add = 1' not in tech_text.split('itf_computer = {',1)[1].split('\n}',1)[0]
assert 'itfp_connected' in data['common/script_values/zz_itf_distribution.txt'].decode('utf8')
sec_ide=data['common/ideologies/zz_itf_security.txt'].decode('utf-8-sig').replace('\r\n','\n')
for key,stance in (('authoritarian','strongly_approve'),('fascist','strongly_approve'),('technocratic','strongly_approve'),('militarist','approve'),('militant','approve'),('patriotic','disapprove'),('communist','disapprove'),('liberal_movement','strongly_disapprove'),('humanitarian','strongly_disapprove')):
    block=sec_ide.split('INJECT:ideology_'+key+' = {',1)[1].split('\n}',1)[0]
    assert f'law_itf_digital_surveillance = {stance}' in block,key
ide_all=data['common/ideologies/zz_itf.txt'].decode('utf-8-sig').replace('\r\n','\n')
for key,stance in (('liberal','strongly_disapprove'),('proletarian','disapprove'),('laissez_faire','strongly_disapprove'),('paternalistic','approve'),('materialist','approve'),('interventionist','approve')):
    block=ide_all.split('INJECT:ideology_'+key+' = {',1)[1].split('\n}\n',1)[0]
    assert f'law_itf_digital_surveillance = {stance}' in block,key
loczh=data['localization/simp_chinese/itf_l_simp_chinese.yml'].decode('utf-8-sig')
titles=dict(re.findall(r'^ (\w+): "([^"\n]+)"',loczh,re.M))
for row in rows:
    block=pm.split(row[-3]+' = {',1)[1].split('\n}',1)[0]
    tech=re.search(r'unlocking_technologies = \{ (\w+) \}',block)[1]
    assert set(row[2].split(' + '))==set(titles[tech].split(' + ')),row[-3]
locen=data['localization/english/itf_l_english.yml'].decode('utf-8-sig')
for k in ('law_itf_digital_surveillance',):
    assert f' {k}: ' in loczh and f' {k}: ' in locen,k
for key,(_,_,tech,_,bands) in LAW.items():
    law=axis.split('law_itf_anchor_'+key+' = {',1)[1].split('\n}')[0]
    if tech:assert 'unlocking_technologies = { '+tech+' }' in law
    for idx,(mint,interest) in enumerate(bands):
        block=backing.split(f'itf_cover_{key}_{idx} = {{',1)[1].split('\n}')[0]
        assert f'country_minting_mult = {mint/100:g}' in block
        assert f'country_loan_interest_rate_mult = {interest/100:g}' in block
traits=data['common/character_traits/zz_itf_mandate.txt'].decode('utf-8-sig')
effects=data['common/scripted_effects/zz_itf_mandate.txt'].decode('utf-8-sig')
expected={f'itf_mandate_{rank}_{key}' for rank in range(1,4) for key in range(1,25)}
assert set(re.findall(r'^(itf_mandate_\d+_\d+) =',traits,re.M))==expected
for choice in range(1,4):
    effect=effects.split(f'itf_install_machine_{choice} = {{')[1].split('\n}')[0]
    assert set(re.findall(r'add_trait = (itf_mandate_\d+_\d+)',effect))==expected
    assert 'set_character_as_ruler = yes' in effect and 'itf_clear_mandates = yes' in effect
for texture in sorted(set(textures)):
    image=(root/texture).read_bytes()
    assert image[:4]==b'DDS ' and len(image)>128
    data[texture]=image
for k in range(1,4):
    assert f"gfx/itf/portrait_{k}.dds" in data
    assert f"set_variable = itf_portrait_{k}" in effects
panel=data['gui/character_panel.gui'].decode('utf-8-sig')
assert panel.count("Not(GetScriptedGui('itf_portrait_machine')")==8
assert panel.count('blockoverride "itf_actor_frame"')==1
ruler_button=panel.split('name = "itf_open_ruler"',1)[1].split('onclick = ',1)
assert 'input_action' not in ruler_button[0]
assert ruler_button[1].startswith('"[InformationPanelBar.OpenCharacterPanel(Character.AccessSelf)]"')
assert 'gui/politics_panel_overview.gui' not in data
checks=data['common/scripted_guis/zz_itf_future.txt'].decode('utf-8-sig')
for law in ('law_itf_synthetic','law_itf_person'):
    assert checks.count('has_law = law_type:'+law)==4
assert checks.count('is_ruler_of_own_country = yes')==4
for j in (1,2,3):
    assert panel.count(f'gfx/itf/portrait_{j}.dds')==1
assert b"itf_computer" in data['common/interest_groups/zz_itf_future.txt']
assert b"is_employed = no" in data['common/interest_groups/zz_itf_future.txt']
names=data['common/dynamic_country_names/zz_itf_future.txt'].decode('utf-8-sig')
assert names.count("dynamic_country_name = {")==10*len(re.findall(r'^(?:INJECT:)?[A-Z0-9_]+ = ',names,re.M))>1000
assert 'dyn_c_itf_common_CHI' in names and 'dyn_c_itf_dark_GBR' in names
assert 'country_legitimacy_headofstate_add = 20' in axis
assert 'itf_gate_' not in dp+df
fusion=data['common/production_methods/zz_itf_fusion.txt'].decode('utf-8-sig')
assert set(graph['itf_app_fusion'])=={'itf_smart_grid','itf_agi'}
assert set(graph['itf_app_fusion_auto'])=={'itf_app_factory','itf_app_fusion'}
assert b'itf_app_fusion' not in data['common/scripted_effects/zz_itf_upgrade.txt']
assert 'unlocking_production_methods = { pm_itf_fusion }' in fusion
for idx,row in enumerate(fusion_rows):
    key=row[-3]
    assert 'unlocking_technologies = { itf_app_'+key[7:]+' }' in fusion.split(key+' = {',1)[1].split('\n}',1)[0]
    assert row[4]=='电力 '+str(sum(map(int,re.findall('goods_output_electricity_add = ([0-9]+)',fusion)[:idx+1])))
    for i,role in enumerate(('machinists','engineers')):
        assert int(row[10+i])==sum(map(int,re.findall('building_employment_'+role+'_add = (-?[0-9]+)',fusion)[:idx+1]))
    assert row[-3] in abatement_groups_text.split(row[-4]+' = {',1)[1].split('\n}',1)[0]

routes={job[3]:t for t,node in catalog.items() for job in node['jobs']}
for code,t in routes.items():
    assert t in nodes and not t.startswith('itf_gate_'),code
for code,prior in [('pm_itfd_ore_deep','pm_itf_cu1'),('pm_itfd_ore_complex','pm_itfd_ore_deep'),('pm_itf_l2','pm_itf_l1'),('pm_itf_sw6','pm_itf_sw5'),('pm_itf_sw7','pm_itf_sw6'),('pm_itfd_agi','pm_itfd_learn')]:
    assert routes[prior] in closure(routes[code]),code
steps=['pm_itfd_'+v for v in ('desk','net','data','learn','agi')]
assert all(routes[before] in closure(routes[after]) for before,after in zip(steps,steps[1:]))
for fuel in 'gns':
    path=[routes['pm_itf_g'+str('gns'.index(fuel)+1)],routes['pm_itf_p'+fuel+'1'],routes['pm_itf_p'+fuel+'2']]
    assert all(a in closure(b) for a,b in zip(path,path[1:]))
    for other,tech in zip('gns',('itf_gas_turbine','itf_fission','itf_solar')):
        assert (tech in closure(path[-1]))==(other==fuel),path
assert 'name = dyn_c_itf_civic_GAR\n' not in names

# The portable mod contains a disabled interface. Only the local launcher
# loads the single-player bridge and its optional runtime.
assert not any(k.startswith('tools/') or '/receipt/link/' in k for k in data)
assert b'always = no' in data['common/scripted_triggers/zz_itf_receipt_link.txt']
assert b'itfr_disable = yes' in data['common/scripted_effects/zz_itf_distribution.txt']
assert b'itfr_active' in data['common/scripted_guis/zz_itf_distribution.txt']
assert b'itfr_scheduled' in data['events/itf_receipts.txt']
assert b'itfr_start' in data['gui/journal_entry_widgets/itf_receipts.gui']
data['README.md']=(root/'README.md').read_bytes()
for doc in ('刚需消费抵扣.md','居民消费补贴.md','消费补贴商品表.csv','货币锚定制度试算.html','自动化分配推演.html','创意工坊介绍.md','创意工坊介绍-BBCode.txt','机制与设计.html','未来科技树.html','原版式科技树与福利试算.html','工艺研究路线.csv','试玩版生产方式.csv'):
    data['docs/'+doc]=(root/'docs'/doc).read_bytes()
assert (root/'docs/研究路线.json').read_bytes() in data['docs/未来科技树.html']
assert 'law_old_age_pension = neutral' in data['common/ideologies/zz_itf_future.txt'].decode('utf8')
for t in ('law_itf_income_support','law_itf_services','law_cooperative_ownership'):
    assert t+' = strongly_approve' in data['common/ideologies/zz_itf_future.txt'].decode('utf8')
allcosts=list(map(int,re.findall('technology_cost = (\\d+)',data['common/technology/eras/zz_itf.txt'].decode('utf8'))))
assert len(allcosts)==5 and allcosts==sorted(set(allcosts)) and min(allcosts)>17500

assert all(k in data['README.md'].decode("utf8") for k in ("bruce5800","登登"))
# Stage the same allowlist for Workshop and local runtime installs. Keep
# source, companion executable, machine-specific docs and test data outside.
runtime_dirs={'.metadata','common','events','gfx','gui','localization'}
data={k:v for k,v in data.items() if k.split('/')[0] in runtime_dirs}
assert all(Path(k).suffix in ('.txt','.gui','.dds','.yml','.json') for k in data)
assert not any(k.startswith(('tools/','outputs/','docs/')) for k in data)
from check_rations import check
check(root)
output=root/'outputs' /('Into-The-Future-'+version+'.zip')
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name,blob in data.items():z.writestr('Into The Future/'+name,blob)
with zipfile.ZipFile(output) as z:
    assert z.testzip() is None
    for name,blob in data.items():assert z.read('Into The Future/'+name)==blob
if args.stage:
    target=args.stage.resolve()/version/'Into The Future'
    if target.exists() and any(x.is_file() and (x.relative_to(target).as_posix() not in data or x.read_bytes()!=data[x.relative_to(target).as_posix()]) for x in target.rglob('*')):
        raise FileExistsError('Existing staging folder differs. Pick a new --stage path.')
    for name,blob in data.items():
        p=target/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(blob)
    print(target)
print(output,len(data),'files,',len(rows)+len(fusion_rows),'verified recipes,',len(order_keys),'household goods')
