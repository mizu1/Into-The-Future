"""Two remotely operated cavalry units. No autonomous formation."""
def build_icons():
    import base64,os
    from pathlib import Path
    from itf_icons import dds,render,root,sync_playwright
    def art(slug):
        if slug=='uav':
            body='''<g transform="rotate(-14 128 132)">
            <path fill="#566c68" d="M32 153L105 109L121 81L129 45L139 70L142 102L234 145L238 156L146 129L145 155L170 173L169 181L135 174L126 185L118 172L83 181L81 173L111 151L110 132L20 167Z"/>
            <path fill="#ced7c3" d="M22 161L110 107L125 52L131 42L137 57L143 105L234 145L233 150L140 119L129 163L113 120Z"/>
            <path fill="#83978b" d="M129 55L138 106L133 148L123 148L119 111Z"/>
            <path fill="#244345" d="M120 96L127 75L135 95L134 112L122 114Z"/>
            <path d="M89 127L89 144M161 117L163 136M60 143L61 154M190 130L193 142" stroke-width="7"/>
            <path stroke="#f3af59" d="M39 153L54 144M207 136L224 143M126 87L130 82"/>
            <path d="M101 158L149 172M125 164L124 175" stroke-width="3"/></g>'''
        else:
            body='''<path fill="#394b48" d="M37 150L76 125L197 135L223 161L204 191L147 205L52 190Z"/>
            <path fill="#192c2c" d="M34 156L52 142L160 151L174 174L142 204L54 189Z"/>
            <g fill="#75827a" stroke-width="5">'''+''.join(f'<circle cx="{58+i*22}" cy="{164+i*3}" r="12"/>' for i in range(5))+'''</g>
            <path fill="#657568" d="M28 150L48 118L99 103L184 109L229 150L214 164L149 171L139 161Z"/>
            <path fill="#adba9b" d="M48 118L98 101L183 108L139 130Z"/>
            <path fill="#354b49" d="M139 130L183 108L229 150L149 159Z"/>
            <path stroke-width="9" d="M123 91L222 69"/>
            <path stroke="#bec6ac" stroke-width="3" d="M125 88L222 66"/>
            <path fill="#879781" d="M62 111L75 83L117 73L148 85L158 108L129 119Z"/>
            <path fill="#334e4a" d="M115 75L148 85L158 108L128 116L121 93Z"/>
            <path stroke-width="2" d="M88 85L77 33M96 84L94 48"/>
            <rect fill="#2f4647" x="110" y="56" width="30" height="22" rx="5"/>
            <circle fill="#f6b754" cx="130" cy="66" r="6"/>
            <path stroke="#ffdea1" d="M160 146L176 144M198 139L211 138M73 129L84 137L95 131"/></g>'''
            body='<g>'+body
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 256 256">
            <defs><radialGradient id="wash"><stop stop-color="#526e74" stop-opacity=".85"/><stop offset="1" stop-color="#182d32" stop-opacity="0"/></radialGradient></defs>
            <circle fill="url(#wash)" cx="128" cy="128" r="127"/>
            <g fill="none" stroke="#a2c1be" opacity=".55"><circle cx="128" cy="128" r="88" stroke-dasharray="3 4"/><circle cx="128" cy="128" r="82"/><path d="M26 128H230M128 24V232"/></g>
            <g stroke="#112629" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>'''
    with sync_playwright() as w:
        b=w.chromium.launch(executable_path=os.environ.get('ITF_CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe'))
        page=b.new_page()
        for slug,*_ in UNITS:
            raw=base64.b64decode(page.evaluate(render,[art(slug),512]))
            (root/'gfx/itf'/('combat_unit_type_itf_'+slug+'.dds')).write_bytes(dds(512,raw))
        b.close()

UNITS = [
 ('uav','无人机','Drone Detachment','itf_drone','itf_microprocessor',95,64,42,0.36,6,
  {'itf_uav':4,'itf_computers':1,'radios':2,'ammunition':2,'oil':1,'itf_software':1},
  '以无人机侦察和支援快速推进，防守较弱。无人侦察与微处理器研究完成后可用。'),
 ('remote','遥控机器人','Remote-Controlled Robots','itf_remote_armor','itf_industrial_arm',115,73,65,0.23,4,
  {'itf_robots':5,'itf_computers':2,'radios':2,'ammunition':3,'oil':2,'itf_software':1},
  '遥控地面平台负责推进和据守。需要遥控装甲与工业机械臂。'),
]
def generate(emit,section,one,label,zh):
    units=''
    keys=[]
    for slug,cn,en,primary,other,capacity,attack,defense,occupation,loss,upkeep,description in UNITS:
        key='combat_unit_type_itf_'+slug
        keys.append(key)
        label(key,cn,en)
        label(key+'_desc',description+'编入骑兵，由人员操控，内战中按原版规则分配。',
              'A remotely operated cavalry unit. Follows normal civil war rules.')
        zh[primary+'_desc']+='\n配合'+zh[other]+'可组建骑兵编制的'+cn+'。'
        zh[other+'_desc']+='\n配合'+zh[primary]+'可组建'+cn+'。'
        cost='\n'.join('goods_input_'+name+'_add = '+str(q) for name,q in upkeep.items())
        units+=section(key,f'''group = combat_unit_group_cavalry
max_manpower = 1000
supply_capacity = {capacity}
unlocking_technologies = {{ {primary} }}
can_build = {{ has_technology_researched = {other} }}
'''+section('upkeep_modifier',cost)+section('battle_modifier',f'''unit_offense_add = {attack}
unit_defense_add = {defense}
unit_morale_loss_add = {loss}
unit_occupation_mult = {occupation}
unit_naval_invasion_efficiency_mult = -0.25''')+
            one('combat_unit_image','texture = "gfx/itf/'+key+'.dds"'))
    units+=section('INJECT:combat_unit_type_light_tanks',one('upgrades',' '.join(keys)))
    emit('combat_unit_types',units,'zz_itf_cavalry')

if __name__=='__main__':
    build_icons()
