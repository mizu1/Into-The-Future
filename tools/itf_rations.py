"""Shared country policy for estimated state transfers and local purchase receipts."""
from itf_board import LAW
from itf_distribution import GOODS, PAGES

DEFAULT = set('grain fish fabric wood groceries clothes furniture paper services transportation electricity coal oil glass meat fruit'.split())
assert DEFAULT <= set(GOODS) and len(GOODS) == 35
def var(name, value):
    return f'set_variable = {{ name = itfr_{name} value = {value} }}\n'

def test(cond, effects):
    return 'if = { limit = { '+cond+' }\n'+effects+'}\n'

def clear(name):
    return test('has_variable = itfr_'+name,'remove_variable = itfr_'+name+'\n')

def item_switch(key):
    return 'var:itfr_pick_'+key+' > 0'

def enabled(key):
    return item_switch(key)+(' has_technology_researched = itf_digital_state' if key=='services' else '')

def select(keys):
    return ''.join(var('pick_'+key,int(key in keys)) for key in GOODS)

def changes():
    return 'itfr_count_items = yes\n'+test('OR = { has_variable = itfr_active has_variable = itfr_state }',var('dirty',1))

def policy(section, prices):
    fx=section('itfr_count_items',var('count',0)+''.join(test(enabled(g),'change_variable = { name = itfr_count add = 1 }\n') for g in GOODS))
    fx+=section('itfr_defaults',select(DEFAULT)+var('cap',15)+var('page',1)+'itfr_count_items = yes')
    fx+=section('itfr_init',test('NOT = { has_variable = itfr_cap }','itfr_defaults = yes\n')+
                ''.join(test('NOT = { has_variable = itfr_'+k+' }',var(k,0)) for k in ['paid','net','pool','new','after','share'])+'itfr_count_items = yes')
    fx+=section('itfr_state_start','itfd_stop = yes\nitfr_init = yes\n'+clear('error')+var('state',1)+'itfd_review = yes')
    fx+=section('itfr_end','itfd_stop = yes\nitfd_review = yes')
    # Automatic state grants use the ordinary pricing, payroll and loss-of-state code.
    # The 2x base quote is clamped to the local price before the budget cap.
    fx+=section('itfr_state_rates','itfr_init = yes\n'+clear('dirty')+''.join(
        'set_variable = { name = itfd_draft_'+g+' value = 0 }\n'+test(enabled(g),
        'set_variable = { name = itfd_draft_'+g+' value = '+str(2*prices[g])+' }\n')+
        'set_variable = { name = itfd_rate_'+g+' value = var:itfd_draft_'+g+' }\n' for g in GOODS))
    fx+=section('itfr_state_budget','''set_variable = { name = itfr_net value = { value = net_total_income add = var:itfd_bill } }
set_variable = { name = itfr_new value = { value = var:itfr_net min = 0 multiply = 0.5 max = { value = gold_reserves min = 0 multiply = 0.02 } } }
set_variable = { name = itfr_share value = { value = var:itfr_new divide = { value = var:itfd_estimate min = 0.01 } min = 0 max = 1 } }
''')
    return fx

