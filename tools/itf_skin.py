"""Generate GUI overrides against Victoria 3 1.15.3. All edits are in the local companion."""
import math,re

country='GetMetaPlayer.GetPlayedOrObservedCountry'
def gui(name):
    return f"And({country}.IsValid,GetScriptedGui('itf_{name}').IsValid(GuiScope.SetRoot({country}.MakeScope).End))"

clock=gui('hud_clock')
panel=gui('hud_panel')
nav=gui('hud_nav')
spatial=gui('hud_spatial')
auto=gui('hud_auto')
stage={n:gui(f'theme_{n}') for n in range(1,5)}

def neg(x):return f'Not({x})'
def show(x):return f'visible = "[{x}]"'
def tex(k):return f'gfx/itf_hud/{k}.dds'
def image(k):
    return 'texture = "' + tex(k)+'"'
def layers(k,test,kind,extra):
    out=''
    for i in range(1,5):
        flag=f'And({test},{stage[i]})' if i!=1 else f'And({test},Not({auto}))'
        out+=f'\n{kind} = {{ {show(flag)} {image(k+"_"+str(i))} {extra} }}\n'
    return out
def surface(k,test=panel,extra=''):
    return layers(k,test,"background",extra)

def face(k,test=panel,extra='size = { 100% 100% }'):
    return f'\nicon = {{ {show(test)} {image(k)} {extra} alwaystransparent = yes }}\n'

def gate(block,test):
    return block.replace('{','{ '+show(test)+'\n',1)

def newtext(block,test=panel,raster=False):
    # Alternate only the typeface, preserving values, tooltips and alignment.
    if 'visible =' in block or 'input_action' in block:return block
    plain=re.sub(r'using = header_font(_fancy)?\b','',block)
    plain=plain.replace('using = header_font_fancy_size','fontsize = 33').replace('name = capital_value','')
    def variant(test,font):
        return gate(plain[:-1]+f'\nfont = "{font}"\n}}',test)
    alt=variant(test,'OpenSans')
    if raster:
        alt=variant(f'And({test},Not({auto}))','ITFRaster')+variant(auto,'OpenSans')
    return gate(block,neg(test))+'\n'+alt+'\n'

