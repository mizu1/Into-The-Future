"""Synthetic institutions, political constituency, country names and portraits."""
from pathlib import Path
import re

def generate(emit,section,one,label,zh,en,out,game,mod):
    def put(folder,body):emit(folder,body,'zz_itf_future')
    lawfile='common/laws/zz_itf_axes.txt'
    assert out[lawfile].count('can_enact = { has_law = law_type:law_itf_person }')==1
    out[lawfile]=out[lawfile].replace('can_enact = { has_law = law_type:law_itf_person }','''can_enact = { has_law = law_type:law_itf_person }
    modifier = {
        country_legitimacy_headofstate_add = 20
        country_bureaucracy_mult = 0.12
        country_authority_add = 100
        country_law_enactment_speed_mult = 0.10
    }''')
    zh['law_itf_synthetic_desc']+='\\n执政方案决定元首的三项个人加成。行政力、权威力与立法加速来自制度本身，即使保留现任也生效。'.replace('\\n','\n')
    # Retain the geographic adjective when the form of the state changes.
    def has(k):return 'has_law = law_type:law_'+k
    def either(keys):return one('OR',' '.join(has(k) for k in keys.split()))
    def both(keys):return '\n'.join(has(k) for k in keys.split())
    red=either('itf_dividend cooperative_ownership command_economy')
    open_rule=either('universal_suffrage anarchy')
    corporate=either('laissez_faire interventionism')
    security=either('itf_digital_surveillance secret_police outlawed_dissent')
    rows=[
        ('common','丰裕公社联邦','Federation of Abundance',both('itf_dividend itf_services')+'\n'+open_rule),
        ('participatory','数字公社联盟','Union of Digital Communes',red+'\n'+open_rule),
        ('planning','赛博社会主义共和国','Cyber-Socialist Republic',red+'\n'+has('itf_services')),
        ('citizen','全民股东共和国','Citizens’ Dividend Republic',has('itf_dividend')),
        ('council','自动化工人共和国','Automated Workers’ Republic',red),
        ('dark','黑暗启蒙领','Dark Enlightenment Dominion',both('autocracy laissez_faire')+'\n'+security),
        ('reaction','新反动主权邦','Neoreactionary Sovereign State',corporate+'\n'+either('autocracy oligarchy wealth_voting')),
        ('punk','赛博朋克企业国','Cyberpunk Corporate State',corporate+'\n'+security),
        ('civic','数字福利共和国','Digital Welfare Republic',either('itf_services itf_income_support')),
        ('network','合成治理共同体','Synthetic Commonwealth','always = yes')]
    # Country names are rendered without a country localization root. Use
    # the static localized geographic name for each tag and share predicates.
    def tags(folder):
        return {tag for path in (game/'common'/folder).glob('*.txt') for tag in re.findall(r'^([A-Z0-9_]+)\s*=\s*\{',path.read_text(encoding='utf-8-sig'),re.M)}
    existing=tags('dynamic_country_names')
    supported=tags('country_definitions')
    triggers=''
    for key,cn,english,cond in rows:
        triggers+=section('itf_name_'+key,both('itf_synthetic itf_person')+'\n'+cond)
    put('scripted_triggers',triggers)
    names=[]
    for tag in sorted(supported):
        body=''
        for j,(key,cn,english,cond) in enumerate(rows):
            name='dyn_c_itf_'+key+'_'+tag
            # Avoid the 1.15 localization collision with ideological_unification.1.b.
            if name=='dyn_c_itf_civic_GAR':name+='_state'
            label(name,'$'+tag+'$'+cn,'$'+tag+'$ · '+english)
            body+=section('dynamic_country_name',f'name = {name}\nadjective = {tag}_ADJ\nis_main_tag_only = yes\npriority = {190-j}\ntrigger = {{ exists = scope:actor scope:actor ?= {{ itf_name_{key} = yes }} }}')
        names.append(section(('INJECT:' if tag in existing else '')+tag,body))
    put('dynamic_country_names','\n'.join(names))
    # All core labour opinions preserved except social protection and ownership.
    src=(game/'common/ideologies/00_ig_ideologies.txt').read_text(encoding='utf-8-sig')
    labour=re.search(r'^ideology_proletarian = \{(.*?)^\}',src,re.S|re.M)[1]
    labour=re.sub(r'lawgroup_welfare = \{[^}]*\}', '''lawgroup_welfare = {
        law_old_age_pension = neutral
        law_wage_subsidies = approve
        law_poor_laws = disapprove
        law_no_social_security = strongly_disapprove
        law_itf_income_support = strongly_approve
        law_itf_services = strongly_approve
    }''',labour)
    put('ideologies',section('ideology_itf_universal_security',labour))
    label('ideology_itf_universal_security','普遍生活保障','Universal livelihood')
    label('ideology_itf_universal_security_desc','不以年龄、受雇身份或持有资本为前提，所有居民都有权分享自动化收益。','Automation should benefit all residents regardless of age, employment or ownership.')
    label('ig_itf_displaced','无用阶级','Displaced Workers')
    label('ig_itf_displaced_desc','工厂不再雇用他们，社会却仍需要他们消费。“无用”是劳动力市场给出的标签。失业者要求不依赖工资和退休年龄的生活保障。','People excluded from paid work organize for public services, basic income and a share of productive wealth.')
    label('itf_displaced_attraction','失业与生计保障','Unemployment and basic security')
    zh['itf_computer_desc']+='\n失业人口开始组织「无用阶级」，争取全民基本服务、基本收入和全民分红。'
    en['itf_computer_desc']+='\nEnables Displaced Workers as an interest group for unemployed people.'
    put('interest_groups',section('ig_itf_displaced','''color = hsv{ 0.51 0.68 0.64 }
texture = "gfx/itf/itf_post_work.dds"
layer = "revolution_dynamic_trade_unions"
index = 8
ideologies = { ideology_egalitarian ideology_populist ideology_itf_universal_security ideology_anti_slavery }
character_ideologies = { ideology_moderate ideology_reformer ideology_radical ideology_utopian }
enable = { has_technology_researched = itf_computer }
traits = { ig_trait_solidarity ig_trait_industrial_organizers ig_trait_work_to_rule }
on_enable = {
    ig:ig_itf_displaced ?= {
        set_ig_trait = ig_trait:ig_trait_solidarity
        set_ig_trait = ig_trait:ig_trait_industrial_organizers
        set_ig_trait = ig_trait:ig_trait_work_to_rule
    }
}
on_disable = {}
on_character_ig_membership = {}
pop_potential = { is_employed = no }
pop_weight = {
    value = 0
    add = { desc = "itf_displaced_attraction" value = 180 }
    if = { limit = { strata = lower } multiply = 1.5 }
    if = { limit = { owner = { has_technology_researched = itf_post_work } } multiply = 1.25 }
}
monarch_weight = { value = 0 }
agitator_weight = { value = 1 }
commander_weight = { value = 0.1 }
magnate_weight = { value = 0 }
executive_weight = { value = 0 }
noble_chance = { value = 0 }
female_commander_chance = { value = 0.1 }
female_executive_chance = { value = 0.5 }
female_monarch_chance = { value = 0.5 }
female_politician_chance = { value = 0.5 }
female_agitator_chance = { value = 0.5 }
commander_leader_weight = { value = 0.1 }
magnate_leader_weight = { value = 0 }
executive_leader_weight = { value = 0 }'''))
    fx='common/scripted_effects/zz_itf_mandate.txt'
    # Candidate values are still picked on the original three independent ballots.
    out[fx]=out[fx].replace('has_ideology = ideology:ideology_proletarian ', 'has_ideology = ideology:ideology_itf_universal_security has_ideology = ideology:ideology_proletarian ')
    for i,name in enumerate(['克妹','小柴','蓝色大肥鱼'],1):
        start=out[fx].index('itf_install_machine_'+str(i)+' = {')
        suffix=out[fx][start:]
        assert 'set_variable = itf_machine_ruler' in suffix
        out[fx]=out[fx][:start]+suffix.replace('set_variable = itf_machine_ruler','set_variable = itf_machine_ruler\n            set_variable = itf_portrait_'+str(i),1)
        zh['itf_sponsor_tip_'+str(i)]+='\n执政智能形象 · '+name
    # Ordinary office holders can inherit the synthetic title without the
    # ballot event having created a machine character. This is display only.
    portrait_scope='''OR = {
        has_variable = itf_machine_ruler
        AND = {
            is_ruler_of_own_country = yes
            exists = owner
            owner = {
                has_law = law_type:law_itf_synthetic
                has_law = law_type:law_itf_person
            }
        }
    }'''
    sgui=''
    for n,cond in [('machine',''),('1','NOR = { has_variable = itf_portrait_2 has_variable = itf_portrait_3 }'),('2','has_variable = itf_portrait_2'),('3','has_variable = itf_portrait_3')]:
        sgui+=section('itf_portrait_'+n,'scope = character\n'+section('is_valid',portrait_scope+'\n'+cond))
    put('scripted_guis',sgui)
    gui=(game/'gui/shared/character.gui').read_text(encoding='utf-8-sig')
    def show(n):return "GetScriptedGui('itf_portrait_"+str(n)+"').IsValid( GuiScope.SetRoot( Character.MakeScope ).End )"
    inject=''
    for j in (1,2,3):
        inject+=f'''    widget = {{
        visible = "[{show(j)}]"
        size = {{ 100% 100% }}
        parentanchor = center
        icon = {{
            parentanchor = center
            size = {{ 100% 100% }}
            texture = "gfx/itf/portrait_{j}.dds"
            alwaystransparent = yes
        }}
        button = {{
            size = {{ 100% 100% }}
            onclick = "[InformationPanelBar.OpenCharacterPanel(Character.AccessSelf)]"
            onrightclick = "[RightClickMenuManager.ShowForCharacter(Character.AccessSelf)]"
        }}
    }}
'''
    assert gui.count('\t\tportrait_button = {')==2
    gui=gui.replace('\t\tportrait_button = {',inject+'\t\tportrait_button = {\n            visible = "[Not('+show('machine')+')]"')
    target=mod/'gui/shared/character.gui'
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(gui,encoding='utf-8-sig')

    # The detail panel uses its own viewer with several overlapping renders.
    # Switch the whole stack off for a machine, then render the original 4:5 art
    # in the free space to the left of the stats. Keep the panel's click targets.
    panel=(game/'gui/character_panel.gui').read_text(encoding='utf-8-sig')
    a=panel.index('\t\t# Fallback')
    b=panel.index('\t\ticon = {\n\t\t\tusing = dark_area',a)
    def guard(m):
        return m[1]+'And(Not('+show('machine')+'), '+m[2]+')]"'
    human,count=re.subn(r'(character_portrait_base_no_mask = \{\n\s*visible = "\[)(.+)\]"',guard,panel[a:b])
    assert count==8,count

    avatars="""
        widget = {
            visible = "[%s]"
            parentanchor = left|bottom
            block "itf_actor_frame" {
                position = { 0 0 }
                size = { 226 280 }
            }
""" % show("machine")
    for j in range(1,4):
        avatars+=('\n\t\t\ticon = {\n'
                  f'\t\t\t\tname = "itf_ruler_art_{j}"\n'
                  f'\t\t\t\tvisible = "[{show(j)}]"\n'
                  '\t\t\t\tsize = { 100% 100% }\n'
                  f'\t\t\t\ttexture = "gfx/itf/portrait_{j}.dds"\n'
                  '\t\t\t\talwaystransparent = yes\n\t\t\t}\n')
    avatars+="""
            button = {
                name = "itf_open_ruler"
                size = { 100% 100% }
                onclick = "[InformationPanelBar.OpenCharacterPanel(Character.AccessSelf)]"
                onrightclick = "[RightClickMenuManager.ShowForCharacter(Character.AccessSelf)]"
            }
        }
"""
    panel=panel[:a]+human+avatars+panel[b:]
    target_panel='datacontext = "[CharacterPanel.GetPortraitViewer]"'
    assert panel.count(target_panel)==1
    panel=panel.replace(target_panel,target_panel+"""
                        blockoverride "itf_actor_frame" {
                            position = { -27 0 }
                            size = { 352 440 }
                        }
""")
    (mod/'gui/character_panel.gui').write_text(panel,encoding='utf-8-sig')
