"""Dynamic flat-map themes for the local companion. No game texture pixels are copied."""
import struct
import numpy as np

def dds(path,pixels):
    h,w,_=pixels.shape
    count=max(h,w).bit_length()
    expected=128+sum(4*max(w>>j,1)*max(h>>j,1) for j in range(count))
    header=[124,0x2100f,h,w,4*w,0,count]+[0]*11+[32,65,0,32,0xff0000,0xff00,0xff,0xff000000,0x401008,0,0,0,0]
    with path.open('wb') as out:
        out.write(b'DDS '+struct.pack('<31I',*header))
        for _ in range(count):
            out.write(pixels.tobytes())
            if h>1:
                pixels=(pixels[:h//2*2:2].astype('uint16')+pixels[1:h:2]+1)//2
            if w>1:
                pixels=(pixels[:,:w//2*2:2].astype('uint16')+pixels[:,1:w:2]+1)//2
            pixels=pixels.astype('uint8')
            h,w,_=pixels.shape
    assert path.stat().st_size==expected,path

def ocean(i):
    # Every longitude-dependent wave closes on the dateline.
    w,h=4096,1808
    y,x=np.ogrid[:h,:w]
    x=x.astype('float32')+.5
    y=y.astype('float32')+.5
    u=x*(2*np.pi/w)
    v=(y-h/2)*(2*np.pi/w)
    def dist(z,d):return abs((z+d/2)%d-d/2)
    def ink(r,b=1.0):return np.clip(1.1-r/b,0,1)
    dx,dy=dist(x,128),dist(y-h/2,128)
    a=np.sin(5*u+v*6+np.sin(8*v-u))+np.cos(11*v-3*u+np.sin(6*u+2*v))*.66
    a+=.22*np.cos(12*u+9*v+np.sin(23*v))+.1*np.sin(17*u-27*v)
    light=np.exp(-v*v*1.1)
    mark=ink(np.minimum(dx+np.maximum(0,dy-8),dy+np.maximum(0,dx-8)),1.6)
    if i==1:
        base,glow,line=(13,45,48),(11,40,38),(70,150,118)
        pat=.25*ink(np.minimum(dx,dy),2)+.14*ink(dist(y,6),1.5)+.72*mark
        pat+=.36*ink(dy,5)*ink(dist(x,16),1.7)
    elif i==2:
        base,glow,line=(22,21,56),(8,50,63),(70,157,201)
        pat=.16*ink(np.minimum(dx,dy),1.9)+.65*mark
        pat+=.24*ink(dist(x,32)+dist(y-h/2,32),3.0)
        pat+=.085*ink(dist(a,.32),.058)
    elif i==3:
        base,glow,line=(9,23,53),(5,43,57),(90,177,214)
        r=np.hypot(dist(x,1024),dist(y-h/2,1024))
        pat=.18*ink(dist(r,128),2)+.6*ink(dist(r,128),6)*ink(dist(np.arctan2(dist(x,1024),dist(y-h/2,1024))*r,32),1.7)
        pat+=.11*ink(dist(a,.21),.045)+.55*ink(dx+dy,4)
    else:
        base,glow,line=(25,15,45),(39,21,53),(228,157,105)
        wave=a+.17*np.cos(15*u+7*v)
        pat=.17*ink(dist(wave,.27),.06)+.6*ink(dx+dy,4)
        pat+=.32*ink(dist(wave,.54),.07)*ink(dist(x,16),1.8)
    out=np.empty((h,w,4),'uint8')
    out[:,:,3]=255
    for k in range(3):
        out[:,:,2-k]=np.clip(base[k]+glow[k]*(.16+.60*light+.16*a)+line[k]*pat,0,255)
    return out


def rim(i):
    # Slim instrument strip over the gap between the world and both table meshes.
    y,x=np.ogrid[:64,:4096]
    ink=np.array([(93,228,179),(143,139,255),(93,196,245),(251,176,120)][i-1])
    base=np.array([(8,34,37),(16,15,47),(11,26,54),(31,16,39)][i-1])
    a=abs(y-31.5)
    v=np.where(a>27,.27,.0)+np.where(a>30,.28,0.)
    v=v+np.where((x%16<2)&(a<np.where(x%128<2,19,6)),.39,0.)
    v+=np.where((abs(x%256-128)+a<10),.44,0.)
    out=np.empty((64,4096,4),'uint8')
    out[:,:,:3]=(base+(ink-base)*v[:,:,None])[:,:,::-1]
    out[:,:,3]=255
    return out

def build(root,game,levels):
    folder='gfx/map/textures'
    target=root/folder
    target.mkdir(exist_ok=True,parents=True)
    settings=(game/folder/'maptextures.settings').read_text(encoding='utf-8-sig')
    assert '"flatmap.dds"' in settings and '"flatmap_overlay.dds"' in settings
    dds(target/'itf_clean.dds',np.zeros((64,64,4),'uint8'))
    definitions=[]
    meshes=[]
    meshdir='gfx/models/papermap'
    (root/meshdir/'itf').mkdir(exist_ok=True,parents=True)
    names={'simp_chinese':[], 'english':[]}
    def theme(key,category,test,cn,en,extra=''):
        definitions.append(f'''{key} = {{
    category = {category}_theme
    {extra}
    dynamic_weight = {{ value = 0 if = {{ limit = {{ {test} = yes }} add = 1000 }} }}
}}''')
        names['simp_chinese'].append(f' {key}: "走向未来 · {cn}"\n {key}_desc: "在动态主题下跟随科技进度切换。选择此项可固定为{cn}。"')
        names['english'].append(f' {key}: "ITF · {en}"\n {key}_desc: "Follows research in dynamic mode. Select to lock this appearance."')
    for i,(cn,en,_) in enumerate(levels,1):
        dds(target/f'itf_ocean_{i}.dds',ocean(i))
        name=f'itf_map_{i}.settings'
        text=settings.replace('"flatmap.dds"',f'"itf_ocean_{i}.dds"').replace('"flatmap_overlay.dds"','"itf_clean.dds"')
        (target/name).write_text(text,encoding='utf-8-sig')
        dds(root/meshdir/f'itf/rim_{i}.dds',rim(i))
        parts=[f'papermap_textures_file = "{folder}/{name}"']
        for end in ('top','bottom'):
            ref='papermap_extension_'+end
            key=f'itf_rim_{i}_{end}'
            src=(game/meshdir/(ref+'.asset')).read_text(encoding='utf-8-sig').split('entity =')[0]
            assert ref+'.dds' in src and ref+'_mesh' in src
            meshes.append(src.replace(ref+'_mesh',key).replace(ref+'.dds',f'itf/rim_{i}.dds'))
            parts.append(f'map_object = {{ pdxmesh = "{key}" locator = "{ref}_locator" }}')
        theme(f'itf_papermap_{i}','papermap',f'itf_phase_{i}',cn+'地图',en+' map','\n    '.join(parts))
    (root/meshdir/'itf_rims.asset').write_text('\n'.join(meshes),encoding='utf-8-sig')
    for part in ['1','2','3','4','cloth']:
        theme('itf_clear_'+part,'table_asset_'+part,'itf_hud_panel','清空桌饰' if part!='cloth' else '移除桌布','Clear desk' if part!='cloth' else 'Remove cloth')
    for path,content in [('common/themes/itf_maps.txt','\n'.join(definitions))]+[
        (f'localization/{lang}/itf_maps_l_{lang}.yml','l_'+lang+':\n'+'\n'.join(entries)) for lang,entries in names.items()]:
        out=root/path
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(content+'\n',encoding='utf-8-sig')