def instrument():
    out=['widget = { size = { 440 80 } parentanchor = left '+show(clock)+'\n',surface('time',clock)]
    for test,font in [(neg(auto),'ITFRaster'),(auto,'OpenSans')]:
        out.append(f'''textbox = {{ position = {{ 14 2 }} size = {{ 178 36 }} align = left|nobaseline
           {show(test)} text = CLOCK_TEXT font = "{font}" fontsize = 22 fontsize_min = 15 elide = right
           tooltip = "[MultiplayerSynchronizationInfo.GetPlayerDatesString]" }}''')
    out.append(f'''textbox = {{ position = {{ 14 32 }} size = {{ 180 22 }} align = left|nobaseline
            font = "OpenSans" fontsize = 14 text = "[TimeKeeper.GetPausedText]" {show("TimeKeeper.IsPaused")} }}
        textbox = {{ position = {{ 14 32 }} size = {{ 180 22 }} align = left|nobaseline
            font = "OpenSans" fontsize = 14 text = CLOCK_DEBUG_TEXT {show("Not(TimeKeeper.IsPaused)")} }}''')
    # The 28 slots represent the actual four daily ticks over a week.
    out.append('widget = { size = { 100% 100% } '+show(neg(spatial)))
    for n in range(28):
        x=14+n*6
        out.append(f'''icon = {{ position = {{ {x} 61 }} size = {{ 4 8 }} {image("dot_1")} alpha = 0.18 alwaystransparent = yes }}
            icon = {{ position = {{ {x} 61 }} size = {{ 4 8 }} {image("dot_1")} alwaystransparent = yes
            visible = "[GreaterThan_int32(TimeKeeper.GetProgressOfWeek, '(int32){n}')]" }}''')
    out.append('}\nwidget = { size = { 100% 100% } '+show(spatial))
    for n in range(28):
        angle=math.radians(n*10-135)
        x,y=round(207+32*math.sin(angle)),round(37-32*math.cos(angle))
        out.append(f'''icon = {{ position = {{ {x} {y} }} size = {{ 4 4 }} {image('dot_3')} alpha = 0.3 alwaystransparent = yes }}
            icon = {{ position = {{ {x} {y} }} size = {{ 4 4 }} {image('dot_4')} alwaystransparent = yes
            visible = "[GreaterThan_int32(TimeKeeper.GetProgressOfWeek, '(int32){n}')]" }}''')
    out.append(f'''}}\nbutton = {{
        name = "itf_play" position = {{ 188 17 }} size = {{ 43 43 }} {image('blank')}
        {layers('key',clock,'icon','size = { 100% 100% } alwaystransparent = yes')}
        enabled = "[TimeKeeper.CanTogglePause]" onclick = "[TimeKeeper.TogglePause]"
        tooltip = "[TimeKeeper.GetTogglePauseTooltip]" input_action = "pause"
        icon = {{ size = {{ 100% 100% }} alwaystransparent = yes {show("TimeKeeper.IsPaused")} {image("play")} }}
        icon = {{ size = {{ 100% 100% }} alwaystransparent = yes {show("Not(TimeKeeper.IsPaused)")} {image("pause")} }}
    }}''')
    for n in range(1,6):
        eq=f"EqualTo_int32(TimeKeeper.GetGameSpeed, '(int32){n}')"
        # In the orbital layout buttons follow an arc, leaving their hit zones disjoint.
        for curve in [False,True]:
            x=232+28*(n-1)
            y=19 if not curve else 6+7*(n-3)**2
            out.append(f'''button = {{
                {show(spatial if curve else neg(spatial))}
                position = {{ {x} {y} }} size = {{ 28 33 }} {image("blank")}
                {layers('key',clock,'icon','size = { 100% 100% } alwaystransparent = yes')}
                using = game_speed_sound enabled = "[TimeKeeper.CanSetGameSpeed]"
                onclick = "[TimeKeeper.SetGameSpeed('(int32){n-1}')]" input_action = "speed_{n}"
                tooltip = "CHANGE_SPEED_TOOLTIP_{n}"
                {layers('lit',eq,'icon','size = { 100% 100% } alwaystransparent = yes')}
                textbox = {{ size = {{ 100% 100% }} align = center|nobaseline raw_text = "{n}" font = "ITFRaster" fontsize = 17 alwaystransparent = yes }}
            }}''')
        out.append(f'''icon = {{ position = {{ {x+3} 56 }} size = {{ 22 {3+n*2} }} {image('dot_1')}
        visible = "[And(Not({spatial}), GreaterThan_int32(TimeKeeper.GetGameSpeed, '(int32){n-1}'))]" alwaystransparent = yes }}''')
    return '\n'.join(out)+'\n}\n'

def tooltip_flags():
    # Tooltip templates load before country data wrappers have been registered.
    # Query from the HUD instead. Keep the map checkpoint independent of tooltip updates.
    # Deliver one refresh per transition, including a switch to a lower-tech country.
    flag="'0'"
    for i in range(1,5):
        flag=f"Select_CString({stage[i]},'{i}',{flag})"
    changed=f"And(GetVariableSystem.Exists('itf_map_stage'),Not(GetVariableSystem.HasValue('itf_map_stage',{flag})))"
    ready=f"And(And(IsInGame,Not(IsPauseMenuShown)),{country}.IsValid)"
    refresh=f"And({ready},{changed})"
    target="'itf_refresh_0'"
    states=''
    for i in range(5):
        if i:target=f"Select_CString({stage[i]},'itf_refresh_{i}',{target})"
        states+=f"""
            state = {{
                name = itf_refresh_{i}
                alpha = 1
                duration = 0.05
                on_start = "[GetVariableSystem.Set('itf_refreshing','yes')]"
                on_start = "[ToggleThemeSettings]"
            }}
        """
    return f"""
        widget = {{
            size = {{ 1 1 }} alwaystransparent = yes
            state = {{ name = itf_keep alpha = 0 duration = 0.01 }}
            {states}
        }}
        widget = {{
            size = {{ 1 1 }} alwaystransparent = yes
            state = {{
                trigger_on_create = yes
                name = 1
                next = 2
                alpha = 1
                duration = 0.6
                on_start = "[PdxGuiTriggerAllAnimations(Select_CString({refresh},{target},'itf_keep'))]"
                on_start = "[GetVariableSystem.Set(Select_CString(And(IsInGame,Not(IsPauseMenuShown)),'itf_map_stage','itf_deferred'),{flag})]"
                on_start = "[GetVariableSystem.Set('itf_tip_stage',{flag})]"
            }}
            state = {{
                name = 2
                next = 1
                alpha = 0
                duration = 0.4
            }}
        }}
    """

