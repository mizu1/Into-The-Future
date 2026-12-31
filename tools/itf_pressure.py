"""National pressure, in country scope. No POP or building iteration here."""
def generate(emit,label):
    def put(folder,text):
        emit(folder,text,'zz_itf_pressure')
    put('on_actions','''
on_law_activated = { on_actions = { itfp_security_changed } }
itfp_security_changed = {
    trigger = { law_type = { is_same_law_group_as = law_type:law_itf_digital_surveillance } }
    effect = { owner = { itfp_disconnect = yes } }
}
''')
    put('static_modifiers','''
itfp_network = {
    icon = "gfx/itf/law_itf_digital_surveillance.dds"
    political_movement_radicalism_add = -0.04
    political_movement_activism_growth_mult = -0.06
    country_revolution_progress_mult = -0.04
    country_bureaucracy_mult = -0.01
}
itfp_disruption = {
    icon = "gfx/itf/building_itf_material_board.dds"
    building_throughput_add = -0.12
}
itfp_endorse = {
    icon = "gfx/itf/building_itf_material_board.dds"
    interest_group_approval_add = 2
}
itfp_disagree = {
    icon = "gfx/itf/building_itf_material_board.dds"
    interest_group_approval_add = -2
}
''')
    label('itfp_network','数字监控联网运行','Networked surveillance')
    label('itfp_disruption','社会冲突干扰生产','Production disrupted by social conflict')
    label('itfp_endorse','工业家认可危机应对','Industrialists endorse crisis policy')
    label('itfp_disagree','工业家质疑危机应对','Industrialists contest crisis policy')
    put('script_values','''
itfp_level = {
    value = 0
    if = {
        limit = { has_law = law_type:law_itf_digital_surveillance }
''' + ''.join('        '+('if' if i==5 else 'else_if')+' = { limit = { institution_investment_level = { institution = institution_home_affairs value >= '+str(i)+' } } value = '+str(i)+' }\n' for i in range(5,0,-1))+'''
    }
}
itfp_online = {
    value = var:itfp_level
    max = { value = var:itfp_power divide = 10 divide = var:itfp_millions }
    # Piecewise linear capacity. Each successively richer service needs more compute.
    max = {
        value = var:itfp_density divide = 0.02 max = 1
        add = { value = var:itfp_density subtract = 0.02 divide = 0.08 min = 0 max = 1 }
        add = { value = var:itfp_density subtract = 0.10 divide = 0.40 min = 0 max = 1 }
        add = { value = var:itfp_density subtract = 0.50 divide = 1.50 min = 0 max = 1 }
        add = { value = var:itfp_density subtract = 2 divide = 3 min = 0 max = 1 }
    }
    if = { limit = { net_total_income < 0 scaled_debt > 0.75 } multiply = 0.5 }
    min = 0
}
itfp_dissatisfaction = {
    value = var:itfp_unemployment
    multiply = 0.30
    add = { value = var:itfp_radical_share multiply = 0.25 }
    add = { value = var:itfp_shortfall multiply = 0.25 }
    add = { value = var:itfp_prices multiply = 0.20 }
    min = 0 max = 100
}
itfp_mobilization = {
    value = 70
    add = { value = var:itfp_unemployment multiply = 0.20 }
    subtract = { value = var:itfp_level multiply = 6 }
    subtract = { value = var:itfp_connected multiply = 4 }
    min = 0 max = 100
}
itfp_latent_next = {
    value = var:itfp_latent
    multiply = 0.97
    add = { value = var:itfp_d multiply = var:itfp_strength multiply = 0.04 }
    subtract = { value = var:itfp_service multiply = 0.03 }
    min = 0 max = 100
}
''')
    put('scripted_effects','''
itfp_disconnect = {
    if = { limit = { has_modifier = itfp_network } remove_modifier = itfp_network }
    if = { limit = { has_variable = itfp_connected } set_variable = { name = itfp_connected value = 0 } }
}
itfp_quarter = {
    if = { limit = { NOT = { has_variable = itfp_latent } }
        set_variable = { name = itfp_latent value = 0 }
        set_variable = { name = itfp_review value = 0 }
    }
    set_variable = { name = itfp_level value = itfp_level }
    set_variable = { name = itfp_millions value = { value = total_population divide = 1000000 min = 0.1 } }
    set_variable = { name = itfp_workers value = 0 }
    set_variable = { name = itfp_served value = 0 }
    set_variable = { name = itfp_power value = 0 }
    set_variable = { name = itfp_compute value = 0 }
    every_scope_state = {
        set_local_variable = { name = itfp_count value = { value = state_unemployment_rate multiply = state_population } }
        owner = { change_variable = { name = itfp_workers add = local_var:itfp_count } }
        if = { limit = { has_variable = itfd_relief has_modifier = itfd_benefit owner = { has_law = law_type:law_itf_services } }
            set_local_variable = { name = itfp_given value = { value = var:itfd_relief divide = 100 multiply = state_population } }
            owner = { change_variable = { name = itfp_served add = local_var:itfp_given } }
        }
        if = { limit = { owner = { var:itfp_level > 0 } exists = sg:electricity }
            set_local_variable = { name = itfp_grid value = itf_firm_power }
            owner = { change_variable = { name = itfp_power add = local_var:itfp_grid } }
            if = { limit = { exists = sg:itf_compute sg:itf_compute = { state_goods_production > 0 } }
                set_local_variable = { name = itfp_cpu value = itf_deliverable }
                owner = { change_variable = { name = itfp_compute add = local_var:itfp_cpu } }
            }
        }
    }
    set_variable = { name = itfp_unemployment value = { value = var:itfp_workers divide = total_population multiply = 250 min = 0 max = 100 } }
    set_variable = { name = itfp_service value = { value = var:itfp_served divide = total_population multiply = 100 min = 0 max = 100 } }
    set_variable = { name = itfp_radical_share value = { value = radical_fraction multiply = 100 min = 0 max = 100 } }
    set_variable = { name = itfp_shortfall value = { value = 15 subtract = average_sol multiply = 10 min = 0 max = 100 } }
    set_variable = { name = itfp_prices value = { value = itf_board_cpi subtract = 1 multiply = 200 min = 0 max = 100 } }
    set_variable = { name = itfp_d value = itfp_dissatisfaction }
    if = { limit = { has_modifier = itfp_network } remove_modifier = itfp_network }
    set_variable = { name = itfp_density value = { value = var:itfp_compute divide = var:itfp_millions } }
    set_variable = { name = itfp_connected value = itfp_online }
    if = { limit = { var:itfp_connected > 0 }
        add_modifier = { name = itfp_network multiplier = var:itfp_connected days = 100 }
    }
    set_variable = { name = itfp_strength value = { value = var:itfp_level multiply = 0.12 add = { value = var:itfp_connected multiply = 0.08 } max = 1 } }
    set_variable = { name = itfp_m value = itfp_mobilization }
    set_variable = { name = itfp_visible value = { value = var:itfp_d multiply = var:itfp_m divide = 100 } }
    set_variable = { name = itfp_latent value = itfp_latent_next }
    if = { limit = { has_modifier = itfp_disruption } remove_modifier = itfp_disruption }
    if = { limit = { has_variable = itfp_half }
        remove_variable = itfp_half
        set_variable = { name = itfp_review value = { value = var:itfp_visible add = { value = var:itfp_latent multiply = var:itfp_m divide = 100 } max = 100 } }
        if = { limit = { var:itfp_review >= 45 }
            add_modifier = { name = itfp_disruption days = 100 }
        }
    }
    else = { set_variable = itfp_half }
    itfp_industrialists = yes
    # Pre-0.16 saves lack the journal database entry seeded at initial game creation.
    if = { limit = { is_player = yes NOT = { has_journal_entry = je_itfp_pressure } }
        add_journal_entry = { type = je_itfp_pressure }
    }
}
itfp_industrialists = {
    set_variable = { name = itfp_demand_score value = {
        value = var:itfp_unemployment multiply = 0.5
        add = { value = var:itfp_shortfall multiply = 0.3 }
        add = { value = var:itfp_prices multiply = 0.2 }
        subtract = { value = scaled_debt multiply = 20 } min = 0
    } }
    set_variable = { name = itfp_order_score value = {
        value = var:itfp_radical_share multiply = 0.6
        add = { value = var:itfp_latent multiply = 0.4 }
    } }
    set_variable = { name = itfp_preference value = 0 }
    if = { limit = { var:itfp_d >= 25 exists = ig:ig_industrialists }
        if = { limit = { var:itfp_demand_score >= var:itfp_order_score }
            set_variable = { name = itfp_preference value = -1 }
            if = { limit = { OR = { var:itfp_service >= 10 has_law = law_type:law_itf_income_support } }
                set_variable = { name = itfp_preference value = 1 }
            }
        }
        else = {
            set_variable = { name = itfp_preference value = -1 }
            if = { limit = { var:itfp_strength >= 0.4 }
                set_variable = { name = itfp_preference value = 1 }
            }
        }
    }
    if = { limit = { exists = ig:ig_industrialists }
        ig:ig_industrialists = {
            if = { limit = { has_modifier = itfp_endorse } remove_modifier = itfp_endorse }
            if = { limit = { has_modifier = itfp_disagree } remove_modifier = itfp_disagree }
        }
        if = { limit = { var:itfp_preference > 0 }
            ig:ig_industrialists = { add_modifier = { name = itfp_endorse days = 100 } }
        }
        else_if = { limit = { var:itfp_preference < 0 }
            ig:ig_industrialists = { add_modifier = { name = itfp_disagree days = 100 } }
        }
    }
}
''')
    put('journal_entries','''
je_itfp_pressure = {
    icon = "gfx/itf/law_itf_digital_surveillance.dds"
    group = je_group_internal_affairs
    is_shown_when_inactive = { has_variable = itfp_d }
    possible = { has_variable = itfp_d }
    activation_description = { always = yes }
    can_deactivate = yes
    weight = 80
}
''')
    label('je_itfp_pressure','自动化与社会压力季报','Automation and social pressure')
    def panel(lines):
        import re
        return '\n'.join(re.sub(r'@(\w+)',r"[JournalEntry.GetCountry.MakeScope.Var('itfp_\1').GetValue|1]",line).replace("itfp_density').GetValue|1", "itfp_density').GetValue|3") for line in lines)
    label('je_itfp_pressure_status','每季度更新。危机达到 45 点后，下一季度建筑吞吐量降低 12%。','Updated quarterly. A review score of 45 reduces throughput by 12% for one quarter.')
    label('je_itfp_pressure_reason',panel([
        '社会不满 @d　动员能力 @m　公开压力 @visible',
        '积压压力 @latent　最近半年复核 @review（首次复核前为零）',
        '不满来源（0 至 100 分）',
        '失业压力 @unemployment × 30%　激进派占比 @radical_share% × 25%',
        '生活水平缺口 @shortfall × 25%　物价压力 @prices × 20%',
        '失业压力按失业人口占总人口的比例放大 2.5 倍。基本消费补贴覆盖约 @service%。',
        '数字监控 @level 级，联网加成 @connected 级。每百万人有效算力 @density，五档需求依次为 0.02、0.1、0.5、2、5。撤法或断供后，积压压力可能显现。',
        '每半年复核（不满＋积压）× 动员能力 ÷ 100，达到 45 则下一季度建筑吞吐量降低 12%。',
        '工业家关注内需 @demand_score 与秩序 @order_score 中较高的一项。不满达到 25 时，政策契合或背离影响其认可度 ±2。'
    ]),panel([
        'Discontent @d   Mobilization @m   Visible pressure @visible',
        'Latent pressure @latent   Last half-year review @review (initially zero)',
        'Sources of discontent (0–100)',
        'Joblessness @unemployment × 30%   Radical share @radical_share% × 25%',
        'Living standard gap @shortfall × 25%   Prices @prices × 20%',
        'Joblessness uses 2.5 times the out-of-work share of total population. Essential spending covered @service%.',
        'Surveillance @level   Network @connected. Compute per million @density. Thresholds 0.02, 0.1, 0.5, 2 and 5.',
        'Every two quarters, (discontent + latent pressure) × mobilization / 100 at or above 45 reduces throughput by 12% for one quarter.',
        'Industrialists prioritize the higher score, demand @demand_score or order @order_score. At 25 discontent, alignment affects approval by ±2.'
    ]))
