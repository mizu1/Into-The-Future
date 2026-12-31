"""Legacy identities retained for saved games, plus the consumer price index."""
B='building_itf_material_board'
LAW='law_type:law_itf_services'
OLD={B:'basic','building_itfd_life':'life','building_itfd_comfort':'comfort',
     'building_itfd_reserve':'reserve','building_itfd_wear':'wear'}
CPI={'grain':.40,'fish':.15,'clothes':.20,'wood':.15,'furniture':.10}
LEGACY_GROUPS={
    'pmg_itf_board_dispatch':['pm_itf_board_closed', 'pm_itf_board_manual', 'pm_itf_board_mech', 'pm_itf_board_digital', 'pm_itf_board_sort', 'pm_itf_board_robot', 'pm_itf_board_auto'],
    'pmg_itf_board_orders':['pm_itf_board_idle', 'pm_itf_board_luxury_furniture_small', 'pm_itf_board_luxury_furniture_medium', 'pm_itf_board_luxury_furniture_bulk', 'pm_itf_board_luxury_clothes_small', 'pm_itf_board_luxury_clothes_medium', 'pm_itf_board_luxury_clothes_bulk', 'pm_itf_board_porcelain_small', 'pm_itf_board_porcelain_medium', 'pm_itf_board_porcelain_bulk', 'pm_itf_board_furniture_small', 'pm_itf_board_furniture_medium', 'pm_itf_board_furniture_bulk', 'pm_itf_board_tools_small', 'pm_itf_board_tools_medium', 'pm_itf_board_tools_bulk', 'pm_itf_board_steel_small', 'pm_itf_board_steel_medium', 'pm_itf_board_steel_bulk', 'pm_itf_board_clothes_small', 'pm_itf_board_grain_small'],
    'pmg_itfd_grain':['pm_itfd_idle_grain', 'pm_itfd_grain_5', 'pm_itfd_grain_4', 'pm_itfd_grain_3', 'pm_itfd_grain_2', 'pm_itfd_grain_1', 'pm_itfd_grain_0'],
    'pmg_itfd_clothes':['pm_itfd_idle_clothes', 'pm_itfd_clothes_5', 'pm_itfd_clothes_4', 'pm_itfd_clothes_3', 'pm_itfd_clothes_2', 'pm_itfd_clothes_1', 'pm_itfd_clothes_0'],
    'pmg_itfd_other':['pm_itfd_idle_other', 'pm_itfd_groceries_5', 'pm_itfd_groceries_4', 'pm_itfd_groceries_3', 'pm_itfd_groceries_2', 'pm_itfd_groceries_1', 'pm_itfd_groceries_0', 'pm_itfd_furniture_5', 'pm_itfd_furniture_4', 'pm_itfd_furniture_3', 'pm_itfd_furniture_2', 'pm_itfd_furniture_1', 'pm_itfd_furniture_0', 'pm_itfd_fish_5', 'pm_itfd_fish_4', 'pm_itfd_fish_3', 'pm_itfd_fish_2', 'pm_itfd_fish_1', 'pm_itfd_fish_0'],
    'pmg_itfd_steel':['pm_itfd_idle_steel', 'pm_itfd_use_steel', 'pm_itfd_draw_steel'],
    'pmg_itfd_tools':['pm_itfd_idle_tools', 'pm_itfd_use_tools', 'pm_itfd_draw_tools'],
    'pmg_itfd_line':['pm_itfd_line_0', 'pm_itfd_line_p15', 'pm_itfd_line_p35', 'pm_itfd_line_p55', 'pm_itfd_line_p75', 'pm_itfd_line_m5'],
    'pmg_itfd_order_wear':['pm_itfd_stop_wear', 'pm_itfd_run_wear'],
    'pmg_itfd_order_basic':['pm_itfd_stop_basic', 'pm_itfd_run_basic'],
    'pmg_itfd_order_life':['pm_itfd_stop_life', 'pm_itfd_run_life'],
    'pmg_itfd_order_services':['pm_itfd_stop_services', 'pm_itfd_run_services'],
    'pmg_itfd_order_comfort':['pm_itfd_stop_comfort', 'pm_itfd_run_comfort'],
    'pmg_itfd_order_reserve':['pm_itfd_stop_reserve', 'pm_itfd_run_reserve'],
}

def active(pm):
    return f'is_production_method_active = {{ building_type = {B} production_method = {pm} }}'
def selectable(pm):
    return f'OR = {{ {active(pm)} can_activate_production_method = {{ building_type = {B} production_method = {pm} }} }}'
def change(pm):
    args=f'{{ building_type = {B} production_method = {pm} }}'
    return f'if = {{ limit = {{ NOT = {{ {active(pm)} }} can_activate_production_method = {args} }} activate_production_method = {args} }}'
def generate(emit,section,label,zh,en,prices,art,designs):
    def put(folder,s):
        emit(folder,s,'zz_itf_board')
    label('bg_itf_material_board','经济核算','Economic statistics')
    zh['law_itf_services_desc']+=' 解锁「物资配给」日志，可选商品和财富上限。也可在「居民消费补贴」手动定额。两者互斥，均无需全民基本分红。'
    en['law_itf_services_desc']+=' Unlocks Rationing with a choice of goods and wealth limit, or manual Household subsidies. No dividend law required.'
    put('building_groups',section('bg_itf_material_board','parent_group = bg_government\neconomy_of_scale = no\ninfrastructure_usage_per_level = 0\nurbanization = 0'))
    icon='"gfx/itf/'+B+'.dds"'
    names=[]
    for building,key in OLD.items():
        label(building,'旧配给机构（已停用）','Former distribution office (retired)')
        label(building+'_desc','已改用居民消费补贴。','Replaced by Household subsidies.')
        names.append(section(building,'building_group = bg_itf_material_board\nicon = '+icon+
                '\ncity_type = city\nbackground = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_light_industry.dds"\nlevels_per_mesh = 50\nbuildable = no\npossible = { always = no }\nrequired_construction = construction_cost_very_low\nproduction_method_groups = { pmg_itfd_order_'+key+' }\nai_value = { value = 0 }'))
    put('buildings',''.join(names))
    pms=[]; groups=[]
    for group,methods in LEGACY_GROUPS.items():
        for key in [group]+methods: label(key,'已停用','Retired')
        pms.extend(section(key,'texture = '+icon) for key in methods)
        groups.append(section(group,'texture = '+icon+'\nproduction_methods = { '+' '.join(methods)+' }'))
    put('production_methods',''.join(pms))
    put('production_method_groups',''.join(groups))
    # Empty generated overrides replace incompatible files from earlier versions.
    for folder in ['decisions','modifier_type_definitions','scripted_triggers','scripted_effects','on_actions']:
        put(folder,'# Old procurement removed in 0.19.')
    emit('buildings','# Retired offices are kept in zz_itf_board.','zz_itf_legacy')
    put('script_values',section('itf_board_cpi','value = 1\n'+''.join(
        f'add = {{ value = market.mg:{k}.market_goods_pricier multiply = {v} }}\n' for k,v in CPI.items())))
