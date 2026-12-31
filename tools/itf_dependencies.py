"""Compile cross-tab research and bootstrap the supply chain from first methods."""
import collections
from functools import lru_cache

def bridge(cat,t):
    return 'itf_'+cat+'_'+t.removeprefix('itf_')

def emit_bridges(categories,dag,emit,section,label,zh,en,loc,eras):
    targets=collections.defaultdict(list)
    for child,cat in categories.items():
        if not child.startswith('itf_'): continue
        for parent in dag[child]:
            assert eras[parent]<=eras[child],(child,parent)
            if categories[parent]!=cat:
                targets[cat,parent].append(child)
    fx=markers=''
    for (cat,t),children in targets.items():
        k=bridge(cat,t)
        tab={'production':'生产','society':'社会','military':'军事'}[categories[t]]
        name=zh.get(t,loc.get(t))
        eng=en.get(t,t.replace('_',' ').title())
        label(k,name+'（'+tab+'）',eng+' ('+categories[t]+')')
        label(k+'_desc','在'+tab+'页完成「'+name+'」后自动满足。','Automatically granted by '+eng+'.')
        art=t if t.startswith('itf_') else children[0]
        markers+=section(k,f'''era = era_{max(6,eras[t])}
category = {cat}
texture = "gfx/itf/{art}.dds"
can_research = no
ai_weight = {{ value = 0 }}''')
        fx+=section('if',f'''limit = {{
    has_technology_researched = {t}
    NOT = {{ has_technology_researched = {k} }}
}}
add_technology_researched = {k}''')
        for child in children:
            zh[child+'_desc']+='\n还需完成'+tab+'科技「'+name+'」。'
            en[child+'_desc']+='\nAlso requires '+eng+' ('+categories[t]+').'
        if t.startswith('itf_'):
            zh[t+'_desc']+='\n参与解锁：'+'、'.join(zh[x] for x in children)+'。'
    assert len(targets)==len({bridge(*x) for x in targets})
    emit('technology/technologies',markers,'zz_itf_dependencies')
    return fx

def supply_checker(P,ids,dag,buildings,listing,pmdefs):
    # Use starter lines rather than upgrades, so advanced products never
    # require their own output. Imports and actual local supply are separate.
    first={item:k for k in ('C1','D1','R1','K1','A0','U1','SW1','UA1') for item in P[k]['O']}
    vanilla={'电力':'electrical_generation','电话':'telephone','无线电':'radio',
             '汽车':'combustion_engine','发动机':'atmospheric_engine',
             '蒸汽船':'gantry_cranes','橡胶':'rubber_mastication','肥料':'intensive_agriculture','炸药':'intensive_agriculture'}
    factory={P[k]['b']:k for k in buildings}
    @lru_cache(None)
    def ancestors(t):
        return {t}.union(*(ancestors(x) for x in dag[t]))
    @lru_cache(None)
    def needs(k):
        a=P[k]
        req={ids[t] for t in a['t'].split('+')}
        if a['b'] in factory and factory[a['b']]!=k:
            req.update(needs(factory[a['b']]))
        for item,qty in a['I'].items():
            if qty<=0: continue
            if item in first: req.update(needs(first[item]))
            if item in vanilla: req.add(vanilla[item])
        return req
    def complete(k,techs,keep):
        want=needs(k).copy()
        for anchor in keep:
            if anchor.startswith('pm_itf_'):
                want.update(needs(anchor[7:].upper()))
            else:
                want.update(listing(pmdefs[anchor],'unlocking_technologies'))
        have=set().union(*(ancestors(t) for t in techs))
        missing=want-have
        extra=sorted(t for t in missing if not any(t in ancestors(u) for u in missing-{t}))
        assert want<=have.union(*(ancestors(t) for t in extra)),k
        return extra
    return complete

