"""Household subsidies, computing centers, production backing and copper mines."""
import csv,re
from itf_board import B, LAW, OLD, active, change
CENTER='building_itf_board_center'
STAGES=[
 ('desk','电子统计','Electronic statistics','computer-book',7,'itf_computer',(2,5,0,0,20),(500,1500,200),1),
 ('net','全国联网计算','National network','world-link',8,'itf_digital_state',(8,10,0,0,10),(300,800,250),5),
 ('data','大数据分析','Big data analysis','server-chart',9,'itf_app_data',(15,15,10,0,5),(150,400,200),20),
 ('learn','智能经济规划','Intelligent planning','neural-truck',9,'itf_app_dispatch',(25,20,50,25,2),(80,150,100),80),
 ('agi','AGI经济调度','AGI dispatch','mind-world',10,'itf_app_allocation',(40,30,200,100,0),(10,20,15),400)]
MAINT=[
 ('hand','人工维护','Manual servicing','wrench-hand',7,'itf_computer',(10,5,0,0,0),(800,150,100)),
 ('mech','机械化维护','Mechanized servicing','gear-wrench',7,'itf_instrumentation',(8,10,5,0,0),(400,120,60)),
 ('ctrl','自动化维护','Automated servicing','screen-gear',7,'itf_instrumentation',(5,15,5,0,0),(200,80,30)),
 ('arms','机器人维护','Robotic servicing','arm-wrench',8,'itf_industrial_arm',(3,20,0,5,0),(80,40,20)),
 ('auto','自主机器人维护','Autonomous servicing','mind-gear',10,'itf_general_robot',(2,25,0,8,5),(20,10,5))]
def inputs(items):
    return ' '.join(f'goods_input_{g}_add = {n}' for g,n in items.items() if n)
def workers(items):
    return ' '.join(f'building_employment_{g}_add = {n}' for g,n in items.items() if n)
def ready(g,n):
    if g in ('electricity','itf_compute'):
        return f'sg:{g} = {{ state_goods_production >= {n} state_goods_has_local_goods_shortage = no }}'
    return f'owner.market.mg:{g} = {{ market_goods_sell_orders >= {n} market_goods_has_goods_shortage = no }}'
def method_ok(key,b):
    return f'can_activate_production_method = {{ building_type = {b} production_method = {key} }}'
def auto_method(key,b,tech,consumes):
    check=on if b==CENTER else active
    return ' '.join([f'owner = {{ has_technology_researched = {tech} }}',f'OR = {{ {check(key)} {method_ok(key,b)} }}']+[ready(g,n) for g,n in consumes.items() if n])
def highest(options,fallback):
    return ''.join(test(t,b,'else_if' if j else 'if') for j,(t,b) in enumerate(reversed(options)))+'else = { '+fallback+' }'
Q=('clothes','groceries','furniture')
def sv(k,v): return f'set_variable = {{ name = itfd_{k} value = {v} }}'
def lv(k,v): return f'set_local_variable = {{ name = itfd_{k} value = {v} }}'
def add(k,v):return f'change_variable = {{ name = itfd_{k} add = {v} }}'
def mul(k,v):return f'change_variable = {{ name = itfd_{k} multiply = {v} }}'
def test(t,b,kw="if"):return f'{kw} = {{ limit = {{ {t} }}\n{b}\n}}\n'
def init(k,v=0):return test(f'NOT = {{ has_variable = itfd_{k} }}',sv(k,v))
def remove(k):return test('has_modifier = itfd_'+k,'remove_modifier = itfd_'+k)
def cv(pm,b=CENTER):
    return change(pm).replace(B,b)
