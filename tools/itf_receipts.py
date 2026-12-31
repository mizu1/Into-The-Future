"""Opt-in household receipts. The ordinary mod never touches a game executable."""
from itf_board import LAW
import json,re
import itf_rations as ration

def generate(emit,section,label,mod,out,prices,game):
    def write(folder,body,name='zz_itf_receipts'):
        emit(folder,body,name)
    link='zz_itf_receipt_link'
    write('scripted_triggers','itfr_link = { always = no }',link)
    # Safe fallback after loading an active save through the normal launcher.
    refund='''if = { limit = { has_variable = itfr_pool var:itfr_pool > 0 } add_treasury = var:itfr_pool }
set_variable = { name = itfr_paid value = 0 }'''
    write('scripted_effects',section('itfr_settle',refund)+section('itfr_reserve','set_variable = { name = itfr_pool value = 0 }'),link)
    root=mod/'tools/receipt/link'
    def overlay(path,text,codec='utf-8-sig'):
        p=root/path
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text(text,encoding=codec)
    overlay('.metadata/metadata.json',json.dumps(dict(name="ITF Receipts (local single player)",id='itf_local_receipts',version='0.21.0',short_description='Optional local single-player receipt settlement',supported_game_version='1.15.*',tags=[],relationships=[],game_custom_data={'multiplayer_synchronized':True}),indent=2),'utf-8')
    overlay('common/scripted_triggers/'+link+'.txt','itfr_link = { always = yes }\n')
    names=re.findall(r'^(\w+) = \{',(game/'common/goods/00_goods.txt').read_text('utf-8-sig'),re.M)
    ids=[names.index(g) for g in ration.GOODS]
    assert len(set(ids))==35 and max(ids)<100 and names[15]=='services'
    (root.parent/'goods.json').write_text(json.dumps(dict(zip(ration.GOODS,ids)),indent=2)+'\n','utf8')
    cash='debug_log = "ITFR [THIS.GetCountry.GetGoldReserves]"'
    # Two temporary offsets carry a command across the local game interface.
    # Only a verified acknowledgement may authorize a new hold.
    settle=refund+'''
set_variable = { name = itfr_open value = gold_reserves }
CASH
add_treasury = 0.12341
CASH
if = { limit = { has_variable = itfr_closing } add_treasury = 0.02379 }
else = { add_treasury = 0.02376 }
CASH
if = { limit = { gold_reserves > var:itfr_open }
    if = { limit = { has_variable = itfr_closing } add_treasury = -0.14720 }
    else = { add_treasury = -0.14717 }
    set_variable = { name = itfr_error value = 1 }
}
else = {
    set_variable = { name = itfr_paid value = { value = var:itfr_open subtract = gold_reserves min = 0 } }
}
'''.replace('CASH',cash)
    reserve=ration.bridge()+'''if = { limit = { var:itfr_pool > 0 }
    every_scope_state = {
        every_scope_pop = {
            limit = { total_size > 0 }
            debug_log = "ITFR [THIS.GetPop.GetExpenses] [THIS.GetPop.GetIncome] [THIS.GetPop.GetWealthProgression]"
        }
    }
    add_treasury = { value = var:itfr_pool multiply = -1 }
}
CASH'''.replace('CASH',cash)
    overlay('common/scripted_effects/'+link+'.txt',section('itfr_settle',settle)+section('itfr_reserve',reserve))
    def clear(s):return 'if = { limit = { has_variable = itfr_'+s+' } remove_variable = itfr_'+s+' }\n'
    def assign(k,v):return 'set_variable = { name = itfr_'+k+' value = '+str(v)+' }\n'
    reset=clear('active')+assign('pool',0)+assign('new',0)
    valid='is_player = yes has_law = '+LAW+' in_default = no itfr_link = yes'
    fx=ration.policy(section,prices)
    fx+=section('itfr_disable',clear('state')+clear('dirty')+'''if = {
    limit = { has_variable = itfr_active }
    set_variable = { name = itfr_closing value = 1 }
    itfr_settle = yes
    remove_variable = itfr_closing
    '''+reset+'}')
    fx+=section('itfr_round',clear('dirty')+'''itfr_init = yes
itfr_settle = yes
if = { limit = { has_variable = itfr_error }
    '''+reset+'''
}
else = {
    set_variable = { name = itfr_net value = net_total_income }
    set_variable = { name = itfr_ceiling value = { value = gold_reserves min = 0 multiply = 0.02 } }
    set_variable = { name = itfr_new value = { value = var:itfr_net min = 0 multiply = 0.50 max = var:itfr_ceiling } }
    set_variable = { name = itfr_limit value = { value = var:itfr_paid max = var:itfr_ceiling } }
    if = { limit = { var:itfr_new > var:itfr_limit } set_variable = { name = itfr_limit value = var:itfr_new } }
    change_variable = { name = itfr_limit multiply = 6 }
    set_variable = { name = itfr_pool value = { value = var:itfr_pool subtract = var:itfr_paid min = 0 add = var:itfr_new max = var:itfr_limit max = var:itfr_ceiling } }
    set_variable = { name = itfr_before value = gold_reserves }
    itfr_reserve = yes
    set_variable = { name = itfr_pool value = { value = var:itfr_before subtract = gold_reserves min = 0 max = var:itfr_pool } }
    set_variable = { name = itfr_after value = { value = var:itfr_net subtract = var:itfr_paid } }
    if = { limit = { NOT = { has_variable = itfr_scheduled } }
        set_variable = { name = itfr_scheduled value = 1 }
        trigger_event = { id = itf_receipts.1 days = 7 }
    }
}''')
    fx+=section('itfr_enable','itfd_stop = yes\nitfd_review = yes\n'+clear('error')+assign('pool',0)+assign('active',1)+'itfr_round = yes')
    fx+=section('itfr_enroll','itfr_init = yes\n'+ration.test('NOT = { has_journal_entry = je_itfr_receipts }','add_journal_entry = { type = je_itfr_receipts }\n'))
    write('scripted_effects',fx)
    out['events/itf_receipts.txt']='''namespace = itf_receipts
itf_receipts.1 = {
    type = country_event
    hidden = yes
    immediate = {
        if = { limit = { has_variable = itfr_scheduled } remove_variable = itfr_scheduled }
        if = { limit = { has_variable = itfr_active }
            if = { limit = { '''+valid+''' } itfr_round = yes }
            else = { itfr_disable = yes }
        }
    }
}
'''
    write('scripted_guis',ration.add_commands(section,valid))
    write('journal_entries',section('je_itfr_receipts','''icon = "gfx/itf/law_itf_services.dds"
group = je_group_internal_affairs
widget = {
    gui = "gui/journal_entry_widgets/itf_receipts.gui"
    name = "widget_je_itfr_receipts"
    container = "custom_widget_container"
}
is_shown_when_inactive = { has_law = '''+LAW+''' }
possible = { has_law = '''+LAW+''' }
activation_description = { always = yes }
can_deactivate = yes
weight = 101'''))
    label('je_itfr_receipts','全民基本服务 · 物资配给','Universal services · Rationing')
    label('je_itfr_receipts_reason','选择商品和财富上限。按州配给按符合范围的人口估算，补助随全州受抚养人口收入发放，范围外家庭也可能受益。单机逐笔抵扣按实际购买和收入缺口结算。无需全民基本分红。','Select goods and an inclusive wealth cap. State grants estimate eligible needs but reach all dependents in each state. Optional solo receipts target purchases and shortfalls. No dividend law needed.')
    label('je_itfr_receipts_status','两种模式互斥。启动会清空手动补贴。新增预算最多为正周结余的一半，受黄金储备 2% 限制。','Choose one mode. Starting clears manual grants. New funding is limited to half the surplus and 2% of reserves.')
    ration.widget(mod,label)
