"""Use native visible layers. Jomini texture bindings require texture objects, not strings."""
import re

def decorate(s,name):
    from itf_skin import panel,clock,nav,layers,show,neg,tex,gate
    def alt(match):
        old,key=match.group(),match[1]
        if key=='lens_toolbar_bg':
            return gate(old,neg(nav))+layers('dock',nav,'icon','size = { 460 80 } parentanchor = bottom|hcenter alwaystransparent = yes')
        if key.startswith('sidebar_skin_bg_'):
            return gate(old,neg(nav))
        if key=='paused_symbol':
            return gate(old,neg(clock))+layers('halt',clock,'icon','size = { 100% 100% } alwaystransparent = yes')
        new=re.sub(r'texture = "[^"]+"',f'texture = "{tex(key)}"',old)
        new=re.sub(r'name = \w+','',new)
        return gate(old,neg(panel))+gate(new,panel)
    if name in ('gui/topbar.gui','gui/lens_toolbar.gui','gui/information_panel_bar.gui','gui/timemanip.gui'):
        # These icon definitions have only scalar fields and vector sizes.
        s=re.sub(r'\bicon = \{(?:[^{}]|\{[^{}]*\})*?texture = "gfx/interface/(?:icons/topbar/|main_hud/)(bureaucracy_icon|authority_icon|influence_icon|income_power_icon|convoys|paused_symbol|sidebar_skin_bg_\d|lens_toolbar_bg)\.dds"(?:[^{}]|\{[^{}]*\})*?\}',alt,s)
    if name=='gui/shared/defaults.gui':
        s=s.replace('name = wood\n','name = wood\n'+show(neg(nav))+'\n')
        anchor='button_icon_properties = {}'
        pos=s.index(anchor,s.index('type button_icon_round = button'))
        # Preserve the button, sound, tooltip, click and hover animation nodes.
        s=s[:pos]+layers('key',nav,'icon','size = { 100% 100% } alwaystransparent = yes')+'\n'+s[pos:]
    if name in ('gui/information_panel_bar.gui','gui/lens_toolbar.gui','gui/shared/button_icons.gui'):
        def symbol(m):
            old,k=m.groups()
            if k not in ('back','close','powerblocs') and not k.endswith(('_btn','_lens_button')):return m.group()
            return old+' '+show(neg(nav))+' }\nicon = { size = { 100% 100% } alwaystransparent = yes '+show(nav)+' texture = "'+tex(k)+'" }'
        s=re.sub(r'(blockoverride "(?:icon|icon_texture)"\s*\{\s*texture = "gfx/interface/[^"]+/([\w]+)\.dds")\s*\}',symbol,s)
    return s