def on(pm):return active(pm).replace(B,CENTER)
def generate(emit,section,label,zh,en,prices,art,designs,out,mod,game):
    def put(folder,body):emit(folder,body,'zz_itf_distribution')
    def icon(k,cn,english,kind,motif,era=6):
        label(k,cn,english)
        art[k]=(kind,era,cn)
        designs[k]=motif
        return '"gfx/itf/'+k+'.dds"'
    def md(k,cn,english):
        label(k,cn,english)
        label(k+'_desc',cn,english)
        return section(k,'decimals = 2\ncolor = good\ngame_data = { ai_value = 0 }')
    defs=md('state_'+CENTER+'_max_level_add','经济计算中心上限','Economic computing center limit')
    put('modifier_type_definitions',defs)
    tech_file='common/technology/technologies/zz_itf_society.txt'
    out[tech_file]=out[tech_file].replace('state_'+B+'_max_level_add = 5','state_'+CENTER+'_max_level_add = 1')
    center=icon(CENTER,'国家经济计算中心','Economic Computing Center','building','server-office',7)
    label(CENTER+'_desc','每州一个，全国联网。每千万人需 1 点能力。日志显示全国统计覆盖率，居民补贴无需建中心。可独立选择设施维护方式，算力由本州供应。','One per state. National reporting coverage. Optional for grants. Compute must be available locally.')
    put('buildings',section(CENTER,f'''building_group = bg_itf_material_board
icon = {center}
city_type = city
levels_per_mesh = 50
has_max_level = yes
unlocking_technologies = {{ itf_computer }}
possible = {{ owner = {{ has_law = {LAW} has_technology_researched = itf_welfare_state }} }}
required_construction = construction_cost_medium
production_method_groups = {{ pmg_itfd_center pmg_itfd_maintenance }}
ai_value = {{ value = 10 }}
background = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_light_industry.dds"'''))
    pms=[]; groups=[]
    def pm(k,cn,english,motif,body='',era=6):
        img=icon('pm_itfd_'+k,cn,english,'pm',motif,era)
        pms.append(section('pm_itfd_'+k,'texture = '+img+'\n'+body))
        return 'pm_itfd_'+k
    def group(k,cn,english,motif,choices):
        img=icon('pmg_itfd_'+k,cn,english,'pmg',motif)
        groups.append(section('pmg_itfd_'+k,'texture = '+img+'\nproduction_methods = { '+' '.join(choices)+' }'))
    # Preserve the serialized key for save data and PM history. No group lists it.
    label('pm_itfd_recursive','旧版调拨记录','Legacy routing record')
    pms.append(section('pm_itfd_recursive','texture = "gfx/itf/pm_itfd_learn.dds"'))
    # A separate, opt-in expansion slot preserves existing pumps and automation.
    mine='common/buildings/zz_itf.txt'
    assert out[mine].count('pmg_itf_abatement_copper_mine')==1
    out[mine]=out[mine].replace('pmg_itf_abatement_copper_mine','pmg_itf_abatement_copper_mine\n\t\tpmg_itfd_copper')
    ore=[pm('ore_normal','常规采区','Standard pit','blocks-lock')]
    for key,cn,english,era,tech,qty,tools,oil,exp,eng,lab in [
        ('deep','深部矿体扩采','Deep ore expansion',7,'itf_instrumentation',1200,85,45,80,100,450),
        ('complex','低品位矿群联合开采','Integrated low-grade mining',9,'itf_vision',3500,255,135,250,200,700)]:
        ore.append(pm('ore_'+key,cn,english,'blocks-'+('gear' if era==7 else 'mind'),f'''unlocking_technologies = {{ {tech} }}
unlocking_production_methods = {{ pm_itf_cu1 pm_itf_cu2 }}
disallowing_laws = {{ law_industry_banned }}
building_modifiers = {{
    workforce_scaled = {{ goods_input_tools_add = {tools} goods_input_oil_add = {oil} goods_input_explosives_add = {exp} goods_output_copper_add = {qty} }}
    level_scaled = {{ building_employment_engineers_add = {eng} building_employment_laborers_add = {lab} }}
}}''',era))
    group('copper','铜矿扩采','Copper expansion','blocks-factory',ore)
    off=pm('sleep','中心待命','Standby','server-lock')
    centers=[off]; dispatch=[]
    for k,cn,english,motif,era,gate,amt,jobs,power in STAGES:
        goods=dict(zip(('itf_software','itf_computers','itf_compute','itf_ai_services','paper'),amt))
        payroll=dict(zip(('bureaucrats','clerks','engineers'),jobs))
        legal='law_itf_system law_itf_person' if k=='agi' else 'law_itf_services'
        key=pm(k,f'{cn}（{power}点）',f'{english} ({power} pts)',motif,f'''unlocking_technologies = {{ {gate} }}
unlocking_laws = {{ {legal} }}
building_modifiers = {{
    workforce_scaled = {{ {inputs(goods)} }}
    level_scaled = {{ {workers(payroll)} }}
}}''',era)
        centers.append(key)
        rt=auto_method(key,CENTER,gate,goods)
        if k=='net':rt+=' owner = { has_technology_researched = itf_internet }'
        if k=='agi':rt+=' owner = { OR = { has_law = law_type:law_itf_system has_law = law_type:law_itf_person } }'
        dispatch.append((rt,cv(key)))
    group('center','经济计算方式','Economic planning','server-world',centers)
    inactive=pm('maint_off','设施封存','Mothballed','wrench-lock',f'unlocking_production_methods = {{ {off} }}')
    maintenance=[inactive]
    for k,cn,english,motif,era,gate,amt,jobs in MAINT:
        goods=dict(zip(('tools','electricity','engines','itf_robots','itf_ai_services'),amt))
        payroll=dict(zip(('laborers','engineers','clerks'),jobs))
        maintenance.append(pm('maint_'+k,cn,english,motif,f'''unlocking_technologies = {{ {gate} }}
unlocking_production_methods = {{ {' '.join(centers[1:])} }}
building_modifiers = {{
    workforce_scaled = {{ {inputs(goods)} }}
    level_scaled = {{ {workers(payroll)} }}
}}''',era))
    group('maintenance','设施维护','Facilities maintenance','gear-wrench',maintenance)
    cselect=highest(dispatch,cv(off))+'\n'+test(on(off),cv(inactive))+'else = { '+test(on(inactive),cv(maintenance[1]))+' }'
    put('production_methods',''.join(pms));put('production_method_groups',''.join(groups))
    values=[];fx=[];mods=[]
    def val(k,body):values.append(section('itfd_'+k,body))
    def eff(k,body):fx.append(section('itfd_'+k,body))
    def modif(k,cn,english,body,artname):
        label('itfd_'+k,cn,english)
        label('itfd_'+k+'_desc',cn,english)
        mods.append(section('itfd_'+k,'icon = "gfx/itf/'+artname+'.dds"\n'+body))
    modif('share_topup','国有分红补足','State dividend adjustment','country_government_dividends_efficiency_add = 0.05',B)
    eff('dividends',remove('share_topup')+test('has_law = law_type:law_itf_dividend',test('NOT = { has_technology_researched = central_planning } NOT = { has_technology_researched = modern_financial_instruments }','add_modifier = { name = itfd_share_topup multiplier = 2 }')+test('OR = { NOT = { has_technology_researched = central_planning } NOT = { has_technology_researched = modern_financial_instruments } }','add_modifier = { name = itfd_share_topup }','else_if')))
    modif('cash','旧福利调减（已停用）','Expired welfare cut','',B)

    val('center_power','value = 0\n'+''.join(test(on(pm),f'value = {stage[-1]}') for stage,pm in zip(STAGES,centers[1:],strict=True))+f'multiply = b:{CENTER}.occupancy')
    val('demand','value = total_population divide = 10000000 min = 1')
    val('reach','''value = var:itfd_power
if = { limit = { has_law = law_type:law_itf_digital_surveillance has_variable = itfp_connected }
    multiply = { value = 1 subtract = { value = var:itfp_connected multiply = 0.05 } }
}
divide = itfd_demand max = 1 multiply = 100''')
    val('capacity', '''value = 0
every_scope_state = {
    limit = { sg:electricity.state_goods_production > 0 }
    add = {
        value = itf_firm_power
        divide = 100
        add = { value = itf_deliverable divide = 50 }
        add = { value = itf_robot_use divide = 4 }
        multiply = market_access
        divide = 3
    }
}
divide = { value = total_population divide = 1000000 min = 1 }
max = 2''')
    # Monetary headroom counts domestic production above the previous high, once.
    # At the first pulse after adoption all prior output is treated as the baseline.
    cashbase='value = 0\n'
    for g in Q:
        cashbase+=f'add = {{ value = sg:{g}.state_goods_production min = 0 multiply = {prices[g]} }}\n'
    val('output',cashbase+'multiply = market_access')
    val('issuance','''value = itfd_output
subtract = var:itfd_peak
min = 0
max = var:itfd_fresh
multiply = 0.10
multiply = 4.33333''')
    val('issuance_cap','value = fixed_income\nmin = 0\nmultiply = 0.04')
    # Subsidies do not introduce new goods, duplicate needs, or buy packages.
    for folder in ('goods','pop_needs','decisions'):
        put(folder,'# Native needs and goods. All controls are in the journal.')
    modif('benefit','居民消费补贴','Household subsidy','state_dependent_wage_add = 1',B)
    modif('outlay','居民消费补贴周支出','Weekly household grants','country_expenses_add = 1',B)
    eff('compute',cselect)
    eff('center_stop',cv('pm_itfd_sleep')+'\n'+cv(inactive))
    def states(body,guard=''):
        return 'every_scope_state = {\n'+('limit = { '+guard+' }\n' if guard else '')+body+'\n}\n'
    def calc(k,v):return sv(k,'{ value = '+v+' }')+'\n'
    def sum_up(k,v):return 'owner = { '+add(k,'{ value = '+v+' }')+' }\n'
    def clearvar(k):return test('has_variable = '+k,'remove_variable = '+k)
    def blocks(path):
        s=re.sub('#.*','',(game/'common'/path).read_text('utf-8-sig'))
        return dict(re.findall(r'^(\w+)\s*=\s*\{(.*?)^\}',s,re.M|re.S))
    needs={k[8:]:list(dict.fromkeys(re.findall(r'\bgoods\s*=\s*(\w+)',body)))
           for k,body in blocks('pop_needs/00_pop_needs.txt').items() if k.startswith('popneed_')}
    packages={int(k[7:]):{name:int(n) for name,n in re.findall(r'\bpopneed_(\w+)\s*=\s*(\d+)',body)}
              for k,body in blocks('buy_packages/00_buy_packages.txt').items()}
    assert sorted(packages)==list(range(1,100))
    assert set(GOODS)=={g for group in needs.values() for g in group}
    assert set(needs)==set().union(*(p.keys() for p in packages.values()))
    # One pass over pops per monthly review. A binary lookup selects the
    # appropriate vanilla wealth basket without one population loop per good.
    def bracket(keys):
        if len(keys)==1:
            return 'state = {\n'+''.join(add('need_'+name,'{ value = local_var:itfd_people multiply = '+str(n)+' }')+'\n'
                     for name,n in packages[keys[0]].items() if n)+'}\n'
        mid=len(keys)//2
        return test('wealth < '+str(keys[mid]),bracket(keys[:mid]))+'else = {\n'+bracket(keys[mid:])+'}\n'
    eff('census',lv('people','{ value = workforce add = { value = dependents multiply = 0.5 } divide = 10000 }')+
        'state = { '+add('deps','prev.dependents')+' }\n'+
        test('OR = { state.owner = { NOT = { has_variable = itfr_state } } wealth <= state.owner.var:itfr_cap }',bracket(sorted(packages))))
    scan=remove('cash')+sv('deps',0)+sv('relief',0)+sv('base',0)+'\n'
    scan+=''.join(sv('need_'+k,0)+'\n' for k in needs)
    scan+='every_scope_pop = { itfd_census = yes }\n'
    for g in GOODS:
        scan+=calc('price_'+g,f'sg:{g}.state_goods_pricier add = 1 multiply = {prices[g]} min = 0')
        scan+=calc('qty_'+g,f'sg:{g}.state_goods_consumption min = 0')
    # For a category with industrial as well as household orders, scale down
    # apparent demand to the household budget. Never pay twice for a shared good.
    for k,basket in needs.items():
        denom='0 '+''.join(f'add = {{ value = var:itfd_qty_{g} multiply = {prices[g]} }} ' for g in basket)
        scan+=calc('ratio_'+k,'var:itfd_need_'+k+' divide = { value = '+denom+' min = 0.01 } min = 0 max = 1')
    for g in GOODS:
        ratio='0 '+''.join(f'add = var:itfd_ratio_{k} ' for k,items in needs.items() if g in items)
        scan+=calc('qty_'+g,ratio+'max = 1 multiply = var:itfd_qty_'+g)
        if g=='services':
            scan+=test('owner = { NOT = { has_technology_researched = itf_digital_state } }',sv('qty_services',0))
        scan+=test('OR = { var:itfd_deps <= 0 modifier:state_dependent_wage_mult <= -1 }',sv('qty_'+g,0))
        if g in ESSENTIAL:
            scan+=add('base',f'{{ value = var:itfd_qty_{g} multiply = var:itfd_price_{g} }}')+'\n'
        scan+=sum_up('units_'+g,'prev.var:itfd_qty_'+g)
    scan+=sv('sampled',1)+sv('payer','owner')
    eff('scan',scan)
    enabled='has_law = '+LAW+' in_default = no'
    safe='has_variable = itfd_sampled var:itfd_deps > 0 modifier:state_dependent_wage_mult > -1'
    initialise=init('page',1)+init('bill')+init('estimate')+init('issue')+init('power')+init('reach')
    pay=remove('benefit')+sv('grant',0)+sv('relief',0)+sv('fresh',0)+'\n'
    repay=sv('bill',0)
    review=sv('estimate',0)+sv('power',0)+sv('issue',0)
    proposals=take=undo=blank=''
    for g in GOODS:
        initialise+=init('draft_'+g)+init('rate_'+g)
        review+=sv('units_'+g,0)+'\n'
        repay+=sv('paid_'+g,0)+'\n'
        for mode,rate in [('proposed','draft'),('due','rate')]:
            val(mode+'_'+g,f'value = owner.var:itfd_{rate}_{g} max = var:itfd_price_{g} min = 0 multiply = var:itfd_qty_{g}')
        quote=sv('quote_'+g,0)+test('var:itfd_draft_'+g+' > 0',states(sum_up('quote_'+g,'prev.itfd_proposed_'+g),safe))
        eff('price_'+g,quote)
        proposals+='itfd_price_'+g+' = yes\n'+add('estimate','var:itfd_quote_'+g)+'\n'
        item=sv('item','itfd_due_'+g)+test('owner = { has_variable = itfr_state }',mul('item','owner.var:itfr_share'))+add('grant','var:itfd_item')+sum_up('paid_'+g,'prev.var:itfd_item')
        if g in ESSENTIAL:item+=add('relief','var:itfd_item')
        if g in Q:item+=add('fresh','var:itfd_item')
        pay+=test(f'owner = {{ var:itfd_rate_{g} > 0 }}',item)
        take+=sv('rate_'+g,'var:itfd_draft_'+g)+'\n'
        undo+=sv('draft_'+g,'var:itfd_rate_'+g)+sv('quote_'+g,'var:itfd_paid_'+g)+'\n'
        blank+=sv('draft_'+g,0)+sv('quote_'+g,0)+'\n'
    pay+=calc('relief','var:itfd_relief divide = { value = var:itfd_base min = 0.01 } multiply = 100 max = 100')
    pay+=test('var:itfd_grant > 0',calc('wage','var:itfd_grant multiply = 52 divide = { value = var:itfd_deps min = 1 } divide = { value = modifier:state_dependent_wage_mult add = 1 min = 0.01 }')+
        test('var:itfd_wage > 0','add_modifier = { name = itfd_benefit multiplier = var:itfd_wage }\n'+sum_up('bill','prev.var:itfd_grant')))
    eff('pay_state',pay)
    debit=remove('outlay')+test('var:itfd_bill > 0','add_modifier = { name = itfd_outlay multiplier = var:itfd_bill }')
    eff('debit',debit)
    eff('pay',repay+states('itfd_pay_state = yes',safe)+'itfd_debit = yes')
    eff('apply',test(enabled+' has_variable = itfd_ready',take+'itfd_pay = yes\n'))
    eff('undo',undo+sv('estimate','var:itfd_bill'))
    eff('blank',blank+sv('estimate',0))
    eff('stop','itfr_disable = yes\nitfd_blank = yes\n'+take+repay+remove('outlay')+clearvar('itfd_ready')+sv('issue',0)+
        states(remove('benefit')+remove('cash')+sv('relief',0)+sv('grant',0)+clearvar('itfd_sampled')+clearvar('itfd_payer'),
               'OR = { has_variable = itfd_sampled has_modifier = itfd_benefit has_modifier = itfd_cash }'))
    # Treasury debits are weekly engine expenses. Monetary backing runs only
    # on a monthly pulse. UI changes can never trigger additional issuance.
    backing=init('peak','itfd_output')+test('itfd_output > var:itfd_peak',
        test('sg:electricity.state_goods_production > 0 sg:electricity = { state_goods_has_local_goods_shortage = no } market_access >= 0.30 owner = { itf_board_cpi <= 1.03 in_default = no }',
             lv('amount','itfd_issuance')+'owner = { '+add('issue','local_var:itfd_amount')+' }')+sv('peak','itfd_output'))
    eff('backing',states(backing,safe)+test('var:itfd_issue > 0',
        test('var:itfd_issue > itfd_issuance_cap',sv('issue','itfd_issuance_cap'))+'add_treasury = var:itfd_issue'))
    old='OR = { '+' '.join('has_building = '+k for k in OLD)+' }'
    retire=''.join(test('has_active_building = '+k,'deactivate_building = { building = '+k+' }') for k in OLD)
    retire+=remove('cash')+sv('relief',0)
    eff('retire',states(retire+sv('retired',1),old+' NOT = { has_variable = itfd_retired }')+
        ''.join(clearvar(k) for k in ('itfd_swap','itf_board_suspended','itfd_pause'))+test('has_variable_list = itfd_states','clear_variable_list = itfd_states'))
    compute=test(f'NOT = {{ has_active_building = {CENTER} }}','activate_building = { building = '+CENTER+' }')
    compute+=test(f'b:{CENTER} ?= {{ building_has_goods_shortage = no occupancy > 0 }} NOT = {{ {on(inactive)} }}',
        lv('power','itfd_center_power')+'owner = { '+add('power','local_var:itfd_power')+' }')+'itfd_compute = yes'
    review+=states(compute,'has_building = '+CENTER)+sv('reach','itfd_reach')
    review+=test('has_variable = itfr_state','itfr_state_rates = yes')+states('itfd_scan = yes')+proposals
    review+=test('has_variable = itfr_state','itfr_state_budget = yes')+'itfd_pay = yes\n'+sv('ready',1)
    eff('review',initialise+review)
    je='je_itfd_distribution'
    enroll='itfr_enroll = yes\n'+test(f'is_player = yes NOT = {{ has_journal_entry = {je} }}',f'add_journal_entry = {{ type = {je} }}')
    eff('month',test('OR = { '+old+' has_variable_list = itfd_states }','itfd_retire = yes')+test(enabled,enroll+'itfd_review = yes\n'+test('has_law = law_type:law_itf_anchor_output','itfd_backing = yes'))+
        'else = { itfd_stop = yes\n'+states('itfd_center_stop = yes','has_active_building = '+CENTER)+' }\n')
    # Losing a state must remove the local transfer even between monthly reviews.
    # The new owner may already have taken over. Price the lost state's
    # cached quantities with the old payer's two schedules, not owner.var.
    release=''
    for g in GOODS:
        lost='prev.var:itfd_qty_'+g
        release+=calc('units_'+g,'var:itfd_units_'+g+' subtract = '+lost+' min = 0')
        for rate,column in [('draft','quote'),('rate','paid')]:
            due=f'var:itfd_{rate}_{g} max = prev.var:itfd_price_{g} min = 0 multiply = {lost}'
            if rate=='rate':due+=' if = { limit = { has_variable = itfr_state } multiply = var:itfr_share }'
            release+=calc(column+'_'+g,f'var:itfd_{column}_{g} subtract = {{ value = {due} }} min = 0')
        release+=add('estimate','var:itfd_quote_'+g)+'\n'
    release='var:itfd_payer ?= {\n'+test('has_variable = itfd_ready',
        sv('estimate',0)+release+calc('bill','var:itfd_bill subtract = prev.var:itfd_grant min = 0')+'itfd_debit = yes')+'}\n'
    eff('detach',test('has_variable = itfd_payer has_variable = itfd_grant',release)+remove('benefit')+remove('cash')+
        clearvar('itfd_sampled')+clearvar('itfd_payer')+sv('grant',0)+sv('relief',0))
    put('on_actions',f'''on_monthly_pulse_country = {{ on_actions = {{ itfd_recheck_dividends itfd_monthly }} }}
itfd_recheck_dividends = {{
    trigger = {{ OR = {{ has_modifier = itfd_share_topup AND = {{ has_law = law_type:law_itf_dividend OR = {{ NOT = {{ has_technology_researched = central_planning }} NOT = {{ has_technology_researched = modern_financial_instruments }} }} }} }} }}
    effect = {{ itfd_dividends = yes }}
}}
itfd_monthly = {{
    trigger = {{ OR = {{ AND = {{ has_law = {LAW} OR = {{ is_player = yes has_variable = itfd_ready has_building = {CENTER} }} }} has_modifier = itfd_outlay {old} }} }}
    effect = {{ itfd_month = yes }}
}}
on_law_activated = {{ on_actions = {{ itfd_law itfd_law_dividend }} }}
itfd_law_dividend = {{
    trigger = {{ law_type = {{ is_same_law_group_as = law_type:law_itf_dividend }} }}
    effect = {{ owner = {{ itfd_dividends = yes }} }}
}}
itfd_law = {{
    trigger = {{ law_type = {{ is_same_law_group_as = {LAW} }} }}
    effect = {{ owner = {{
        if = {{ limit = {{ NOT = {{ has_law = {LAW} }} }}
            itfd_stop = yes
            {states('itfd_center_stop = yes\ndeactivate_building = { building = '+CENTER+' }','has_active_building = '+CENTER)}
        }}
        else_if = {{ limit = {{ is_player = yes in_default = no }} {enroll} itfd_review = yes }}
    }} }}
}}
on_country_default = {{ on_actions = {{ itfd_default }} }}
itfd_default = {{ trigger = {{ OR = {{ has_variable = itfr_active has_variable = itfr_state has_variable = itfd_ready has_modifier = itfd_outlay }} }} effect = {{ itfd_stop = yes }} }}
on_state_owner_change = {{ on_actions = {{ itfd_transfer }} }}
itfd_transfer = {{ trigger = {{ OR = {{ has_variable = itfd_sampled has_modifier = itfd_benefit has_modifier = itfd_cash }} }} effect = {{ itfd_detach = yes }} }}''')
    put('script_values',''.join(values))
    put('static_modifiers',''.join(mods))
    put('scripted_effects',''.join(fx))
    journal(put,section,label,mod,prices)

