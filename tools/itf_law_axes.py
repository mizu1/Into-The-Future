"""Synthetic governance law and the currency group. Source for currency thresholds is itf_currency."""
from itf_currency import LAW, K, THRESHOLDS, BANDS
import re

def generate(emit,section,one,label,out,zh,opinions,game_common=None):
    gov='lawgroup_governance_principles'
    currency='lawgroup_itf_currency'
    law=lambda k:'law_itf_'+k
    has=lambda k:'has_law = law_type:'+law(k)
    anchors=['anchor_'+k for k in LAW]
    label(currency,'货币锚定制度','Currency backing')
    emit('law_groups',section(currency,'law_group_category = economy\nbase_enactment_days = 120\nideological_opinion_impact = 0.5'),'zz_itf_axes')
    govtext=section('gov_itf_synthetic','\n'.join([
        'transfer_of_power = dictatorial',
        'new_leader_on_reform_government = no',
        'male_ruler = "RULER_TITLE_ITF_SYNTHETIC"',
        'female_ruler = "RULER_TITLE_ITF_SYNTHETIC"',
        section('possible','has_law_or_variant = law_type:law_itf_synthetic'),
        section('on_government_type_change','change_to_dictatorial = yes'),
        section('on_post_government_type_change','post_change_to_dictatorial = yes'),
    ]))
    emit('government_types',govtext,'zz_itf_axes')
    label('gov_itf_synthetic','合成专家制度','Synthetic expert system')
    label('gov_itf_synthetic_desc','以合成智能为国家元首，按提名时选定的执政方案治理。\n\n$TRANSFER_OF_POWER_NAME_DESC$','Ruled by a synthetic head of state under the mandate chosen at nomination.\n\n$TRANSFER_OF_POWER_NAME_DESC$')
    label('RULER_TITLE_ITF_SYNTHETIC','执政智能','Executive AI')
    zh['law_itf_person_desc']+=' 可在治理原则中改用合成专家制度。废除此法会取消合成专家资格，在任执政智能将退任。'
    def entry(key,group,name,en,desc,edesc,tech='',extra='',level=0):
        key=law(key)
        label(key,name,en)
        label(key+'_desc',desc,edesc)
        fields=[f'group = {group}', 'icon = "gfx/interface/icons/law_icons/technocracy.dds"', f'progressiveness = {level}']
        if tech:fields.append(one('unlocking_technologies',tech))
        fields.extend([extra,'ai_enact_weight_modifier = { value = 0 }'])
        return section(key,'\n'.join(fields))
    laws=entry('synthetic',gov,'合成专家制度','Synthetic expert system',
        '把治理原则改为合成专家制度：承认人工智能的元首任职资格。通过后从政治势力前三名的主张中抽取三套方案。可以保留现任，一年后重新提名。',
        'AI governance as the principle of government. With electronic personhood, choose one of three platforms from the strongest interest groups or retain the incumbent.',
        'itf_liability itf_ai_safety itf_agi','can_enact = { has_law = law_type:law_itf_person }',70)
    desc=[
      ('储备与本国金产量支撑发行，举债削弱担保。无债、无金时维持基础收入。','Reserves and domestic gold production back the currency. Debt weakens cover.'),
      ('以本国 GDP、固定收支和债务负担计量国家信用。持续赤字和高债务会抬高借贷成本。','Fiscal balance relative to GDP and debt headroom determine credit.'),
      ('按各州实际供电计量。缺电和闲置电力折价，单纯扩建空厂不会增加担保。','Local power delivered backs issuance. Shortfalls and idle capacity reduce cover.'),
      ('逐州取算力产出、实际需求加备用额度、扣除其他用电后可供机房的算力三者最低值。跨州电力不能抵补。','Compute is limited by local demand plus reserves and power remaining after other uses.'),
      ('按人口折算国内可用算力、机器人工业、供电和物流。只对新增且可交付的国内消费品提供附加发行。','Capacity follows domestic automation, local power and logistics per person. Fresh deliveries can support limited issuance.')]
    mods=''
    names=['Unbacked','Tight','Stable','Ample']
    def mk(k,b):return f'itf_cover_{k}_{b}'
    def pct(z):return f'{z:+d}%' if z else '0%'
    for j,(k,(cn,en,tech,era,bands)) in enumerate(LAW.items()):
        nums=' ｜ '.join(f'{BANDS[b]} {pct(m)}/{pct(i)}' for b,(m,i) in enumerate(bands))
        laws+=entry('anchor_'+k,currency,cn,en,desc[j][0]+' 每月按覆盖率调整铸币收入和国债利率。\n'+nums,desc[j][1]+' Updated monthly.',tech,level=15*j)
        for b,(m,i) in enumerate(bands):
            key=mk(k,b)
            label(key,cn+' · '+BANDS[b],en+' · '+names[b])
            label(key+'_desc','按上次货币核算结果生效。','Last currency assessment.')
            mods+=section(key,f'icon = "gfx/itf/law_itf_anchor_{k}.dds"\ncountry_minting_mult = {m/100:g}\ncountry_loan_interest_rate_mult = {i/100:g}')
    emit('laws',laws,'zz_itf_axes')
    emit('static_modifiers',mods,'zz_itf_currency')
    # Add preferences to the existing INJECT blocks. An ideology that already
    # has governance_principles cannot receive a second block (INJECT does not
    # merge), so it keeps the default neutral stance on the synthetic law.
    votes={'liberal':(-1,[0,2,1,0,0]),'proletarian':(-1,[-1,1,2,0,1]),
      'laissez_faire':(1,[1,2,0,1,-1]),'paternalistic':(-2,[2,-1,-1,-2,-2]),
      'materialist':(2,[-1,0,1,2,2]),'interventionist':(1,[-1,2,1,0,2])}
    existing=set()
    if game_common is not None:
        vanilla='\n'.join(p.read_text(encoding='utf-8-sig') for p in (game_common/'ideologies').glob('*.txt'))
        for ig in votes:
            m=re.search(r'^ideology_'+ig+r'\s*=\s*\{(.*?)^\}',vanilla,re.S|re.M)
            if m and 'lawgroup_governance_principles' in m.group(1):existing.add(ig)
    f='common/ideologies/zz_itf.txt'
    for ig,(syn_vote,cur_vals) in votes.items():
        part=section(currency,'\n'.join(law(k)+' = '+opinions[n+2] for k,n in zip(anchors,cur_vals,strict=True)))
        if ig not in existing:
            part=section(gov,law('synthetic')+' = '+opinions[syn_vote+2])+part
        start='INJECT:ideology_'+ig+' = {\n'
        assert start in out[f]
        out[f]=out[f].replace(start,start+'\n'.join('\t'+l for l in part.splitlines())+'\n')
    sv=''
    def value(key,body):
        nonlocal sv
        sv+=section('itf_'+key,body)
    value('size','value = gdp\ndivide = 1000000\nmin = 0.25')
    for key,good,what in [('power_supply','electricity','production'),('power_use','electricity','consumption'),
                           ('peak','itf_compute','production'),('load','itf_compute','consumption'),
                           ('robot_use','itf_robots','consumption'),('gold_flow','gold','production')]:
        value(key,'value = 0\nif = { limit = { exists = sg:'+good+' } add = sg:'+good+'.state_goods_'+what+' }')
    # Numerator and denominator remain integers to avoid fixed-point rounding
    # mismatches between input power and credited capacity.
    for n,idx in [('cluster_capacity',0),('cluster_power',1)]:
        r='value = '+str(K['K1'][idx])
        for i in range(2,6):
            r+='\n'+section('if' if i==2 else 'else_if',one('limit',one('is_production_method_active',f'building_type = building_itf_datacenter production_method = pm_itf_k{i}'))+'\nadd = '+str(K['K'+str(i)][idx]-K['K1'][idx]))
        value(n,r)
    value('other_power','''value = itf_power_use
subtract = { value = itf_peak multiply = itf_cluster_power divide = itf_cluster_capacity }
min = 0''')
    value('deliverable','''value = itf_power_supply
subtract = itf_other_power
min = 0
multiply = itf_cluster_capacity
divide = itf_cluster_power
max = itf_peak
max = { value = itf_peak multiply = 0.2 add = itf_load }''')
    value('firm_power','''value = itf_power_supply
multiply = { value = itf_power_supply divide = { value = itf_power_use min = 1 } max = 1 }
max = { value = itf_power_supply multiply = 0.2 add = itf_power_use }''')
    for key,source,div,good in [('gold','gold_flow',5,'gold'),('grid','firm_power',100,'electricity'),
                                ('usable','deliverable',50,'itf_compute'),('robots','robot_use',4,'itf_robots')]:
        value(key+'_ratio',f'''value = 0
every_scope_state = {{
    limit = {{ exists = sg:{good} sg:{good} = {{ state_goods_{'consumption' if good=='itf_robots' else 'production'} > 0 }} }}
    add = itf_{source}
}}
divide = itf_size
divide = {div}''')
    value('ratio_metal','''value = 0.85
add = { value = scaled_gold_reserves min = 0 max = 1 multiply = 0.40 }
add = { value = itf_gold_ratio max = 1 multiply = 0.35 }
subtract = { value = scaled_debt multiply = 0.50 }''')
    value('ratio_fiat','''value = 0.96
add = { value = net_fixed_income multiply = 208 divide = { value = gdp min = 250000 } min = -0.35 max = 0.35 }
subtract = { value = scaled_debt multiply = 0.72 }''')
    value('ratio_power','value = itf_grid_ratio')
    value('ratio_compute','value = itf_usable_ratio')
    value('ratio_output','value = itfd_capacity')
    value('last_coverage','value = 0\nif = { limit = { has_variable = itf_coverage } add = var:itf_coverage }')
    emit('script_values',sv,'zz_itf_currency')
    # Only replace a modifier on a genuine band or law change. No daily polling.
    clear='\n'.join('if = { limit = { has_modifier = '+mk(k,b)+' } remove_modifier = '+mk(k,b)+' }' for k in LAW for b in range(4))
    fx=section('itf_clear_backing',clear)
    def branch(cond,body,kw='if'):return section(kw,one('limit',cond)+'\n'+body)
    update=''
    for j,k in enumerate(LAW):
        run='set_variable = { name = itf_coverage value = itf_ratio_'+k+' }\n'
        for b in range(4):
            key=mk(k,b)
            take=branch('NOT = { has_modifier = '+key+' }','itf_clear_backing = yes\nadd_modifier = { name = '+key+' }')
            run+=branch(f'var:itf_coverage < {THRESHOLDS[b]}',take,'if' if b==0 else 'else_if') if b<3 else section('else',take)
        update+=branch(has('anchor_'+k),run,'if' if not j else 'else_if')
    fx+=section('itf_update_backing',update)
    empty=one('NOR',' '.join(map(has,anchors)))
    badruler='exists = ruler ruler ?= { has_variable = itf_machine_ruler }'
    keep='has_law = law_type:law_itf_synthetic has_law = law_type:law_itf_person'
    retire='ruler = { retire_character = yes }\nif = { limit = { has_variable = itf_synthetic_seen } remove_variable = itf_synthetic_seen }'
    fx+=section('itf_check_axes',branch(empty,'activate_law = law_type:law_itf_anchor_metal')+
        branch(badruler+' NOT = { '+keep+' }',retire)+
        'itf_update_backing = yes')
    emit('scripted_effects',fx,'zz_itf_axes')
    def types(keys):return one('OR',' '.join('type = law_type:'+law(k) for k in keys))
    acts="""on_game_started = { on_actions = { itf_start_axes } }
itf_start_axes = { effect = { every_country = { itf_check_axes = yes } } }
on_monthly_pulse_country = { on_actions = { itf_month_axes } }
itf_month_axes = { effect = { itf_check_axes = yes } }
on_law_activated = { on_actions = { itf_reprice itf_restrict itf_end_synthetic } }
itf_reprice = {
    trigger = { ANCHORS }
    effect = { owner = { itf_update_backing = yes } }
}
itf_restrict = {
    trigger = { NONPERSON }
    effect = { owner = {
        if = { limit = { has_law = law_type:law_itf_synthetic exists = ruler ruler ?= { has_variable = itf_machine_ruler } } ruler = { retire_character = yes } }
        if = { limit = { has_law = law_type:law_itf_synthetic has_variable = itf_synthetic_seen } remove_variable = itf_synthetic_seen }
    } }
}
itf_end_synthetic = {
    trigger = { NOT = { type = law_type:law_itf_synthetic } }
    effect = { owner = {
        if = { limit = { NOT = { has_law = law_type:law_itf_synthetic } has_variable = itf_synthetic_seen } remove_variable = itf_synthetic_seen }
        if = { limit = { NOT = { has_law = law_type:law_itf_synthetic } exists = ruler ruler ?= { has_variable = itf_machine_ruler } } ruler = { retire_character = yes } }
    } }
}""".replace('ANCHORS',types(anchors)).replace('NONPERSON',types(['manual','review','corporate','system']))
    emit('on_actions',acts,'zz_itf_axes')
    # A read-only report. Heavy comparisons run when requested, never on daily AI checks.
    label('itf_currency_report','查看货币锚定','Review currency backing')
    label('itf_currency_report_desc','检查上次核算的覆盖率，比较当前经济在五种制度下的担保能力。未解锁的制度也可试算。','Compare the five systems at current output, including laws not yet unlocked.')
    emit('decisions',"""itf_currency_report = {
    is_shown = { is_player = yes }
    possible = { always = yes }
    when_taken = { trigger_event = { id = itf_currency.1 } }
    ai_chance = { value = 0 }
}""",'zz_itf_currency')
    def pctval(k):return "[GetPlayer.MakeScope.ScriptValue('itf_"+k+"')|%1]"
    label('itf_currency.1.t','货币靠什么支撑？','What backs our money?')
    label('itf_currency.1.d','上次核算的锚定覆盖率为 '+pctval('last_coverage')+'。每月和改法时核算。低于45%失锚，45%起偏紧，85%起稳定，120%起充足。','Last coverage '+pctval('last_coverage')+'. Reassessed monthly and on reform. Thresholds are 45%, 85% and 120%.')
    label('itf_currency.1.f','按当前供需估算，悬停查看依据。各制度互斥，查阅不会改变法律。','Hover for current estimates. Viewing this report does not enact a law.')
    menu=''
    for i,(cn,en,ks) in enumerate([('储备与财政','Reserves and fiscal balance',['metal','fiat']),('电力与算力','Power and compute',['power','compute']),('自动化与生产力','Automation and output',['output'])]):
        opt=f'itf_currency.1.o{i}'
        label(opt,cn+'　'+' / '.join(pctval('ratio_'+k) for k in ks),en+'  '+' / '.join(pctval('ratio_'+k) for k in ks))
        extra='\n机器人投入覆盖率 '+pctval('robots_ratio')+'，有效算力覆盖率 '+pctval('ratio_compute')+'。' if i==2 else ''
        label(opt+'_tt','\n'.join(LAW[k][0]+'　'+zh[law('anchor_'+k)+'_desc'] for k in ks)+extra,'\n'.join(desc[list(LAW).index(k)][1] for k in ks))
        menu+=one('option','name = '+opt+' custom_tooltip = '+opt+'_tt'+(' default_option = yes' if i==0 else ''))+'\n'
    out['events/itf_currency.txt']='namespace = itf_currency\n\n'+section('itf_currency.1','''type = country_event
placement = ROOT
title = itf_currency.1.t
desc = itf_currency.1.d
flavor = itf_currency.1.f
duration = 3
event_image = { video = "asia_politician_parliament_motion" }
icon = "gfx/interface/icons/event_icons/event_industry.dds"
trigger = { }
'''+menu)
    return {law('synthetic'):10,**{law('anchor_'+k):v[3] for k,v in LAW.items()}}
