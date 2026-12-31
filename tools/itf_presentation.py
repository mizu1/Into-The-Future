"""Build a local, player-specific audiovisual companion. Never staged for Workshop."""
import json
from pathlib import Path
from itf_score import sources, root, game, dest

# Highest satisfied milestone wins even when the player skipped a side branch.
levels=[
 ('数字化','Digital','computer industrial_control'),
 ('赛博化','Cybernetic','flexible_manufacturing internet'),
 ('后人类','Posthuman','foundation_model autonomous_compute'),
 ('超越递归','Beyond Recursion','agi autonomous_science')]

def write(path,s):
    f=root/path
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(s.strip()+'\n',encoding='utf-8-sig')

def tier(i):
    return f'itf_phase_{i} = yes'

def triggers():
    tr=sg=''
    for i,(_,_,keys) in enumerate(levels,1):
        require=' '.join('has_technology_researched = itf_'+k for k in keys.split())
        tr+=f'itf_reached_{i} = {{ {require} }}\n'
    for i in range(5):
        above=' '.join(f'itf_reached_{n} = yes' for n in range(i+1,5))
        conditions=(f'itf_reached_{i} = yes ' if i else '')+('NOR = { '+above+' }' if above else '')
        tr+=f'itf_phase_{i} = {{ {conditions} }}\n'
        sg+=f'itf_theme_{i} = {{ scope = country is_valid = {{ {tier(i)} }} }}\n'
    write('common/scripted_triggers/itf_phase.txt',tr)
    write('common/scripted_guis/itf_theme.txt',sg)

def tracks():
    src=(game/'music/music.txt').read_text(encoding='utf-8-sig')
    assert src.count('mood = yes')==20 and 'is_valid' not in src
    write('music/music.txt',src.replace('mood = yes','mood = yes\n\tis_valid = { itf_phase_0 = yes }'))
    tracks=''
    cats=''
    loc=[{},{}]
    for i,(cn,en,_) in enumerate(levels,1):
        cat=f'itf_phase_album_{i}'
        entries=[]
        for lang,title in enumerate((cn,en)):
            loc[lang][cat]=('走向未来 · ' if lang==0 else 'ITF · ')+title
            loc[lang]['itf_phase_name_'+str(i)]=title
        for n,f in enumerate(sources,1):
            key=f'itf_{i}_{n:02}'
            entries.append('"'+key+'"')
            title=f.stem.split(' - ',2)[-1]
            for lang,tag in enumerate((cn,en)):loc[lang][key]=title+'  /  '+tag
            tracks+=f'''{key} = {{
    music = "file:/music/{key}.ogg"
    name = "{key}"
    mood = yes
    is_valid = {{ {tier(i)} }}
    weight = {{ value = 200 }}
    pause_factor = 25
    can_be_interrupted = yes
}}
'''
        cats+=f'category = {{ id = "mx_category_itf_0{i}" name = "{cat}" tracks = {{ {" ".join(entries)} }} }}\n'
    for k,t in [('person','I Really Want to Stay at Your House'),('crisis','Let You Down')]:
        key='itf_'+k
        for table in loc: table[key]=t
        tracks+=f'''{key} = {{
    music = "file:/music/{key}.ogg"
    name = "{key}"
    mood = no
    can_be_interrupted = yes
}}
'''
    write('music/itf_tracks.txt',tracks)
    write('music/music_player_categories/itf_albums.txt',cats)
    for lang,table in zip(['simp_chinese','english'],loc):
        write(f'localization/{lang}/itf_score_l_{lang}.yml','l_'+lang+':\n'+''.join(f' {k}: "{v}"\n' for k,v in table.items()))

def cues():
    # All flags are per country. No track in a menu or on opening a saved game.
    # Attach to the actual event; weekly country pulses do not exist in 1.15.
    from start_itf import sync_story
    sync_story(root)
    body='''on_law_activated = { on_actions = { itf_score_person } }
itf_score_person = {
    trigger = { type = law_type:law_itf_person }
    effect = { owner = {
        if = {
            limit = { is_player = yes NOT = { has_variable = itf_played_person } }
            set_variable = itf_played_person
            set_variable = { name = itf_score_story days = 120 }
            play_music_cue = itf_person
        }
    } }
}
on_acquired_technology = { on_actions = { itf_score_transition } }
itf_score_transition = {
    trigger = { is_player = yes NOT = { has_variable = itf_in_method_check } }
    effect = {
'''
    for i in [4,3,2,1]:
        body+=f'''        if = {{
            limit = {{ {tier(i)} NOT = {{ has_variable = itf_played_phase_{i} }} }}
            set_variable = itf_played_phase_{i}
            if = {{
                limit = {{ NOT = {{ has_variable = itf_score_story }} }}
                play_music_cue = itf_{i}_01
            }}
        }}
'''
    write('common/on_actions/itf_score.txt',body+'    }\n}\n')

def build():
    assert len(sources)==20
    meta=root/'.metadata/metadata.json'
    meta.parent.mkdir(exist_ok=True,parents=True)
    meta.write_text(json.dumps(dict(name='Into The Future | Local Score & HUD',id='',version='1.0.0',
                    supported_game_version='1.15.*',short_description='Local adaptive music and interface for Into The Future.',
                    tags=[],relationships=[],game_custom_data={'multiplayer_synchronized':True}),indent=2),encoding='utf8')
    triggers()
    tracks()
    cues()
    import itf_hud
    itf_hud.build(root,game,levels)
    print(root)

if __name__=='__main__':build()