# Pages cover every good in the vanilla household baskets. No industrial
# inputs are added merely because a board used to stock them.
PAGES=[
 ('食品','Food','grain fish meat fruit groceries sugar','谷物 鱼类 肉类 水果 加工食品 食糖'),
 ('日用','Home','clothes fabric furniture wood glass paper','衣物 织物 家具 木材 玻璃 纸张'),
 ('服务','Utilities','services electricity coal oil transportation telephones automobiles','服务 电力 煤炭 石油 运输 电话 汽车'),
 ('改善','Luxury','luxury_clothes luxury_furniture porcelain silk radios fine_art','高档衣物 高档家具 瓷器 丝绸 收音机 艺术品'),
 ('饮品','Drinks','tea coffee wine liquor tobacco opium','茶叶 咖啡 葡萄酒 烈酒 烟草 鸦片'),
 ('休闲','Leisure','small_arms aeroplanes clippers steamers','轻武器 飞机 帆船 蒸汽船')]
GOODS={g:cn for _,_,goods,titles in PAGES for g,cn in zip(goods.split(),titles.split(),strict=True)}
ESSENTIAL=set('grain fish meat fruit groceries clothes fabric furniture services electricity wood coal oil'.split())
def reference(path,prices):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        tab=csv.writer(f)
        tab.writerow(['日志页','商品','键','原版基价','初始每份补贴','最高可设','额外条件'])
        for page,_,goods,_ in PAGES:
            for g in goods.split():
                tab.writerow([page,GOODS[g],g,prices[g],0,prices[g]*2,'电子政务' if g=='services' else '无'])

