"""Stable mapping from event IDs to atlas cells (row-major)."""
import re

SCENES = {
    **{f'itf_ai_events.{i}': i for i in range(1,8)},
    'itf_abundant_depression.1': 8,
    'itf_mandate.1': 9, 'itf_mandate.2': 10, 'itf_currency.1': 11,
    **{f'itf_liability_events.{i}': i+9 for i in range(3,13)},
}

def illustrate(text):
    def scene(m):
        key=m[1]
        if key not in SCENES:
            return m[0]
        body,n=re.subn(r'event_image = \{ video = "[^"]+" \}',
            'event_image = { texture = "gfx/itf/story_%s.dds" }'%SCENES[key],m[0])
        assert n==1,key
        return body
    return re.sub(r'^(itf_\w+\.\d+) = \{.*?^\}',scene,text,flags=re.M|re.S)

def verify_triggers(events,actions,movements,data):
    """Check the actual nesting, not just the presence of each technology."""
    def contents(source,marker):
        tail=source.split(marker+' = {',1)[1]
        depth=1
        for i,ch in enumerate(tail):
            depth+=(ch=='{')-(ch=='}')
            if depth==0:
                return tail[:i]
        raise AssertionError(marker)

    def check(block,expected):
        # Direct children of trigger or limit are conjunctive. Ignore nested
        # requirements (notably OR blocks) when comparing the required techs.
        while '{' in block:
            reduced=re.sub(r'\{[^{}]*\}','',block)
            assert reduced!=block
            block=reduced
        assert set(re.findall(r'has_technology_researched\s*=\s*itf_(\w+)',block))==set(expected.split()),block

    for i,techs in enumerate(('foundation_model','internet','autonomous_science',
            'autonomous_science general_robot','autonomous_science knowledge',
            'general_robot','foundation_model cloud'),1):
        key=f'itf_ai_events.{i}'
        check(contents(contents(events,key),'trigger'),techs)
        check(contents(actions.split('id = '+key+' ',1)[0].rsplit('if = {',1)[1],'limit'),techs)

    depression=data['events/itf_abundant_depression.txt'].decode('utf-8-sig')
    for choice,kind,techs in [('a','income','post_work social_dividend'),
                              ('c','services','welfare_state rights social_dividend')]:
        option=contents(depression.split('name = itf_abundant_depression.1.'+choice,1)[1],'trigger')
        creation=contents(contents(movements,'movement_itf_basic_'+kind),'creation_trigger')
        for block in (option,creation):
            check(block,techs)
        assert contents(option,'OR').split()==contents(creation,'OR').split()