def add_commands(section, native_valid):
    commands=[]
    def action(name,condition,effect=''):
        commands.append(section('itfr_'+name,'scope = country\nis_valid = { '+condition+' }'+('\neffect = { '+effect+' }'if effect else '')))
    edit='is_player = yes has_law = '+LAW+' has_variable = itfr_cap'
    can_start=' gold_reserves > 0 in_default = no NOR = { has_variable = itfr_active has_variable = itfr_state } var:itfr_count > 0'
    action('state_start',edit+can_start,'itfr_state_start = yes')
    action('start',native_valid+' has_variable = itfr_cap'+can_start,'itfr_enable = yes')
    action('stop','is_player = yes OR = { has_variable = itfr_active has_variable = itfr_state }','itfr_end = yes')
    for k,t in [('linked','itfr_link = yes'),('running','has_variable = itfr_active'),('state','has_variable = itfr_state'),('dirty','has_variable = itfr_dirty'),('fault','has_variable = itfr_error'),('digital','has_technology_researched = itf_digital_state')]:
        action(k,t)
    for i in range(1,len(PAGES)+1):
        action('page_'+str(i),'has_variable = itfr_page var:itfr_page = '+str(i))
        action('tab_'+str(i),edit+' NOT = { var:itfr_page = '+str(i)+' }',var('page',i))
    for g in GOODS:
        key='pick_'+g
        action('has_'+g,'has_variable = itfr_'+key+' '+item_switch(g))
        action('toggle_'+g,edit+(' has_technology_researched = itf_digital_state' if g=='services' else ''),
               test(item_switch(g),var(key,0))+'else = { '+var(key,1)+' }\n'+changes())
    for name,delta in [('m5',-5),('m1',-1),('p1',1),('p5',5)]:
        action(name,edit+' var:itfr_cap '+('< 99' if delta>0 else '> 1'),
               var('cap','{ value = var:itfr_cap add = '+str(delta)+' min = 1 max = 99 }')+changes())
    action('all',edit,select(GOODS)+changes())
    action('none',edit,select(())+changes())
    action('reset',edit,'itfr_defaults = yes\n'+changes())
    return ''.join(commands)

def bridge():
    # Three reversible observations encode two separate words and the inclusive
    # limit. A complete frame is mandatory before accepting any POPs.
    fields=[]
    for i,chunk in enumerate([list(GOODS)[:18],list(GOODS)[18:]]):
        fields.append(var('word','0.1')+''.join(test(enabled(g),'change_variable = { name = itfr_word add = %.5f }\n'%((1<<j)/100000))for j,g in enumerate(chunk)))
    fields.append(var('word','{ value = var:itfr_cap multiply = 0.00001 add = 0.1 }'))
    return ''.join(block+'''add_treasury = var:itfr_word
debug_log = "ITFR [THIS.GetCountry.GetGoldReserves]"
add_treasury = { value = var:itfr_word multiply = -1 }
''' for block in fields)