def journal(put,section,label,mod,prices):
    key='je_itfd_distribution'
    label(key,'居民消费补贴','Household subsidies')
    label(key+'_reason','选择商品并调整每份补贴，查看预计周支出后应用。按州估算用量，补贴随受抚养人口收入发放。无受抚养人口的家庭领不到，未购买的家庭也可能受益。商店价格不变。','Set a grant per unit, then apply the weekly estimate. Payments use estimated state demand and dependent income. Households without dependents receive nothing. Others may benefit without buying. Shop prices do not change.')
    label(key+'_status','物资配给期间手动方案锁定。每月重算。每份实补不超过州价。国家违约或退出全民基本服务时清零。','Manual grants lock during rationing. Monthly review. Grants are capped at local prices and reset on default or repeal.')
    put('journal_entries',section(key,f'''icon = "gfx/itf/{B}.dds"
group = je_group_internal_affairs
widget = {{
    gui = "gui/journal_entry_widgets/itf_distribution.gui"
    name = "widget_je_itfd_ledger"
    container = "custom_widget_container_3"
}}
is_shown_when_inactive = {{ has_law = {LAW} }}
possible = {{ has_law = {LAW} }}
activation_description = {{ always = yes }}
can_deactivate = yes
weight = 100'''))
    scripts=[]
    def action(k,effect,extra=''):
        name='itfd_ui_'+k
        scripts.append(section(name,f'''scope = country
is_shown = {{ has_law = {LAW} }}
is_valid = {{ is_player = yes in_default = no has_variable = itfd_ready NOR = {{ has_variable = itfr_active has_variable = itfr_state }} {extra} }}
effect = {{ {effect} }}'''))
        return name
    def value(k,form='0'):
        return "[JournalEntry.GetCountry.MakeScope.Var('itfd_"+k+"').GetValue|"+form+"]"
    def txt(k,cn,en):
        label('itfd_ui_'+k,cn,en)
        return "[Localize('itfd_ui_"+k+"')]"
    def row(x,y,w,v):
        return f'text_single = {{ using = Font_Size_Small position = {{ {x} {y} }} size = {{ {w} 25 }} raw_text = "{v}" }}\n'
    def button(x,y,w,loc,name):
        call="GetScriptedGui('"+name+"')."
        scope='(GuiScope.SetRoot(GetPlayer.MakeScope).End)'
        compact='buttonText = { text_single = { size = { 100% 100% } autoresize = no margin = { 1 0 } align = center|nobaseline using = Font_Size_Small } }' if w<90 else ''
        return f'''button_standard = {{
    position = {{ {x} {y} }} size = {{ {w} 32 }}
    text = "{loc}"
    enabled = "[{call}IsValid{scope}]"
    onclick = "[{call}Execute{scope}]"
    {compact}
}}
'''
    for k,cn,en in [('m5','−5','−5'),('m1','−1','−1'),('p1','+1','+1'),('p5','+5','+5')]:
        label('itfd_step_'+k,cn,en)
    gui='''flowcontainer = {
    name = "widget_je_itfd_ledger"
    direction = vertical
    widget = {
        size = { 498 484 }
'''
    gui+=row(5,0,240,txt('bill','现行每周支出','Current / week')+'  £'+value('bill','1'))
    gui+=row(248,0,245,txt('estimate','预计每周支出','Plan / week')+'  £'+value('estimate','1'))
    gui+=row(5,26,490,txt('help','每份金额以 £ 计。点「应用方案」后生效，每月重估。','£ per unit. Apply to start. Estimates update monthly.'))
    gui+=row(5,52,490,txt('lock','配给中请先到「物资配给」停发。服务需电子政务。','Stop Rationing to edit. Services require e-gov.'))
    for j,(cn,en,goods,_) in enumerate(PAGES,1):
        k='tab_'+str(j)
        label('itfd_ui_'+k,cn,en)
        gui+=button(3+(j-1)*82,82,79,'itfd_ui_'+k,action(k,sv('page',j),'NOT = { var:itfd_page = '+str(j)+' }'))
    for x,w,k,cn,en in [(5,80,'good','商品','Item'),(90,66,'unit','周量约','Units'),(160,47,'rate','现补','Now'),(210,48,'draft','拟补','Plan'),(266,125,'step','调整每份','Change'),(398,98,'sum','预计 £/周','Est. £/w')]:
        gui+=row(x,121,w,txt(k,cn,en))
    english={'luxury_clothes':'Fine clothes','luxury_furniture':'Fine furn.','transportation':'Transit','automobiles':'Cars','aeroplanes':'Planes','groceries':'Groceries','electricity':'Power','small_arms':'Arms','telephones':'Phones','porcelain':'China','furniture':'Furniture'}
    for j,(cn,en,goods,_) in enumerate(PAGES,1):
        page='itfd_ui_page_'+str(j)
        scripts.append(section(page,'scope = country\nis_valid = { has_variable = itfd_page var:itfd_page = '+str(j)+' }'))
        gui+='''widget = {
    position = { 0 147 } size = { 498 266 }
    visible = "[GetScriptedGui('''+"'"+page+"'"+''').IsValid(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
'''
        for idx,g in enumerate(goods.split()):
            y=idx*38
            gui+=row(5,y+3,84,txt('item_'+g,GOODS[g],english.get(g,g.replace('_',' ').title())))
            gui+=row(90,y+3,68,value('units_'+g))
            gui+=row(163,y+3,44,value('rate_'+g))
            gui+=row(213,y+3,44,value('draft_'+g))
            gui+=row(398,y+3,98,value('quote_'+g,'1'))
            for pos,(code,delta) in enumerate([('m5',-5),('m1',-1),('p1',1),('p5',5)]):
                cap=2*prices[g]
                extra=f'var:itfd_draft_{g} '+('> 0' if delta<0 else f'< {cap}')
                if g=='services' and delta>0:extra+=' has_technology_researched = itf_digital_state'
                effect=add('estimate','{ value = var:itfd_quote_'+g+' multiply = -1 }')+'\n'
                effect+=sv('draft_'+g,f'{{ value = var:itfd_draft_{g} add = {delta} min = 0 max = {cap} }}')
                effect+='\nitfd_price_'+g+' = yes\n'+add('estimate','var:itfd_quote_'+g)
                gui+=button(246+pos*37,y,36,'itfd_step_'+code,action(g+'_'+code,effect,extra))
        gui+='}\n'
    for i,(k,cn,en,effect) in enumerate([
        ('apply','应用方案','Apply','itfd_apply = yes'),
        ('undo','撤销修改','Undo','itfd_undo = yes'),
        ('blank','草案清零','Clear plan','itfd_blank = yes'),
        ('halt','全部停发','Stop all','itfd_blank = yes itfd_apply = yes')]):
        label('itfd_ui_'+k,cn,en)
        gui+=button(3+i*123,418,120,'itfd_ui_'+k,action(k,effect))
    gui+=row(5,455,490,txt('reach','计算覆盖','Compute')+' '+value('reach')+'%    '+txt('issue','本月生产力发行','Output issue')+' £'+value('issue'))
    gui+='    }\n}\n'
    put('scripted_guis',''.join(scripts))
    (mod/'gui/journal_entry_widgets/itf_distribution.gui').write_text(gui,encoding='utf-8-sig')

