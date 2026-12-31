"""Structural and policy regression tests for universal-services rationing."""
import json
from pathlib import Path
import re
from itf_distribution import GOODS
from itf_rations import DEFAULT

def check(root):
    def read(p):
        return (root/p).read_text('utf-8-sig')
    def blocks(p):
        return dict(re.findall(r'^(\w+) = \{(.*?)^\}',read(p),re.M|re.S))
    sg=blocks('common/scripted_guis/zz_itf_receipts.txt')
    fx=blocks('common/scripted_effects/zz_itf_receipts.txt')
    ui=read('gui/journal_entry_widgets/itf_receipts.gui')
    je=read('common/journal_entries/zz_itf_receipts.txt')
    weekly=read('events/itf_receipts.txt')
    state=read('common/scripted_effects/zz_itf_distribution.txt')
    manual=read('common/scripted_guis/zz_itf_distribution.txt')
    bridge=read('tools/receipt/link/common/scripted_effects/zz_itf_receipt_link.txt')
    catalog=json.loads(read('tools/receipt/goods.json'))
    assert list(catalog)==list(GOODS) and len(catalog)==len(set(catalog.values()))==35
    assert len(DEFAULT)==16
    for code in (sg['itfr_start'],sg['itfr_state_start'],weekly,je):
        assert 'has_law = law_type:law_itf_services' in code
        assert 'law_itf_dividend' not in code
    assert 'itfr_link = yes' in sg['itfr_start'] and 'itfr_link' not in sg['itfr_state_start']
    assert 'wealth <= state.owner.var:itfr_cap' in state
    assert 'itfr_state_budget = yes' in state and 'multiply = owner.var:itfr_share' in state
    assert 'NOR = { has_variable = itfr_active has_variable = itfr_state }' in manual
    assert 'itfr_disable = yes' in state and 'remove_variable = itfr_state' in fx['itfr_disable']
    for key in ('m1','m5','p1','p5'):
        assert 'min = 1 max = 99' in sg['itfr_'+key]
    ids=set(re.findall(r"GetScriptedGui\('([^']+)'\)",ui))
    assert not ids-set(sg),ids-set(sg)
    assert {key for key in sg if 'effect = {' in sg[key]} == set(re.findall(r"GetScriptedGui\('([^']+)'\)\.Execute",ui))
    assert 'has_technology_researched = itf_digital_state' in sg['itfr_toggle_services']
    assert 'has_technology_researched = itf_digital_state' in bridge
    for i,g in enumerate(catalog):
        name='itfr_pick_'+g
        for mode,bit in [(fx['itfr_defaults'],int(g in DEFAULT)),(sg['itfr_none'],0),(sg['itfr_all'],1)]:
            assert f'name = {name} value = {bit} ' in mode
        assert 'itfr_toggle_'+g in ids and 'itfr_has_'+g in ids
        assert 'var:'+name+' > 0' in fx['itfr_state_rates']
        assert f'name = itfd_rate_{g} value = var:itfd_draft_{g}' in fx['itfr_state_rates']
        assert re.search('var:'+name+r' > 0[^}]*\}\s*change_variable = \{ name = itfr_word add = '+
                         re.escape('%.5f'%((1<<(i%18))/100000)),bridge)
    assert bridge.count('add_treasury = var:itfr_word')==3
    assert bridge.count('value = var:itfr_word multiply = -1')==3
    for language in ('simp_chinese','english'):
        loc=read(f'localization/{language}/itf_l_{language}.yml')
        for key in set(re.findall(r'\bitfr_ui_\w+',ui)):
            assert '\n '+key+':'in loc,key
    print('Verified 35 ration choices, inclusive 1-99 cap, service law, two settlement modes and localization.')

if __name__=='__main__':
    check(Path(__file__).resolve().parents[1])