from itf_layers import decorate as artwork

def build(root,game):
    rules={
        'clock':'OR = { has_technology_researched = itf_computer itf_hud_panel = yes }',
        'panel':'NOT = { itf_phase_0 = yes }',
        'nav':'OR = { AND = { itf_hud_panel = yes has_technology_researched = itf_microprocessor } itf_hud_auto = yes }',
        'auto':'OR = { itf_phase_2 = yes itf_hud_spatial = yes }',
        'spatial':'OR = { itf_phase_3 = yes itf_phase_4 = yes }',
    }
    for folder,code in [('scripted_triggers',''.join('itf_hud_'+k+' = { '+v+' }\n' for k,v in rules.items())),
                        ('scripted_guis',''.join('itf_hud_'+k+' = { scope = country is_valid = { itf_hud_'+k+' = yes } }\n' for k in rules))]:
        (root/'common'/folder/'itf_hud.txt').write_text(code,encoding='utf-8-sig')
    # Line ranges target the local 1.15.3 sources. Reject mismatched structures.
    def load(name):
        nonlocal rows,f
        f='gui/'+name+'.gui'
        rows=['']+(game/f).read_text(encoding='utf-8-sig').splitlines(True)
    def save():
        s=artwork(''.join(rows),f)
        if f in ('gui/tooltip.gui','gui/frontend/shared/windows.gui','gui/theme_selector_window.gui',
                 'gui/shared/buttons.gui','gui/jomini/music_player/music_player_view.gui'):
            flags={n:f"GetVariableSystem.HasValue('itf_tip_stage','{n}')" for n in range(1,5)}
            late=f"Or({flags[2]},Or({flags[3]},{flags[4]}))"
            s=s.replace(panel,f"Or({flags[1]},{late})").replace(auto,late)
            for n in flags:s=s.replace(stage[n],flags[n])
            assert "GetScriptedGui('itf_" not in s
        assert s.count('{')==s.count('}'),f
        (root/f).parent.mkdir(exist_ok=True,parents=True)
        (root/f).write_text(s,encoding='utf-8-sig')
    def patch(a,b,fn):
        block=''.join(rows[a:b+1]).rstrip()
        assert block.count('{')==block.count('}') and '{' in block,(f,a,b)
        rows[a:b+1]=[fn(block)+'\n']+['']*(b-a)
    def swap(a,b,kind,test=panel,extra=''):
        patch(a,b,lambda s:gate(s,neg(test))+(surface(kind,test,extra) if kind else ''))
    rows=[];f=''
    # Opening the selector alone refreshes only the first transition in 1.15.3.
    # Re-apply only selected dynamic entries in the window's native category scope.
    # Hide after the callbacks. SaveAndHide stays exclusive to manual clicks.
    load('theme_selector_window')
    manual=neg("GetVariableSystem.Exists('itf_refreshing')")
    rows[8]="""
        state = {
            name = _show
            using = Animation_FadeIn_Quick
            on_finish = "[PdxGuiWidget.TriggerAnimation(Select_CString(GetVariableSystem.Exists('itf_refreshing'),'itf_done','itf_manual'))]"
        }
        state = { name = itf_manual alpha = 1 duration = 0.01 }
        state = {
            name = itf_done
            alpha = 0
            duration = 0.25
            on_start = "[PdxGuiTriggerAllAnimations('itf_sync_theme')]"
            on_finish = "[ThemeWindow.Hide]"
        }
        flowcontainer = {
            alwaystransparent = yes
            datamodel = "[ThemeWindow.GetSingleChoiceThemeCategories]"
            item = {
                widget = {
                    size = { 1 1 }
                    datacontext = "[ThemeCategory.GetSelectedSingleChoiceTheme]"
                    state = {
                        name = itf_sync_theme
                        duration = 0.01
                        alpha = 1
                        on_finish = "[PdxGuiWidget.TriggerAnimation(Select_CString(Theme.IsUseDynamicTheme,'itf_apply_theme','itf_fixed_theme'))]"
                    }
                    state = { name = itf_fixed_theme duration = 0.01 alpha = 0 }
                    state = {
                        name = itf_apply_theme
                        duration = 0.01
                        alpha = 0
                        on_start = "[Theme.SelectSingleChoiceTheme]"
                    }
                }
            }
        }
        state = {
            name = _hide
            using = Animation_FadeOut_Quick
            on_start = "[GetVariableSystem.Clear('itf_refreshing')]"
        }
    """
    rows[9]='background = { '+show(manual)+' texture = "gfx/frontend/interface/colors/black.dds" alpha = 0.5 }\n'
    for n in (11,18):rows[n]+=show(manual)+'\n'
    swap(152,162,'strip')
    save()
    load('frontend/shared/windows')
    swap(130,150,'sheet',panel,'margin = { -23 -17 }')
    swap(190,190,'sheet')
    swap(191,191,None)
    swap(399,405,None)
    swap(672,672,'header')
    save()
    load('frontend/frontend_ingame_menu')
    swap(18,25,'plane',panel,'alpha = 0.81')
    rows[76]+=surface('sheet',panel,'margin = { 16 15 }')
    swap(124,127,'strip')
    save()
    load('eventwindow')
    swap(107,126,'plane')
    swap(222,225,'sheet',panel,'margin = { -15 -20 }')
    swap(227,229,None)
    patch(244,244,lambda s:gate(s,neg(panel))+face('band',panel,'size = { 470 4 } parentanchor = hcenter'))
    rows[275]+=face('active',panel,'size = { 100% 100% } alpha = 0.52')
    save()
    load('shared/buttons')
    # Keep the native text and interaction layer completely unobscured.
    for n in (895,900,924,929):
        rows[n]=rows[n].replace('{}','{ '+show(neg(panel))+' }')
    rows[881]+=face('active',panel,'size = { 100% 3 } parentanchor = bottom alpha = 0.95')
    save()
    load('jomini/music_player/music_player_view')
    swap(34,36,'strip')
    rows[537]=rows[537].replace('[MusicTrack.IsPlaying]',f'[And(MusicTrack.IsPlaying,Not({panel}))]')
    rows[539]+=surface('strip',f'And(MusicTrack.IsPlaying,{panel})')
    save()
    for name in ('right_click_menu','switch_production_method_menu','budget_panel',
                 'construction_queue','construction_panel','journal_entry','market_panel',
                 'military_formation_panel','politics_panel_types','company_panel',
                 'combat_unit_types','politics_panel_change_law','politics_panel_reform_government',
                 'goods_panel','diplomatic_overview','war_panel','states_panel','country_politics_panel'):
        load(name)
        if name=='right_click_menu':
            swap(182,184,'sheet')
            swap(185,187,None)
        for n in range(2,len(rows)-1):
            if (rows[n].strip()=='using = paper_bg' and rows[n-1].strip()=='background = {'
                    and rows[n+1].strip()=='}'):
                swap(n-1,n+1,'strip')
            elif rows[n].strip()=='using = paper_bg' and rows[n-2].strip()=='background = {':
                condition=re.fullmatch(r'visible\s*=\s*"\[(.+)\]"',rows[n-1].strip())
                margin=rows[n+1].strip()
                last=n+2 if margin=='margin_right = -4' else n+1
                if condition and rows[last].strip()=='}':
                    check=condition[1]
                    rows[n-1]=show(f'And({check},Not({panel}))')+'\n'
                    rows[last]+=surface('strip',f'And({check},{panel})',margin if last==n+2 else '')
        if any('gfx/itf_hud/' in line for line in rows):save()
    load('timemanip')
    rows[317]+=tooltip_flags()
    swap(294,304,None,clock)
    swap(328,354,'bar',panel,'mirror = horizontal')
    swap(356,366,None)
    swap(607,631,None,clock)
    swap(632,643,None,clock)
    swap(647,781,None,clock)
    swap(784,1184,None,clock)
    rows[647]=instrument()+rows[647]
    patch(222,238,lambda s:gate(s,neg(clock)))
    save()
    load('topbar')
    swap(282,305,'bar')
    swap(306,316,None)
    # Keep the top bar clear above open panels.
    for n in range(1,585):
        if rows[n].strip()=='textbox = {':
            j=next(j for j in range(n+1,n+35) if rows[j].strip()=='}')
            patch(n,j,lambda s:newtext(s,panel,True))
    save()
    load('block_windows')
    swap(110,126,'sheet')
    for n in [147,171,779]:swap(n,n,None)
    rows[147]+=surface('header')
    rows[779]+='widget = { size = { 100% 92 } position = { 0 76 } alwaystransparent = yes '+surface("header")+' }\n'
    swap(355,358,'plane',panel,'margin_top = -84')
    swap(360,376,None)
    patch(384,390,lambda s:gate(s,neg(panel))+surface('header'))
    swap(773,776,'plane')
    swap(822,845,'bar')
    swap(846,855,None)
    for a,b in [(149,164),(399,419),(881,894)]:patch(a,b,newtext)
    save()
    load('tech_tree')
    rows[51]+=surface("strip",panel,'alpha = 0.78')
    for a,b in [(69,76),(77,85),(262,271),(273,281),(1018,1036)]:
        patch(a,b,newtext)
    known='Technology.HasResearchedTech(GetPlayer.Self)'
    rows[992]+=face('node',f'And({panel},Not({known}))')+face('known',f'And({panel},{known})')
    for n in range(1004,1017):
        if 'visible = ' in rows[n]:
            rows[n]=re.sub(r'visible = "\[(.*)\]"',lambda m:show('And('+neg(panel)+','+m[1]+')'),rows[n])
    for a,b in [(1042,1047),(818,825)]:
        patch(a,b,lambda s:gate(s,neg(panel))+face('base_3',panel,'size = { 180 180 } parentanchor = vcenter'))
    patch(746,754,lambda s:s.replace('visible = "[TechTreeLine.GetTargetTech.HasResearchedTech(GetPlayer.Self)]"',
        show(f'And({neg(panel)},TechTreeLine.GetTargetTech.HasResearchedTech(GetPlayer.Self))'))+
        s.replace('visible = "[TechTreeLine.GetTargetTech.HasResearchedTech(GetPlayer.Self)]"',
        show(f'And({panel},TechTreeLine.GetTargetTech.HasResearchedTech(GetPlayer.Self))')).replace(
        'gfx/interface/tech_tree/tech_line_research_done.dds',tex('link')))
    for a,b in [(467,473),(474,480),(481,487)]:
        rows[b-2]=re.sub(r'visible = "\[(.*)\]"',lambda m:show('And('+neg(panel)+','+m[1]+')'),rows[b-2])
    save()
    load('outliner')
    rows[16]+=face('active')
    rows[39]+=face('band')
    swap(70,74,'sheet',panel,'alpha = 0.88')
    swap(97,109,'sheet',panel,'alpha = 0.85')
    save()
    load('outliner_framework')
    rows[176]+=face('band',panel,'size = { 100% 100% } alpha = 0.73')
    patch(189,207,newtext)
    save()
    load('tooltip')
    for a,b in [(16,44),(68,88),(106,112)]:
        swap(a,b,'sheet')
    for a,b in [(45,52),(114,121),(519,522)]:
        swap(a,b,None)
    for a,b in [(475,499),(847,857)]:
        swap(a,b,None)
        rows[b]+=face('band',panel,'position = { 3 3 } size = { 99% 53 } alpha = 0.68')
    for a,b in [(555,569),(576,589),(868,879)]:patch(a,b,newtext)
    save()
    load('notifications')
    swap(565,592,None)
    swap(594,623,None)
    swap(639,648,'sheet',panel,'margin = { 12 10 }')
    swap(665,674,None)
    rows[674]+='background = { '+show(panel)+' '+image('active')+' margin = { 0 2 } }\n'
    save()
    load('topfrontend')
    rows[818]+=layers('key',nav,'icon','size = { 100% 100% } alwaystransparent = yes')
    save()
    load('shared/tab_bars')
    for n in range(68,317):
        if rows[n].strip()=='textbox = {':
            j=next(j for j in range(n+1,n+14) if rows[j].strip()=='}' and 'tab_text_properties' in rows[j-1])
            patch(n,j,newtext)
        if '_button_icon"' in rows[n]:
            is_active='using = selected_tabs' in ''.join(rows[n-12:n])
            rows[n]=face('active' if is_active else 'band')+rows[n]
    save()
    load('lens_toolbar')
    # Retain the four stock button blocks and their actions for keyboard navigation.
    curved='widget = { size = { 308 95 } '+show(spatial)+'\n'
    for j in range(4):
        begin=71+20*j
        section=''.join(rows[begin:begin+19])
        section=re.sub(r'name = "tutorial_highlight_', 'name = "itf_orbit_',section)
        curved+=section.replace('container = {',f'container = {{ position = {{ {j*77} {21 if j in (0,3) else 0} }}',1)
    patch(68,150,lambda s:gate(s,neg(spatial))+'\n'+curved+'}\n')
    save()
    for name in ('shared/defaults','shared/button_icons','information_panel_bar'):
        load(name)
        save()