def widget(mod,label):
    parts=['''flowcontainer = {
    name = "widget_je_itfr_receipts"
    direction = vertical
    widget = {
        size = { 498 484 }
''']
    def call(k,fn='IsValid'):
        return "GetScriptedGui('itfr_"+k+"')."+fn+"(GuiScope.SetRoot(GetPlayer.MakeScope).End)"
    def val(k,form='0',prefix='itfr_'):
        return "[JournalEntry.GetCountry.MakeScope.Var('"+prefix+k+"').GetValue|"+form+"]"
    def row(k,cn,en,x,y,w,extra='',cond=''):
        label('itfr_ui_'+k,cn,en)
        vis='visible = "['+cond+']" ' if cond else ''
        parts.append(f'''text_single = {{ using = Font_Size_Small position = {{ {x} {y} }} size = {{ {w} 25 }} {vis}raw_text = "[Localize('itfr_ui_{k}')]{extra}" }}\n''')
    def button(k,cn,en,x,y,w,cond='',loc=None):
        tag='itfr_ui_'+(loc or k)
        label(tag,cn,en)
        vis='visible = "['+cond+']" 'if cond else ''
        parts.append(f'''button_standard = {{
    position = {{ {x} {y} }} size = {{ {w} 31 }}
    {vis}text = "{tag}"
    enabled = "[{call(k)}]"
    onclick = "[{call(k,'Execute')}]"
    buttonText = {{ text_single = {{ size = {{ 100% 100% }} autoresize = no margin = {{ 1 0 }} align = center|nobaseline using = Font_Size_Small }} }}
}}
''')
    native=call('running')
    state=call('state')
    idle='And(Not('+native+'),Not('+state+'))'
    linked=call('linked')
    row('cap','财富上限（含）','Wealth up to',4,3,164,'  '+val('cap'))
    for i,(key,text)in enumerate([('m5','−5'),('m1','−1'),('p1','+1'),('p5','+5')]):
        button(key,text,text,165+51*i,0,49)
    row('count','可配商品','Items',376,3,120,'  '+val('count'))
    for i,(cn,en,_,_)in enumerate(PAGES,1):
        button('tab_'+str(i),cn,en,3+(i-1)*82,39,80)
    short={'luxury_clothes':'Fine clothes','luxury_furniture':'Fine furniture','transportation':'Transit'}
    for i,(_,_,keys,_)in enumerate(PAGES,1):
        parts.append('widget = { position = { 0 77 } size = { 498 141 } visible = "['+call('page_'+str(i))+']"\n')
        for n,key in enumerate(keys.split()):
            cn=GOODS[key]
            en=short.get(key,key.replace('_',' ').title())
            selected=call('has_'+key)
            for yes in [True,False]:
                cond=selected if yes else 'Not('+selected+')'
                if key=='services':cond='And('+call('digital')+','+cond+')'
                button('toggle_'+key,('已选  'if yes else '未选  ')+cn,('ON   'if yes else 'OFF   ')+en,
                       4+n%2*247,n//2*35,242,cond,('yes_'if yes else 'no_')+key)
            if key=='services':
                button('toggle_services','服务 · 需电子政务','Services need e-gov',4+n%2*247,n//2*35,242,'Not('+call('digital')+')','locked')
        parts.append('}\n')
    for i,(key,cn,en)in enumerate([('all','全选','All goods'),('none','清空','Clear'),('reset','恢复刚需与 15 档','Defaults · 15')]):
        button(key,cn,en,4+i*164,222,161)
    row('state','按州配给中 · 财富上限只用于估算，整州受抚养人口受益。','State grants · Wealth filters estimates only.',4,260,490,cond=state)
    row('native','逐笔抵扣中 · 按实际购买结算，超过上限不再分配。','Receipts · Only eligible buyers get discounts.',4,260,490,cond=native)
    row('idle','未开启 · 选择模式会清空原手动补贴和草案。','Off · Starting clears manual subsidies.',4,260,490,cond='And('+idle+',Not('+call('fault')+'))')
    row('fault','逐笔组件未响应，已停发。可改用按州配给。','Local helper offline. State grants available.',4,260,490,cond=call('fault'))
    row('change','改动待生效 · 按州下月重算，逐笔下周重算。','Pending · Next month or next weekly cycle.',4,286,490,cond=call('dirty'))
    row('note','上限含本档，服务需电子政务。切换模式请先停发。','Inclusive cap. Stop before switching modes.',4,286,490,cond='Not('+call('dirty')+')')
    for i,(key,cn,en)in enumerate([('net','常规周结余','Base balance'),('new','新增预算上限','Weekly limit')]):
        row(key,cn,en,4+i*247,315,245,' £'+val(key,'1'))
    for prefix,cond,items in [('itfd_',state,[('estimate','估算全价','Full cost'),('bill','每周州补助','State grants')]),('itfr_','Not('+state+')',[('paid','上期抵扣','Last paid'),('pool','本周预留','Held')])]:
        for i,(key,cn,en)in enumerate(items):
            row(key,cn,en,4+i*247,341,245,' £'+val(key,'1',prefix),cond)
    row('after','减去抵扣后的周结余','After discounts',4,368,490,' £'+val('after','1'),native)
    row('monthly','按州每月重估，游戏顶部预算已计入这项补助。','Monthly. Grant included in game budget.',4,368,490,cond=state)
    row('limits','需至少一项可配商品、正黄金储备且未违约。','Select goods. Requires reserves and no default.',4,368,490,cond=idle)
    row('both','按州补助可覆盖其他家庭。逐笔仅限单机。','State grants may reach others. Solo receipts.',4,397,490,cond=linked)
    row('solo','按州发给全州受抚养人口。逐笔抵扣需单机组件。','State grants reach dependents across the state.',4,397,490,cond='Not('+linked+')')
    button('state_start','按州配给','State grants',4,436,160)
    button('start','逐笔抵扣','Receipts',168,436,160)
    button('stop','停止配给','Stop',332,436,160)
    (mod/'gui/journal_entry_widgets/itf_receipts.gui').write_text(''.join(parts)+'    }\n}\n',encoding='utf-8-sig')
