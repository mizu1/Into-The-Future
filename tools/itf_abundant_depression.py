"""The Abundance Depression: national conditions, two movements and social response."""

EVENT_TITLE_ZH = '丰裕的大萧条'
EVENT_TITLE_EN = 'The Abundance Depression'
EVENT_DESC_ZH = (
    '工厂的生产能力达到了历史最高水平，仓库中堆满了无人购买的商品，自动化生产设施仍在以极低的成本制造着更多产品。\n\n'
    '然而，随着大量劳动者被机器取代，越来越少的人能够通过劳动获得收入。商品价格不断下降，却依然有大量人口无法负担维持生活所需的开支。\n\n'
    '企业试图通过进一步削减成本来维持利润，而这又意味着更多的自动化与更少的就业岗位。投资者拥有建造更多生产设施的能力，却找不到值得投资的市场。\n\n'
    '经济学家们面对着一个荒诞的现实：社会已经具备了满足绝大多数人生活需求的生产能力，却因为缺乏具有支付能力的消费者而陷入了经济萧条。\n\n'
    '人类第一次如此接近消除物质匮乏，却仍然被匮乏时代的分配制度所束缚。'
)
EVENT_DESC_EN = (
    'Industrial capacity has reached an all-time high. Warehouses are full of unsold goods, while automated facilities keep producing more at extremely low cost.\n\n'
    'Yet as machines replace workers, fewer people can earn an income through labor. Prices keep falling, but many still cannot afford the necessities of life.\n\n'
    'Firms try to protect profits by cutting costs further, which means more automation and fewer jobs. Investors have the capacity to build still more production facilities, but find no market worth investing in.\n\n'
    'Economists face an absurd reality. Society already has the capacity to meet the living needs of the vast majority, yet it has sunk into depression for lack of consumers with purchasing power.\n\n'
    'For the first time, humanity is close to eliminating material scarcity, but remains bound by the distribution system of an age of scarcity.'
)


