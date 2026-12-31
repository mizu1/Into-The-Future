"""Opt-in household receipts. The ordinary mod never touches a game executable."""
from itf_board import LAW
import json

def generate(emit,section,label,mod,out):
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
    overlay('.metadata/metadata.json',json.dumps(dict(name="ITF Receipts (local single player)",id='itf_local_receipts',version='1.0',short_description='Optional local single-player receipt settlement',supported_game_version='1.15.*',tags=[],relationships=[],game_custom_data={'multiplayer_synchronized':True}),indent=2),'utf-8')
    overlay('common/scripted_triggers/'+link+'.txt','itfr_link = { always = yes }\n')
    cash='debug_log = "ITFR [THIS.GetCountry.GetGoldReserves]"'
    # Two temporary offsets carry a command across the local game interface.
    # Only a verified acknowledgement may authorize a new hold.
    settle=refund+'''
set_variable = { name = itfr_open value = gold_reserves }
CASH
add_treasury = 0.12341
CASH
if = { limit = { has_variable = itfr_closing } add_treasury = 0.02379 }
else_if = { limit = { has_technology_researched = itf_digital_state } add_treasury = 0.02375 }
else = { add_treasury = 0.02373 }
CASH
if = { limit = { gold_reserves > var:itfr_open }
    if = { limit = { has_variable = itfr_closing } add_treasury = -0.14720 }
    else_if = { limit = { has_technology_researched = itf_digital_state } add_treasury = -0.14716 }
    else = { add_treasury = -0.14714 }
    set_variable = { name = itfr_error value = 1 }
}
else = {
    set_variable = { name = itfr_paid value = { value = var:itfr_open subtract = gold_reserves min = 0 } }
}
'''.replace('CASH',cash)
    reserve='''if = { limit = { var:itfr_pool > 0 }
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
    fx=section('itfr_disable','''if = {
    limit = { has_variable = itfr_active }
    set_variable = { name = itfr_closing value = 1 }
    itfr_settle = yes
    remove_variable = itfr_closing
    '''+reset+'}')
    fx+=section('itfr_round','''itfr_settle = yes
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
    fx+=section('itfr_enroll',''.join('if = { limit = { NOT = { has_variable = itfr_'+k+' } } '+assign(k,0)+'}\n'for k in ['pool','paid','net','new','after'])+'''if = { limit = { NOT = { has_journal_entry = je_itfr_receipts } }
    add_journal_entry = { type = je_itfr_receipts }
}''')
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
    sg=''
    for key,test,effect in [('start',valid+' gold_reserves > 0 NOT = { has_variable = itfr_active }','itfr_enable = yes'),('stop','is_player = yes has_variable = itfr_active','itfr_disable = yes'),('linked','itfr_link = yes',''),('running','has_variable = itfr_active',''),('fault','has_variable = itfr_error','')]:
        sg+=section('itfr_'+key,'scope = country\nis_valid = { '+test+' }'+('\neffect = { '+effect+' }'if effect else ''))
    write('scripted_guis',sg)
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
    label('je_itfr_receipts','刚需消费抵扣','Essential purchases')
    label('je_itfr_receipts_reason','优先帮助失业、低财富家庭。按购买缺口抵扣食品、衣物、供暖等刚需，财富达到 15 档后只保底。服务需要电子政务。开启会清空手动补贴。','Offsets essentials for low-wealth households, with priority for unemployment. Maintenance only at wealth 15. Services require digital government. Starting clears manual grants.')
    label('je_itfr_receipts_status','每七天结算。正结余的一半续入预算，预留总额最多占可用黄金的 2%。国库已扣预留，停发退余款。','Weekly. Half the positive balance funds a hold up to 2% of available reserves. Stopping returns unused funds.')
    gui='''flowcontainer = {
    name = "widget_je_itfr_receipts"
    direction = vertical
    widget = {
        size = { 498 340 }
'''
    scope='(GuiScope.SetRoot(GetPlayer.MakeScope).End)'
    def call(name,fn='IsValid'):return "GetScriptedGui('itfr_"+name+"')."+fn+scope
    def row(y,k,cn,en,when='',val=''):
        label('itfr_ui_'+k,cn,en)
        return 'text_single = { using = Font_Size_Small position = { 5 '+str(y)+' } size = { 488 27 } '+('visible = "['+when+']" ' if when else '')+'raw_text = "[Localize(\'itfr_ui_'+k+'\')]'+('    £[JournalEntry.GetCountry.MakeScope.Var(\'itfr_'+val+'\').GetValue|2]"' if val else '"')+' }\n'
    gui+=row(0,'off','未加载单机组件，普通启动可用手动补贴。','Local helper absent. Use manual grants.','Not('+call('linked')+')')
    gui+=row(0,'on','单机组件已加载。启动需有黄金且未违约。','Local mode. Requires reserves and no default.',call('linked'))
    gui+=row(30,'active','抵扣中 · 预算用尽时暂停，下一周复核。','Active. Reviewed weekly, subject to funding.',call('running'))
    gui+=row(30,'inactive','未开启 · 开启后将清空手动补贴方案。','Off. Starting clears manual grant settings.','And(Not('+call('running')+'),Not('+call('fault')+'))')
    gui+=row(30,'fault','结算未响应，已停止。请重启单机组件。','Settlement unavailable. Restart local mode.',call('fault'))
    for i,(k,cn,en) in enumerate([('net','结算时普通周结余','Ordinary weekly balance'),('paid','上期实际抵扣','Last actual discount'),('after','减去上期抵扣后的周结余','Balance after last discount'),('new','本期新增预算上限','New weekly allocation limit'),('pool','本期已预留（含结转）','Held incl. carry-over')]):
        gui+=row(72+i*31,k,cn,en,val=k)
    gui+=row(234,'help','预扣后按实付结算，保留居民订单和当地市场价格。','Hold prepaid. No second charge or price override.')
    gui+=row(262,'note','游戏顶部周结余未扣抵扣，手动补贴在另一页。','Subtract actual discounts from weekly balance.')
    for x,key,cn,en in [(5,'start','开启刚需抵扣','Start discounts'),(254,'stop','停止并退回余款','Stop and refund')]:
        label('itfr_ui_'+key,cn,en)
        gui+='button_standard = { position = { '+str(x)+' 300 } size = { 235 38 } text = "itfr_ui_'+key+'" enabled = "['+call(key)+']" onclick = "['+call(key,'Execute')+']" }\n'
    (mod/'gui/journal_entry_widgets/itf_receipts.gui').write_text(gui+'    }\n}\n',encoding='utf-8-sig')

