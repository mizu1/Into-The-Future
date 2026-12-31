"""Local theme overlays for the installed game GUI. No change to input bindings."""
import base64,math,os,struct
from itf_skin_art import assets, pixel_font, colors as themes
from playwright.sync_api import sync_playwright

def svg(i,w,h,kind):
    a,b,bg,_=themes[i-1]
    art=f'''<defs><linearGradient id="wash" x2="1" y2="1"><stop stop-color="{bg}"/>
    <stop offset=".62" stop-color="{bg}"/><stop offset="1" stop-color="{b}" stop-opacity=".26"/></linearGradient></defs>
    <rect width="{w}" height="{h}" fill="url(#wash)"/>'''
    if i==1:
        for x in range(0,w,16):
            art+=f'<path d="M{x} 0v{h}" stroke="{a}" opacity=".08"/>'
        for y in range(0,h,8):
            art+=f'<path d="M0 {y}h{w}" stroke="{a}" opacity=".08"/>'
    if i==2:
        for x in range(-w,w*2,40):
            art+=f'<path d="M{w*.5+x*.25} 0L{x} {h}" stroke="{b}" opacity=".15"/>'
        for y in range(0,h,10):
            art+=f'<path d="M0 {y}H{w}" stroke="{b}" opacity=".1"/>'
    if i in (3,4):
        for j in range(19):
            d=' '.join(f'{x},{(h*.5+h*.22*math.sin((x+j*6)*.017)+h*.16*math.sin(x*.038+j*.16)+h*.018*(j-9)):.1f}' for x in range(0,w+4,4))
            art+=f'<polyline points="{d}" stroke="{a if j<10 else b}" fill="none" opacity=".14"/>'
    art+=f'<path d="M0 1H{w}M0 {h-2}H{w}" stroke="{a}" opacity=".6" stroke-width="2"/>'
    if kind=='album':
        for k in range(34):
            r=44+4.4*k
            art+=f'<circle cx="400" cy="224" r="{r}" fill="none" stroke="{a if k%4 else b}" stroke-width="{1 if k%5 else 3}" stroke-dasharray="{18+k*2} {7*i}" opacity=".68"/>'
        art+=f'<circle cx="400" cy="224" r="48" fill="{bg}" stroke="{b}" stroke-width="4"/><text x="400" y="242" fill="{a}" font-family="Georgia" font-size="54" text-anchor="middle">{["I","II","III","IV"][i-1]}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{art}</svg>'

def generate_assets(root):
    with sync_playwright() as pl:
        browser=pl.chromium.launch(executable_path=os.environ.get('ITF_CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe'))
        page=browser.new_page()
        def images():
            for i in range(1,5):
                yield f'gfx/interface/illustrations/music_player/itf_phase_album_{i}.dds',800,448,svg(i,800,448,'album')
            for name,w,h,art in assets():
                folder='gfx/models/papermap/itf' if name.startswith('table_') else 'gfx/itf_hud'
                yield f'{folder}/{name}.dds',w,h,f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{art}</svg>'
        for target,w,h,pic in images():
                pixels=base64.b64decode(page.evaluate("""async ([svg,w,h])=>{
                  const c=document.createElement('canvas');c.width=w;c.height=h;
                  const img=new Image();img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
                  await img.decode();let ctx=c.getContext('2d');ctx.drawImage(img,0,0);
                  let data='',v=ctx.getImageData(0,0,w,h).data;
                  for(let k=0;k<v.length;k+=4){let r=v[k];v[k]=v[k+2];v[k+2]=r}
                  for(let k=0;k<v.length;k+=8192)data+=String.fromCharCode(...v.subarray(k,k+8192))
                  return btoa(data)
                }""",[pic,w,h]))
                out=root/target
                out.parent.mkdir(parents=True,exist_ok=True)
                header=[124,0x100f,h,w,w*4,0,0]+[0]*11+[32,65,0,32,0xff0000,0xff00,0xff,0xff000000,0x1000,0,0,0,0]
                assert len(pixels)==w*h*4
                out.write_bytes(b'DDS '+struct.pack('<31I',*header)+pixels)
        browser.close()


def build(root,game,levels):
    import itf_skin
    generate_assets(root)
    pixel_font(root)
    itf_skin.build(root,game)
    build_tables(root,game,levels)
    import itf_maps
    itf_maps.build(root,game,levels)

def build_tables(root,game,levels):
    """Reference the installed table geometry. Only the new surface is local."""
    defs=[]
    strings={'simp_chinese':[], 'english':[]}
    assets=[]
    folder='gfx/models/papermap'
    for i,(cn,en,_) in enumerate(levels,1):
        key=f'itf_table_{i}'
        choices=[]
        for end in ('top','bottom'):
            ref=f'papermap_table_{end}'
            mesh=(game/folder/(ref+'.asset')).read_text(encoding='utf-8-sig').split('entity =')[0]
            mesh=mesh.replace(ref+'_mesh',key+'_'+end).replace('table_texture_diffuse.dds',f'itf/table_{i}.dds')
            assets.append(mesh)
            choices.append(f'map_object = {{ pdxmesh = "{key}_{end}" locator = "{ref}_locator" }}')
        defs.append(f'''{key} = {{
    category = table_top_theme
    {choices[0]}
    {choices[1]}
    dynamic_weight = {{ value = 0 if = {{ limit = {{ itf_phase_{i} = yes }} add = 1000 }} }}
}}''')
        strings['simp_chinese'].append(f' {key}: "走向未来 · {cn}"\n {key}_desc: "{cn}阶段的地图桌面。"')
        strings['english'].append(f' {key}: "ITF · {en}"\n {key}_desc: "Map table for the {en} era."')
    (root/folder/'itf_table.asset').write_text('\n'.join(assets),encoding='utf-8-sig')
    (root/'common/themes').mkdir(exist_ok=True)
    (root/'common/themes/itf_tables.txt').write_text('\n'.join(defs),encoding='utf-8-sig')
    for lang,entries in strings.items():
        (root/f'localization/{lang}/itf_tables_l_{lang}.yml').write_text('l_'+lang+':\n'+'\n'.join(entries),encoding='utf-8-sig')
