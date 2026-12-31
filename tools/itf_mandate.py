"""Generate the electronic head-of-state event from the installed IG ideologies."""
def generate(emit, section, one, label, out, defs, P):
    # Each value is drawn from ideologies actually held by the ranked IG. Chief
    # sponsor determines the character ideology. All three apply as ruler traits.
    values=[
      ('军备优先','Armament','jingoist_leader','armor_group','unit_army_offense_mult = 0.025','陆军进攻 +2.5%','jingoist militant military_absolutist sikh_militancy'),
      ('国防纪律','Readiness','authoritarian','active_protection','unit_army_defense_mult = 0.025','陆军防御 +2.5%','militarist defensist disciplinarian'),
      ('效忠国家','Loyalty','royalist','joint_command','country_authority_add = 35','权威力 +35','loyalist patriotic sovereignist austrian_hegemony'),
      ('维护传统','Tradition','traditionalist','human_capital','country_legitimacy_base_add = 2','合法性 +2','paternalistic republican_paternalistic scholar_paternalistic junker_paternalistic bakufu japan_paternalistic papal_paternalistic confucian'),
      ('等级秩序','Hierarchy','authoritarian','systems','country_authority_mult = 0.04','权威力 +4%','hierarchic oligarchic patriarchal russian_patriarchal japan_hierarchic japan_hierarchic_2 tsarist autocratic magnatial pro_slavery pro_slavery_colonial'),
      ('信仰共同体','Faith','theocrat','identity_politics','country_prestige_mult = 0.03','威望 +3%','pious spiritual ibadi_imamate orthodox_patriarch oriental_orthodox_patriarch russian_patriarch heavenly_kingdom_theocratic'),
      ('公共道德','Public ethics','traditionalist','ethics','country_legitimacy_base_add = 2','合法性 +2','moralist montenegrin_moralist papal_moralist shinto_moralist buddhist_moralist hindu_moralist hindu_moralist_british_india sikh_moralist'),
      ('自由竞争','Competition','market_liberal','trade_liberalization','country_loan_interest_rate_mult = -0.04','贷款利率 −4%','laissez_faire individualist liberal_modern'),
      ('资本积累','Investment','market_liberal','modern_banking','country_prestige_mult = 0.03','威望 +3%','plutocratic mercantile materialist enclavist'),
      ('产业统筹','Coordination','protectionist','operations','country_construction_goods_cost_mult = -0.02','建造商品成本 −2%','interventionist corporatist managerial regenerator'),
      ('个人自由','Civil liberties','liberal_leader','rights','country_tech_spread_mult = 0.04','科技扩散 +4%','liberal constitutionalist republican ilustrado liberal_praetorian ibadi_shura'),
      ('世俗教育','Secular education','positivist','knowledge','state_education_access_add = 0.015','受教育机会 +1.5 个百分点','anti_clerical utilitarian_millian rangaku technocratic modernizer'),
      ('权利平等','Equal rights','humanitarian','intersectionality','state_pop_qualifications_mult = 0.04','资质增长 +4%','anti_slavery feminist_ig egalitarian egalitarian_modern universalist universalist_modern patriarchal_suffrage'),
      ('劳动保障','Labor protection','state_socialist','welfare_state','state_welfare_payments_mult = 0.04','福利支付 +4%','proletarian communist'),
      ('民众参与','Participation','radical','social_dividend','country_law_enactment_speed_mult = 0.04','立法速度 +4%','populist cartist'),
      ('国际合作','Cooperation','pacifist','global_finance','country_influence_mult = 0.04','影响力 +4%','internationalist'),
      ('重视农业','Agriculture','land_reformer','ecology','building_group_bg_agriculture_throughput_add = 0.03','农业吞吐量 +3%','agrarian agrarian_jeffersonian'),
      ('地方自治','Local autonomy','reformer','network_society','country_bureaucracy_mult = 0.025','行政力 +2.5%','particularist'),
      ('自给自足','Self-sufficiency','protectionist','development','country_construction_goods_cost_mult = -0.02','建造商品成本 −2%','isolationist'),
      ('秩序为先','Order','authoritarian','ai_safety','country_authority_add = 35','权威力 +35','reactionary conservative_praetorian caudillismo moderantist carlist_ig carlist_ig_2'),
      ('任人唯贤','Merit','positivist','lifelong','country_weekly_innovation_mult = 0.03','每周创新力 +3%','meritocratic'),
      ('海外扩张','Expansion','jingoist_leader','satnav','country_influence_mult = 0.04','影响力 +4%','colonialist'),
      ('资源节制','Restraint','moderate','smart_grid','country_bureaucracy_mult = 0.02','行政力 +2%','malthusian'),
      ('协商妥协','Compromise','moderate','liability','country_legitimacy_base_add = 1','合法性 +1','')]
    ideologies=defs('ideologies')
    tags={}
    for idx,(cn,en,leader,art,mod,display,source) in enumerate(values,1):
        assert 'ideology_'+leader in ideologies,leader
        for tag in source.split():
            assert tag not in tags,tag
            if 'ideology_'+tag in ideologies:tags[tag]=idx
    ranks=(1,2,3)
    def var(i,j):return f'itf_ballot_{i}_{j}'
    def group(i):return f'itf_sponsor_{i}'
    def vname(i,j):return "[SCOPE.GetRootScope.GetCountry.GetCustom('"+var(i,j)+"')]"
    def gname(i):return "[SCOPE.gsInterestGroup('"+group(i)+"').GetName]"
    def trait(i,k):return f'itf_mandate_{i}_{k}'
    def key(k):return 'itf_value_'+str(k)
    def mark(i,j,k):return one('set_variable',f'name = {var(i,j)} value = {k}')
    def gate(i,j,k):return f'var:{var(i,j)} = {k}'
    def branch(c,expr,body):return section(c,one('limit',expr)+'\n'+body)
    traits=loc=effects=''
    for k,(cn,en,leader,art,mod,display,source) in enumerate(values,1):
        label(key(k),cn,en)
        for i in ranks:
            t=trait(i,k)
            traits+='\n'+section(t,f'type = skill\ntexture = "gfx/itf/itf_{art}.dds"\nweight = 0\npossible = {{ always = no }}\n'+one('country_modifier',mod))
            label(t,cn,en)
            label(t+'_desc',f'来自提名时政治势力排名第{i}的集团。担任国家元首期间生效。',f'Value drawn from political group #{i} at nomination. Applies while ruling.')
    emit('character_traits',traits,'zz_itf_mandate')
    clear='\n'.join('remove_variable = '+var(i,j) for i in ranks for j in ranks)
    prepare=[]
    for i in ranks:
        prepare.append(section('ordered_interest_group',f'order_by = ig_clout\nposition = {i-1}\ncheck_range_bounds = no\nsave_scope_as = {group(i)}'))
    # Sample without replacement per sponsor. When that sponsor has fewer
    # than three known values draw again only after exhausting the pool.
    for i in ranks:
        for j in ranks:
            opts=[];tests=[]
            for k in sorted(set(tags.values())):
                has=one('OR',' '.join('has_ideology = ideology:ideology_'+t for t,num in tags.items() if num==k))
                check=one('scope:'+group(i),has)
                if j>1:check+=' '+one('NOR',' '.join(gate(i,old,k) for old in range(1,j)))
                tests.append(one('AND',check))
                opts.append(section('1',one('trigger',check)+'\n'+mark(i,j,k)))
            draw=section('random_list','\n'.join(opts))
            if j==1:otherwise=mark(i,j,len(values))
            else:otherwise=mark(i,j,'var:'+var(i,1))
            prepare.append(branch('if',section('OR','\n'.join(tests)),draw)+'\n'+section('else',otherwise))
            texts=['type = country']
            for k in range(1,len(values)+1):
                texts.append(one('text',one('trigger',gate(i,j,k))+' localization_key = '+key(k)))
            loc+='\n'+section(var(i,j),'\n'.join(texts))
    emit('customizable_localization',loc,'zz_itf_mandate')
    effects+='\n'+section('itf_draw_mandates','\n'.join(prepare))
    effects+='\n'+section('itf_clear_mandates',clear+'\nremove_variable = itf_ballot_open\nset_variable = { name = itf_ballot_pause days = 365 }')
    options=[]
    for j in ranks:
        # Each candidate gives precedence to a different sponsor.
        install=f"""create_character = {{
    first_name = itf_ai_name
    last_name = itf_ai_model_{j}
    age = 35
    interest_group = scope:{group(j)}
    ideology = ideology_moderate
    save_scope_as = itf_elected
    on_created = {{
        set_variable = itf_machine_ruler
        set_character_as_ruler = yes
    }}
}}"""
        for i in ranks:
            for k,val in enumerate(values,1):
                body='add_trait = '+trait(i,k)
                if i==j:body+='\nset_ideology = ideology:ideology_'+val[2]
                # Option previews also walk hidden effects, before create_character
                # has run. The saved character exists only on actual confirmation.
                recipient=section('scope:itf_elected',body).replace(' = {',' ?= {',1)
                install+='\n'+branch('if' if k==1 else 'else_if',gate(i,j,k),recipient)
        effects+='\n'+section(f'itf_install_machine_{j}',install+'\nitf_clear_mandates = yes')
        name=f'itf_mandate.1.opt{j}'
        display=' · '.join(vname(i,j) for i in ranks)
        label(name,'甲乙丙'[j-1]+'　'+display,'ABC'[j-1]+'   '+display)
        label('itf_ai_model_'+str(j),['衡议','经纬','明鉴'][j-1],['Concord','Meridian','Clarity'][j-1])
        tip='itf_sponsor_tip_'+str(j)
        label(tip,'由'+gname(j)+'提名。第'+str(j)+'项价值决定主意识形态，三项执政特质同时生效。现任元首将被替换。','Nominated by '+gname(j)+'. Value '+str(j)+' sets the ideology. All three traits apply. Replaces the head of state.')
        # Show only the three effects that were rolled.
        preview=''
        for i in ranks:
            for k,val in enumerate(values,1):
                tipkey='itf_ballot_tip_'+str(k)
                label(tipkey,val[0]+'　'+val[5],val[1]+'   '+val[4])
                preview+=branch('if' if k==1 else 'else_if',gate(i,j,k),'custom_tooltip = '+tipkey)+'\n'
        options.append(section('option',f'name = {name}\ntrigger = {{ has_law = law_type:law_itf_synthetic has_law = law_type:law_itf_person }}\ncustom_tooltip = {tip}\n'+section('show_as_tooltip',preview)+f'\nhidden_effect = {{ itf_install_machine_{j} = yes }}\nai_chance = {{ base = 10 }}'))
    label('itf_ai_name','执政智能','Executive AI')
    label('itf_mandate.1.t','谁来编写国家的意志？','Who programs the state?')
    label('itf_mandate.1.d','议会收到三份执政智能提案。候选人的三项价值依次取自本国政治势力最强的三个集团。','Three executive AI candidates draw one value each from the three most influential groups, in order.')
    label('itf_mandate.1.f','　→　'.join(gname(i) for i in ranks)+'。\n每组依次对应这三个集团。将鼠标悬停在方案上查看提名人和执政效果。','  /  '.join(gname(i) for i in ranks)+'. Hover over a candidate to see the sponsor and effects.')
    label('itf_mandate.1.no','保留现任元首，一年后可再提名。','Retain the current head of state. Reconsider in one year.')
    options.append(section('option','name = itf_mandate.1.no\ndefault_option = yes\nhidden_effect = { itf_clear_mandates = yes }\nai_chance = { base = 70 }'))
    eligible='''has_law = law_type:law_itf_person
has_law = law_type:law_itf_synthetic
NOT = { has_variable = itf_ballot_open }
NOT = { has_variable = itf_ballot_pause }
NOT = { ruler ?= { has_variable = itf_machine_ruler } }
any_interest_group = { count >= 3 }'''
    out['events/itf_mandate.txt']='namespace = itf_mandate\n\n'+section('itf_mandate.1','''type = country_event
placement = ROOT
title = itf_mandate.1.t
desc = itf_mandate.1.d
flavor = itf_mandate.1.f
duration = 3
event_image = { video = "asia_politician_parliament_motion" }
icon = "gfx/interface/icons/event_icons/event_election.dds"
'''+section('trigger',eligible)+'\n'+section('immediate','set_variable = itf_synthetic_seen\nset_variable = { name = itf_ballot_open days = 180 }\nitf_draw_mandates = yes')+'\n'+'\n'.join(options))
    emit('scripted_effects',effects,'zz_itf_mandate')
    emit('on_actions','''on_law_activated = { on_actions = { itf_new_synthetic } }
itf_new_synthetic = {
    trigger = { type = law_type:law_itf_synthetic }
    effect = { owner = { trigger_event = { id = itf_mandate.1 days = 1 } } }
}
on_monthly_pulse_country = { on_actions = { itf_existing_synthetic } }
itf_existing_synthetic = {
    trigger = { has_law = law_type:law_itf_synthetic has_law = law_type:law_itf_person NOT = { has_variable = itf_synthetic_seen } }
    effect = { trigger_event = { id = itf_mandate.1 } }
}''','zz_itf_mandate')
    ds=section('itf_nominate',one('is_shown','is_player = yes has_law = law_type:law_itf_synthetic has_law = law_type:law_itf_person')+'\n'+section('possible',eligible)+'\nwhen_taken = { trigger_event = { id = itf_mandate.1 } }\nai_chance = { value = 0 }')
    label('itf_nominate','提名执政智能','Nominate an executive AI')
    label('itf_nominate_desc','根据政治势力前三名的当前主张生成三套方案。现任为执政智能时不重复提名。','Draw three platforms from the strongest three interest groups when a human rules.')
    # Give players a searchable list of current buyers without changing prices.
    rows=[a for a in P.values() if '信息化服务' in a['I']]
    ds+='\n'+section('itf_software_orders','is_shown = { is_player = yes has_technology_researched = itf_computer }\npossible = { always = yes }\nwhen_taken = { trigger_event = { id = itf_mandate.2 } }\nai_chance = { value = 0 }')
    label('itf_software_orders','查看信息化服务买家','View software service buyers')
    label('itf_software_orders_desc','查看需要采购信息化服务的工艺、建筑和每级用量。只读清单，不会改动生产方式。','Show software users and consumption per level. This does not switch any methods.')
    label('itf_mandate.2.t','谁需要信息化服务？','Who buys software services?')
    label('itf_mandate.2.d','政府行政机构采用电子制表后，每级采购 2 单位信息化服务。一级采用定制程序开发的软件公司可以供给 9 级电子制表。','Electronic tabulation uses two units per level. One custom software company supplies nine levels.')
    label('itf_mandate.2.f','将鼠标悬停在各行业上，查看满员每周用量。需要先切换到所列工艺，单独建厂不会自动产生订单。','Hover over an industry for weekly quantities at full employment. Switch to the listed methods to generate demand.')
    menu=[]
    for j,(title,en,prefix) in enumerate([('行政与大学','Government and universities','HB'),('零售与商务','Retail and business','SV'),('制造、化工、军工与建造','Manufacturing, chemicals and defence','FNJXEMARP'),('农业、渔业、种植园与无人机','Agriculture, fishing, plantations and drones','WGKILOCDUZ')]):
        buyers=[a for a in rows if a['id'][0] in prefix]
        k='itf_mandate.2.group'+str(j)
        label(k,title+'（'+str(len(buyers))+' 项）',en)
        label(k+'_tt','\n'.join(a['b']+' · '+a['n']+'　×'+str(a['I']['信息化服务']) for a in buyers),'\n'.join(a['id']+'   ×'+str(a['I']['信息化服务']) for a in buyers))
        menu.append(one('option','name = '+k+' custom_tooltip = '+k+'_tt'+(' default_option = yes' if j==0 else '')))
    assert len(rows)==92 and all(a['id'][0] in 'HBSVFNJXEMARPWGKILOCDUZ' for a in rows)
    out['events/itf_mandate.txt']+='\n'+section('itf_mandate.2','''type = country_event
placement = ROOT
title = itf_mandate.2.t
desc = itf_mandate.2.d
flavor = itf_mandate.2.f
duration = 3
event_image = { video = "asia_politician_parliament_motion" }
icon = "gfx/interface/icons/event_icons/event_industry.dds"
trigger = { }
'''+'\n'.join(menu))
    emit('decisions',ds,'zz_itf_mandate')
