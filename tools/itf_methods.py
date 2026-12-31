"""1.15 treats the technologies on a production method as alternatives.
Use one non-researchable qualification per distinct conjunction. The real
requirements remain in the recipe data and are displayed in localization.
"""
import re
from collections import defaultdict

def generate(emit,section,one,label,zh,en,loc,eras,methods,bridges,changes):
    groups={}
    dependencies=defaultdict(list)
    techs=''
    def replace(m):
        nonlocal techs
        pm=m['pm']
        keys=tuple(sorted(set(m['techs'].split())))
        assert keys and all(k in eras for k in keys),pm
        if len(keys)==1:return m[0]
        if keys not in groups:
            key=('itf_gate_supply_' if pm in changes else 'itf_gate_')+pm.removeprefix('pm_itf_')
            groups[keys]=key
            display=' + '.join(zh.get(t,loc.get(t,t)) for t in keys)
            english=' + '.join(en.get(t,t.replace('_',' ').title()) for t in keys)
            label(key,display,english)
            label(key+'_desc','本国全部完成这些研究后自动解锁，无需另行研究。','Requires all listed technologies in this country. Granted automatically.')
            art=max((k for k in keys if k.startswith('itf_')),key=eras.get)
            techs+=section(key,f'''era = era_{eras[art]}
category = production
texture = "gfx/itf/{art}.dds"
can_research = no
# requires: {' '.join(keys)}
ai_weight = {{ value = 0 }}''')
        for t in keys:
            dependencies[t].append(zh[pm])
        return m['prefix']+groups[keys]+' }'
    result=re.sub(r'^(?P<prefix>(?P<pm>pm_itf_\w+) = \{\n\s*texture = [^\n]+\n\s*unlocking_technologies = \{ )(?P<techs>[^}]+)\}',replace,methods,flags=re.M)
    for t,names in dependencies.items():
        if t.startswith('itf_'):
            zh[t+'_desc']+='\n参与解锁（还需配套科技）　'+'、'.join(dict.fromkeys(names))+'。'
    # The economic planning method is in the distribution module, not in the industrial recipe table.
    key='itf_gate_planning'
    keys=('itf_foundation_model','itf_machine_learning','itf_operations')
    groups[keys]=key
    label(key,'基础模型 + 机器学习 + 运筹学','Foundation models + machine learning + operations research')
    label(key+'_desc','三项均已研究后可用智能经济规划。','All three technologies are required for intelligent planning.')
    techs+=section(key,'''era = era_9
category = production
texture = "gfx/itf/itf_operations.dds"
can_research = no
# requires: itf_foundation_model itf_machine_learning itf_operations
ai_weight = { value = 0 }''')
    gates=bridges
    for keys,key in groups.items():
        cond='NOT = { has_technology_researched = '+key+' }\n'+'\n'.join('has_technology_researched = '+t for t in keys)
        gates+=section('if',section('limit',cond)+'add_technology_researched = '+key)
    # Acquiring an internal qualification may fire on_acquired_technology again.
    # Blocking recursion keeps one evaluation per research action.
    fx=section('itf_reconcile_methods','set_variable = itf_in_method_check\n'+gates+'remove_variable = itf_in_method_check\nset_variable = itf_methods_v140')
    emit('scripted_effects',fx,'zz_itf_methods')
    emit('technology/technologies',techs,'zz_itf_methods')
    emit('on_actions','''on_acquired_technology = { on_actions = { itf_grant_methods } }
itf_grant_methods = {
    trigger = { NOT = { has_variable = itf_in_method_check } }
    effect = { itf_reconcile_methods = yes }
}
on_game_started = { on_actions = { itf_initial_methods } }
itf_initial_methods = {
    effect = { every_country = { itf_reconcile_methods = yes } }
}
on_monthly_pulse_country = { on_actions = { itf_existing_methods } }
itf_existing_methods = {
    trigger = { NOT = { has_variable = itf_methods_v140 } }
    effect = { itf_reconcile_methods = yes }
}''','zz_itf_methods')
    assert len(groups)==len(set(groups.values()))
    assert all(len(t.split())==1 for t in re.findall(r'unlocking_technologies = \{([^}]+)\}',result))
    return result