def generate(emit, section, one, label, out):
    out['events/itf_abundant_depression.txt'] = '''namespace = itf_abundant_depression

itf_abundant_depression.1 = {
	type = country_event
	placement = ROOT
	title = itf_abundant_depression.1.t
	desc = itf_abundant_depression.1.d
	duration = 3
	event_image = { video = "asia_politician_parliament_motion" }
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	trigger = {
		has_variable = itf_abundant_depression_active
	}

	option = {
		name = itf_abundant_depression.1.a
		trigger = {
			has_technology_researched = itf_post_work
			has_technology_researched = itf_social_dividend
			OR = {
				NOT = { has_law_or_variant = law_type:law_itf_income_support }
				NOT = { has_law_or_variant = law_type:law_itf_dividend }
			}
		}
		custom_tooltip = itf_abundant_depression.1.a_tt
		hidden_effect = {
			set_variable = itf_abundant_depression_income_movement_unlocked
			if = {
				limit = {
					NOT = {
						any_political_movement = {
							is_political_movement_type = movement_itf_basic_income
						}
					}
				}
				create_political_movement = { type = movement_itf_basic_income }
			}
		}
		ai_chance = { base = 30 }
	}
	option = {
		name = itf_abundant_depression.1.b
		default_option = yes
		custom_tooltip = itf_abundant_depression.1.b_tt
		ai_chance = { base = 40 }
	}
	option = {
		name = itf_abundant_depression.1.c
		trigger = {
			has_technology_researched = itf_welfare_state
			has_technology_researched = itf_rights
			has_technology_researched = itf_social_dividend
			OR = {
				NOT = { has_law_or_variant = law_type:law_itf_services }
				NOT = { has_law_or_variant = law_type:law_itf_dividend }
			}
		}
		custom_tooltip = itf_abundant_depression.1.c_tt
		hidden_effect = {
			set_variable = itf_abundant_depression_services_movement_unlocked
			if = {
				limit = {
					NOT = {
						any_political_movement = {
							is_political_movement_type = movement_itf_basic_services
						}
					}
				}
				create_political_movement = { type = movement_itf_basic_services }
			}
		}
		ai_chance = { base = 30 }
	}
}
'''

    emit('script_values', '''# In 1.15.3 state_unemployment_rate counts non-workers in the denominator.
# Count each pop's workforce once per calculation, never once per branch.
itf_abundant_depression_workforce = {
	value = 0
	every_scope_pop = { add = workforce }
	min = 1
}

itf_abundant_depression_unemployment_rate = {
	value = 0
	every_scope_state = {
		add = {
			value = state_unemployment_rate
			multiply = state_population
		}
	}
	divide = itf_abundant_depression_workforce
	max = 1
}

itf_abundant_depression_construction_per_million = {
	value = modifier:country_construction_add
	multiply = 1000000
	if = {
		limit = { total_population > 0 }
		divide = total_population
	}
}

itf_abundant_depression_lower_strata_population = {
	value = 0
	every_scope_pop = {
		limit = { strata = lower }
		add = total_size
	}
	min = 1
}

itf_abundant_depression_lower_strata_sol_sum = {
	value = 0
	every_scope_pop = {
		limit = { strata = lower }
		add = {
			value = standard_of_living
			multiply = total_size
		}
	}
}

itf_abundant_depression_lower_strata_sol = {
	value = itf_abundant_depression_lower_strata_sol_sum
	divide = itf_abundant_depression_lower_strata_population
}

itf_abundant_depression_lower_sol_drop_floor = {
	value = var:itf_abundant_depression_prev_lower_sol
	multiply = 0.85
}
''', 'zz_itf_abundant_depression')

    emit('scripted_triggers', '''itf_abundant_depression_initial_conditions = {
	has_technology_researched = itf_agi
	itf_abundant_depression_unemployment_rate > 0.30
	itf_abundant_depression_construction_per_million > 30
	OR = {
		AND = {
			any_scope_pop = { strata = lower }
			itf_abundant_depression_lower_strata_sol < 15
		}
		AND = {
			any_scope_pop = { strata = lower }
			has_variable = itf_abundant_depression_prev_lower_sol
			var:itf_abundant_depression_prev_lower_sol > 0
			itf_abundant_depression_lower_strata_sol <= itf_abundant_depression_lower_sol_drop_floor
		}
	}
}
''', 'zz_itf_abundant_depression')

    emit('scripted_effects', '''itf_abundant_depression_onset_check = {
	if = {
		limit = { NOT = { has_variable = itf_abundant_depression_count } }
		set_variable = { name = itf_abundant_depression_count value = 0 }
	}
	if = {
		limit = { NOT = { has_variable = itf_abundant_depression_prev_lower_sol } }
		set_variable = { name = itf_abundant_depression_prev_lower_sol value = itf_abundant_depression_lower_strata_sol }
	}
	if = {
		limit = { NOT = { has_variable = itf_abundant_depression_baseline_clock } }
		set_variable = { name = itf_abundant_depression_baseline_clock value = 0 }
	}
	if = {
		limit = { itf_abundant_depression_initial_conditions = yes }
		change_variable = { name = itf_abundant_depression_count add = 3 }
	}
	else = {
		set_variable = { name = itf_abundant_depression_count value = 0 }
	}
	if = {
		limit = { var:itf_abundant_depression_count >= 6 }
		set_variable = itf_abundant_depression_seen
		set_variable = itf_abundant_depression_active
		set_variable = { name = itf_abundant_depression_recovery_unemployment value = 0 }
		set_variable = { name = itf_abundant_depression_recovery_sol value = 0 }
		set_variable = { name = itf_abundant_depression_recovery_construction value = 0 }
		set_variable = { name = itf_abundant_depression_count value = 0 }
		trigger_event = { id = itf_abundant_depression.1 days = 1 }
	}
	else = {
		change_variable = { name = itf_abundant_depression_baseline_clock add = 3 }
		if = {
			limit = { var:itf_abundant_depression_baseline_clock >= 12 }
			set_variable = { name = itf_abundant_depression_prev_lower_sol value = itf_abundant_depression_lower_strata_sol }
			set_variable = { name = itf_abundant_depression_baseline_clock value = 0 }
		}
	}
}

itf_abundant_depression_recovery_check = {
	if = {
		limit = { itf_abundant_depression_unemployment_rate < 0.15 }
		change_variable = { name = itf_abundant_depression_recovery_unemployment add = 3 }
	}
	else = {
		set_variable = { name = itf_abundant_depression_recovery_unemployment value = 0 }
	}
	if = {
		limit = { itf_abundant_depression_lower_strata_sol > 20 }
		change_variable = { name = itf_abundant_depression_recovery_sol add = 3 }
	}
	else = {
		set_variable = { name = itf_abundant_depression_recovery_sol value = 0 }
	}
	if = {
		limit = { itf_abundant_depression_construction_per_million < 30 }
		change_variable = { name = itf_abundant_depression_recovery_construction add = 3 }
	}
	else = {
		set_variable = { name = itf_abundant_depression_recovery_construction value = 0 }
	}
	if = {
		limit = {
			OR = {
				var:itf_abundant_depression_recovery_unemployment >= 12
				var:itf_abundant_depression_recovery_sol >= 12
				var:itf_abundant_depression_recovery_construction >= 12
			}
		}
		itf_abundant_depression_end = yes
	}
}

itf_abundant_depression_end = {
	if = {
		limit = { var:itf_abundant_depression_recovery_construction >= 12 }
		set_variable = itf_abundant_depression_ordinary_crisis
	}
	remove_variable = itf_abundant_depression_active
	remove_variable = itf_abundant_depression_count
	remove_variable = itf_abundant_depression_baseline_clock
	remove_variable = itf_abundant_depression_prev_lower_sol
	remove_variable = itf_abundant_depression_recovery_unemployment
	remove_variable = itf_abundant_depression_recovery_sol
	remove_variable = itf_abundant_depression_recovery_construction
}
''', 'zz_itf_abundant_depression')

    emit('on_actions', '''on_monthly_pulse_country = { on_actions = { itfp_tick } }
itfp_tick = {
    trigger = {
        OR = { has_technology_researched = itf_computer has_variable = itf_abundant_depression_active has_law = law_type:law_itf_digital_surveillance }
        total_population > 0
        exists = market
    }
    effect = {
        if = { limit = { NOT = { has_variable = itfp_month } }
            set_variable = { name = itfp_month value = 1 }
        }
        else_if = { limit = { var:itfp_month < 2 }
            change_variable = { name = itfp_month add = 1 }
        }
        else = {
            remove_variable = itfp_month
            itfp_quarter = yes
            if = { limit = { has_variable = itf_abundant_depression_active }
                itf_abundant_depression_recovery_check = yes
            }
            else_if = { limit = { has_technology_researched = itf_agi NOT = { has_variable = itf_abundant_depression_seen } }
                itf_abundant_depression_onset_check = yes
            }
        }
    }
}
''', 'zz_itf_abundant_depression')

    emit('ideologies', '''ideology_itf_basic_income_movement = {
	icon = "gfx/interface/icons/ideology_icons/proletarian.dds"
	lawgroup_welfare = {
		law_old_age_pension = approve
		law_wage_subsidies = approve
		law_poor_laws = neutral
		law_no_social_security = strongly_disapprove
		law_itf_income_support = strongly_approve
		law_itf_services = neutral
	}
	lawgroup_economic_system = {
		law_cooperative_ownership = strongly_approve
	}
}

ideology_itf_basic_services_movement = {
	icon = "gfx/interface/icons/ideology_icons/socialist.dds"
	lawgroup_welfare = {
		law_old_age_pension = approve
		law_wage_subsidies = approve
		law_poor_laws = neutral
		law_no_social_security = strongly_disapprove
		law_itf_services = strongly_approve
		law_itf_income_support = neutral
	}
	lawgroup_economic_system = {
		law_cooperative_ownership = strongly_approve
	}
}
''', 'zz_itf_abundant_depression')

    emit('political_movements', '''movement_itf_basic_income = {
	category = movement_category_ideological
	ideology = ideology_itf_basic_income_movement
	character_ideologies = {
		ideology_reformer
		ideology_radical
		ideology_state_socialist
		ideology_utopian
	}

	creation_trigger = {
		has_variable = itf_abundant_depression_income_movement_unlocked
		has_technology_researched = itf_post_work
		has_technology_researched = itf_social_dividend
		OR = {
			NOT = { has_law_or_variant = law_type:law_itf_income_support }
			NOT = { has_law_or_variant = law_type:law_itf_dividend }
		}
	}
	disband_trigger = {
		has_law_or_variant = law_type:law_itf_income_support
		has_law_or_variant = law_type:law_itf_dividend
	}
	creation_weight = { value = 100 }
	on_created = { add_movement_enthusiasm_modifier = yes }

	character_support_trigger = {
		OR = {
			has_ideology = ideology:ideology_reformer
			has_ideology = ideology:ideology_radical
			has_ideology = ideology:ideology_state_socialist
			has_ideology = ideology:ideology_utopian
			is_interest_group_type = ig_trade_unions
			is_interest_group_type = ig_intelligentsia
		}
	}
	character_support_weight = { value = 200 }

	pop_support_trigger = {
		NOT = { is_pop_type = slaves }
	}
	pop_support_factors = {
		movement_support_unemployed
		movement_support_poverty
		movement_support_below_expected_sol
		movement_support_high_urbanization
		movement_support_laborers
		movement_support_machinists
		movement_support_clerks
		movement_support_engineers
		movement_support_academics
	}
	pop_support_weight = {
		value = 10
		if = {
			limit = { strata = lower }
			multiply = 3
		}
		if = {
			limit = { standard_of_living < 15 }
			multiply = 2
		}
		if = {
			limit = {
				OR = {
					is_pop_type = laborers
					is_pop_type = machinists
				}
			}
			multiply = 2
		}
	}
}

movement_itf_basic_services = {
	category = movement_category_ideological
	ideology = ideology_itf_basic_services_movement
	character_ideologies = {
		ideology_reformer
		ideology_radical
		ideology_state_socialist
		ideology_utopian
	}

	creation_trigger = {
		has_variable = itf_abundant_depression_services_movement_unlocked
		has_technology_researched = itf_welfare_state
		has_technology_researched = itf_rights
		has_technology_researched = itf_social_dividend
		OR = {
			NOT = { has_law_or_variant = law_type:law_itf_services }
			NOT = { has_law_or_variant = law_type:law_itf_dividend }
		}
	}
	disband_trigger = {
		has_law_or_variant = law_type:law_itf_services
		has_law_or_variant = law_type:law_itf_dividend
	}
	creation_weight = { value = 100 }
	on_created = { add_movement_enthusiasm_modifier = yes }

	character_support_trigger = {
		OR = {
			has_ideology = ideology:ideology_reformer
			has_ideology = ideology:ideology_radical
			has_ideology = ideology:ideology_state_socialist
			has_ideology = ideology:ideology_utopian
			is_interest_group_type = ig_trade_unions
			is_interest_group_type = ig_intelligentsia
		}
	}
	character_support_weight = { value = 200 }

	pop_support_trigger = {
		NOT = { is_pop_type = slaves }
	}
	pop_support_factors = {
		movement_support_unemployed
		movement_support_poverty
		movement_support_below_expected_sol
		movement_support_high_urbanization
		movement_support_laborers
		movement_support_machinists
		movement_support_clerks
		movement_support_engineers
		movement_support_academics
	}
	pop_support_weight = {
		value = 10
		if = {
			limit = { strata = lower }
			multiply = 3
		}
		if = {
			limit = { standard_of_living < 15 }
			multiply = 2
		}
		if = {
			limit = {
				OR = {
					is_pop_type = clerks
					is_pop_type = engineers
					is_pop_type = academics
				}
			}
			multiply = 2
		}
	}
}
''', 'zz_itf_abundant_depression')

    label('itf_abundant_depression.1.t', EVENT_TITLE_ZH, EVENT_TITLE_EN)
    label('itf_abundant_depression.1.d', EVENT_DESC_ZH, EVENT_DESC_EN)
    label('itf_abundant_depression.1.a', '我们缺少的不是商品，而是能够购买商品的人。',
          'What we lack is not goods, but people who can afford to buy them.')
    label('itf_abundant_depression.1.a_tt',
          '解锁社会运动「基本收入运动」，支持全民基本收入与全民基本分红。\n需已研究「后劳动理论」与「社会分红」。',
          'Unlocks the Basic Income Movement, supporting universal basic income and a universal basic dividend.\nRequires Labor Movement Theory and Social Dividend to be researched.')
    label('itf_abundant_depression.1.b', '市场终将找到新的平衡。',
          'The market will find a new equilibrium in time.')
    label('itf_abundant_depression.1.b_tt',
          '不采取行动，市场自行调整。',
          'Take no action and let the market adjust on its own.')
    label('itf_abundant_depression.1.c', '既然劳动不再是生产的必要条件，为何它仍是生存的必要条件？',
          'If labor is no longer necessary for production, why is it still necessary for survival?')
    label('itf_abundant_depression.1.c_tt',
          '解锁社会运动「公共服务运动」，支持全民基本服务与全民基本分红。\n需已研究「福利国家」「权利」与「社会分红」。',
          'Unlocks the Public Services Movement, supporting universal basic services and a universal basic dividend.\nRequires Welfare State, Rights and Social Dividend to be researched.')

    label('movement_itf_basic_income', '基本收入运动', 'Basic Income Movement')
    label('movement_itf_basic_income_desc',
          '要求在自动化生产中分享收益，支持全民基本收入与全民基本分红。',
          'Demands a share of automated production through universal basic income and a universal basic dividend.')
    label('movement_itf_basic_services', '公共服务运动', 'Public Services Movement')
    label('movement_itf_basic_services_desc',
          '主张用公共供给承接自动化时代的生存保障，支持全民基本服务与全民基本分红。',
          'Seeks to secure survival in the age of automation through public provision: universal basic services and a universal basic dividend.')
    label('ideology_itf_basic_income_movement', '基本收入主义', 'Basic Income Advocacy')
    label('ideology_itf_basic_income_movement_desc',
          '以全民基本收入和全民基本分红分享自动化成果。',
          'Shares the gains of automation through universal basic income and a universal basic dividend.')
    label('ideology_itf_basic_services_movement', '公共服务主义', 'Public Services Advocacy')
    label('ideology_itf_basic_services_movement_desc',
          '以全民基本服务和全民基本分红保障自动化时代的生存。',
          'Guarantees survival in the age of automation through universal basic services and a universal basic dividend.')
