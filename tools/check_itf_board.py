"""Regression checks for the 1.15 household subsidy journal."""
import os, re, csv
from pathlib import Path
from itf_distribution import GOODS, PAGES
from itf_board import OLD
ROOT=Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT/path).read_text('utf-8-sig')

def main():
    def data(folder,n='distribution'):
        return read('common/'+folder+'/zz_itf_'+n+'.txt')
    sgui=data('scripted_guis')
    fx=data('scripted_effects')
    val=data('script_values')
    gui=read('gui/journal_entry_widgets/itf_distribution.gui')
    actions=set(re.findall(r"GetScriptedGui\('(\w+)'\)\.Execute",gui))
    assert len(actions)==len(GOODS)*4+len(PAGES)+4
    assert actions==set(re.findall(r"GetScriptedGui\('(\w+)'\)\.IsValid",gui))-{'itfd_ui_page_'+str(i+1) for i in range(len(PAGES))}
    assert len(actions)==gui.count('onclick =')
    assert all(r'\n' not in text for text in [fx,sgui,gui,val])
    for name in actions:
        assert sgui.count('\n'+name+' = {')+int(sgui.startswith(name+' = {'))==1,name
    assert 'itfd_apply = yes' in sgui and 'itfd_undo = yes' in sgui
    assert 'add_treasury' not in sgui and 'itfd_backing' not in sgui
    assert 'country_expenses_add = 1' in data('static_modifiers')
    assert 'state_dependent_wage_add = 1' in data('static_modifiers')
    assert 'state_welfare_payments_mult' not in data('static_modifiers')
    assert 'country_expenses_add' not in fx
    assert not (ROOT/'common/buy_packages/00_buy_packages.txt').exists()
    assert 'popneed_' not in data('pop_needs') and 'cost =' not in data('goods')
    assert 'goods_input_' not in data('production_methods','board')
    assert 'goods_output_' not in data('production_methods','board')
    assert 'create_building' not in fx and 'itfd_order_groceries' not in fx
    assert 'itfd_detach = yes' in data('on_actions') and 'on_country_default' in data('on_actions')
    for b in OLD:
        body=data('buildings','board').split(b+' = {',1)[1].split('\n}',1)[0]
        assert 'buildable = no' in body and 'possible = { always = no }' in body
        assert 'deactivate_building = { building = '+b+' }' in fx
    assert 'has_law = law_type:law_itf_services' in data('journal_entries')
    assert 'has_building' not in data('journal_entries')
    assert 'itfd_census = yes' in fx and 'dependents multiply = 0.5' in fx
    assert 'var:itfd_deps min = 1' in fx and 'modifier:state_dependent_wage_mult' in fx
    assert 'modifier:state_dependent_wage_mult > -1' in fx
    assert 'itfd_units_services' in fx
    assert 'has_technology_researched = itf_digital_state' in sgui.split('itfd_ui_services_p5 = {')[1].split('\n}')[0]
    for g in GOODS:
        for step in ['p1','m1','p5','m5']:
            k='itfd_ui_'+g+'_'+step
            assert k in actions
            edit=sgui.split(k+' = {',1)[1].split('\n}',1)[0]
            assert 'itfd_price_'+g+' = yes' in edit and 'itfd_apply' not in edit
        for mode,rate in [('due','rate'),('proposed','draft')]:
            assert 'itfd_'+mode+'_'+g+' = {' in val
            assert f'owner.var:itfd_{rate}_{g} max = var:itfd_price_{g} min = 0 multiply = var:itfd_qty_{g}' in val
        assert f'name = itfd_rate_{g} value = var:itfd_draft_{g}' in fx
    assert set(re.findall(r"Var\('(itfd_\w+)'\)",gui))<=set(re.findall(r'name = (itfd_\w+)',fx))
    for loc in (ROOT/'localization').glob('*/itf_l_*.yml'):
        names=set(re.findall(r"Localize\('(itfd_\w+)'\)",gui))|set(re.findall(r'text = "(itfd_\w+)"',gui))
        text=loc.read_text('utf-8-sig')
        assert all(' '+key+':' in text for key in names)
    game=Path(os.environ.get('VIC3_GAME','E:/Steam/steamapps/common/Victoria 3/game'))
    orig=(game/'common/buy_packages/00_buy_packages.txt').read_text('utf-8-sig')
    tree=fx.split('itfd_census = {',1)[1].split('\n}',1)[0]
    tokens=re.findall(r'wealth < (\d+)|state = \{\s+((?:change_variable = \{ name = itfd_need_\w+ add = \{ value = local_var:itfd_people multiply = \d+ \} \}\s*)+)',tree)
    def build():
        boundary,leaf=tokens.pop(0)
        if leaf:
            weights=dict(re.findall(r'itfd_need_(\w+).*?multiply = (\d+)',leaf))
            return lambda w:weights
        left,right=build(),build()
        return lambda w:left(w) if w<int(boundary) else right(w)
    lookup=build()
    assert not tokens
    for i in range(1,100):
        body=orig.split('wealth_'+str(i)+' = {',1)[1].split('\n}',1)[0]
        expect={k:v for k,v in re.findall(r'popneed_(\w+)\s*=\s*(\d+)',body) if int(v)}
        assert lookup(i)==expect,i
    with (ROOT/'docs/消费补贴商品表.csv').open(encoding='utf-8-sig') as f:
        assert {r['键'] for r in csv.DictReader(f)}==set(GOODS)
    print('Verified 99 wealth baskets,',len(GOODS),'household goods and',len(actions),'journal actions.')

if __name__=='__main__':main()

