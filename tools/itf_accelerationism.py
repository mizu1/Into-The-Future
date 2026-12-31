"""Accelerationist character ideology and technology-driven assignment."""

ROLLS = [
    ('ig_trade_unions', 35),
    ('ig_intelligentsia', 40),
    ('ig_industrialists', 30),
    ('ig_petty_bourgeoisie', 20),
    ('ig_rural_folk', 10),
    ('ig_armed_forces', 10),
    ('ig_landowners', 8),
    ('ig_devout', 2),
]


def generate(emit, section, one, label, out):
    ideology = section('ideology_accelerationist', '\n'.join([
        'icon = "gfx/itf/itf_accelerationism.dds"',
        'character_ideology = yes',
        section('lawgroup_governance_principles',
                'law_itf_synthetic = strongly_approve'),
        section('lawgroup_distribution_of_power',
                'law_technocracy = strongly_approve'),
        section('lawgroup_itf_liability', '\n'.join([
            'law_itf_manual = strongly_disapprove',
            'law_itf_review = approve',
            'law_itf_system = strongly_approve',
            'law_itf_corporate = strongly_approve',
            'law_itf_person = strongly_approve',
        ])),
    ]))
    emit('ideologies', ideology, 'zz_itf_accelerationism')
    label('ideology_accelerationist', '加速主义', 'Accelerationism')
    label('ideology_accelerationist_desc',
          '以技术与自动化为中心，不受传统人文道德约束。只对合成专家制度、技术官僚政治与机器、AI、去责任化法律表明立场；其余立场由所在利益集团的其它意识形态交叉决定。',
          'Technology and automation first, unbound by traditional humanist morality. Takes stances only on synthetic rule, technocracy and machine, AI and liability laws; other stances come from the interest group\'s other ideologies.')

    chain = ''
    for idx, (ig, p) in enumerate(ROLLS):
        kw = 'if' if idx == 0 else 'else_if'
        roll = section('random_list',
                       f'{p} = {{ set_ideology = ideology:ideology_accelerationist }}\n{100 - p} = {{ }}')
        chain += section(kw, one('limit', f'interest_group ?= {{ is_interest_group_type = {ig} }}') + '\n' + roll)
    roll_effect = section('itf_roll_accelerationist_leader',
                          section('if', one('limit', 'NOT = { has_ideology = ideology:ideology_accelerationist }') + '\n' + chain))
    initial = section('itf_accelerationism_initial', '\n'.join([
        'set_variable = itf_accel_roll_done',
        'every_interest_group = { leader ?= { itf_roll_accelerationist_leader = yes } }',
    ]))
    monthly = section('itf_accelerationism_month', section(
        'if', one('limit', 'NOT = { has_variable = itf_accel_roll_done }') + '\nitf_accelerationism_initial = yes'))
    emit('scripted_effects', roll_effect + '\n' + initial + '\n' + monthly, 'zz_itf_accelerationism')

    acts = section('on_acquired_technology', 'on_actions = { itf_accelerationism_acquired }')
    acts += section('itf_accelerationism_acquired', '\n'.join([
        section('trigger', 'has_technology_researched = itf_accelerationism\nNOT = { has_variable = itf_accel_roll_done }'),
        section('effect', 'itf_accelerationism_initial = yes'),
    ]))
    acts += section('on_monthly_pulse_country', 'on_actions = { itf_accelerationism_monthly }')
    acts += section('itf_accelerationism_monthly', '\n'.join([
        section('trigger', 'has_technology_researched = itf_accelerationism'),
        section('effect', 'itf_accelerationism_month = yes'),
    ]))
    acts += section('on_new_interest_group_leader', 'on_actions = { itf_accelerationism_new_leader }')
    acts += section('itf_accelerationism_new_leader', '\n'.join([
        section('trigger', '\n'.join([
            'is_interest_group_leader = yes',
            'NOT = { has_ideology = ideology:ideology_accelerationist }',
            'owner = { has_technology_researched = itf_accelerationism }',
        ])),
        section('effect', 'itf_roll_accelerationist_leader = yes'),
    ]))
    emit('on_actions', acts, 'zz_itf_accelerationism')
