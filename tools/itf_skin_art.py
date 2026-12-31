"""Draw the stage-specific instruments, navigation glyphs and panel surfaces."""
import math

colors=[('#8de7b5','#65c9c6','#07191a','#163331'),
        ('#55f9ef','#b389ff','#0a1023','#231940'),
        ('#a1faff','#95adff','#061326','#173354'),
        ('#edd8ff','#ffad95','#100f20','#32203e')]

def path(d,c,w=1,a=1):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{a}" stroke-linejoin="round"/>'

def circle(x,y,r,c,w=1,a=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width="{w}" opacity="{a}" fill="none"/>'

def rectangle(x,y,w,h,c,a=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" opacity="{a}"/>'

def plate(i,w,h,kind):
    a,b,bg,shade=colors[i-1]
    dark=kind in ('plane','header','sheet')
    corner=0 if dark else [0,12,19,24][i-1]
    stroke=f'M0 0H{w}V{h-corner}L{w-corner} {h}H0Z'
    art=f'''<defs>
    <linearGradient id="glass" x2="1" y2=".28">
        <stop stop-color="{bg}"/><stop offset=".46" stop-color="{shade}"/>
        <stop offset=".82" stop-color="{bg}"/><stop offset="1" stop-color="{shade}"/>
    </linearGradient>
    <pattern id="screen" width="32" height="32" patternUnits="userSpaceOnUse">
    {''.join(rectangle(0,k,32,1,a,.068) for k in range(0,32,4)) if i==1 else ''}
    {path('M0 32V0H32',a,1,.12) if i<=2 else ''}
    {rectangle(2,2,1.5,1.5,a,.30)}</pattern>
    <clipPath id="clip"><path d="{stroke}"/></clipPath></defs><g clip-path="url(#clip)">
    <path d="{stroke}" fill="url(#glass)" opacity="{1 if dark or i==1 else .92}"/>
    {rectangle(0,0,w,h,'url(#screen)',.54 if kind=='plane' else 1)}'''
    if kind=='plane':
        if i>=3:
            for j in range(32):
                art+=f'<ellipse cx="{w*.74}" cy="{h*.48}" rx="{w*.38}" ry="{100+j*7}" transform="rotate({j*3} {w*.74} {h*.48})" fill="none" stroke="{a}" opacity=".054"/>'
        return art+'</g>'
    if kind=='sheet':
        art+=path(f'M1 0V{h}M{w-1} 0V{h}',a,2,.55)
        return art+'</g>'
    if kind=='header' or (i==2 and kind=='strip'):
        if i==1:
            for x in [w*.22,w*.78]:
                art+=path(f'M{x-75} {h*.55}h50l6 -9 6 16 6 -32 6 42 7 -17h55',a,1.6,.65)
                for t in range(34):
                    art+=rectangle(x-68+t*4,h-11,2,7 if t%5==0 else 3,b,.68)
        if i==2:
            for sign in (-1,1):
                for j in range(11):
                    x=w/2+sign*(205+10*j)
                    art+=path(f'M{x} 0l{sign*60} {h*.65}h{sign*500}',b if j<6 else a,1.65,.17+j*.05)
        if i>=3:
            for x in [w*.23,w*.77]:
                for j in range(19):
                    art+=f'<ellipse cx="{x}" cy="{h/2}" rx="{h*1.3}" ry="{h*.29}" transform="rotate({-24+j*2.8} {x} {h/2})" stroke="{a if j<10 else b}" fill="none" opacity=".36"/>'
                art+=circle(x,h/2,6,b,3)+circle(x,h/2,12,a,1)
        art+=path(f'M0 2H{w}',b,2,.52)
    if kind=='dock':
        for k in range(4):
            art+=rectangle(w*.19+k*w*.17,h-4,w*.108,3,a if k<2 else b)
        if i>=3:
            art=f'<path d="M4 77Q230 -69 456 77" stroke="{b}" fill="none" stroke-width="2"/>'
            for j in range(9):
                art+=path(f'M0 80Q230 {-46+j*10} 460 80',a,1,.4)
            return art
    if kind in ('bar','header','strip','dock'):
        art+=path(f'M1 0V{h-1}H{w-corner-1}L{w-1} {h-corner-1}V0',a,1.5,.8)
        art+=rectangle(w*.05,h-3,w*.071,3,a)+rectangle(w*.85,h-3,w*.067,3,b)
    if kind=='time':
        art+=path(f'M{w-64} 8v60M0 79H{w}',a,1,.6)
        if i>=3:
            for j in range(9):
                art+=circle(282,139,102+j*7,b,1,.37)
    return art+'</g>'

# A common 48-unit grid keeps all the menu symbols optically aligned.
glyphs={
'pol_btn':'M8 19L24 9 40 19ZM10 37H38M14 32V22M21 32V22M27 32V22M34 32V22',
'budget_btn':'M10 36H38M12 32V24h4v8M22 32V19h4v13M32 32V13h4v19M10 18l11-6 4 1 9-5',
'production_overview_btn':'M9 36V17l10 7V16l10 8 2-14h5l2 26ZM14 30h4m4 0h4m4 0h4',
'trade_overview_btn':'M10 18H38l-8-8M38 30H10l8 8',
'mil_btn':'M24 9L37 14v9Q36 32 24 39Q12 32 11 23V14ZM17 26l7-7 7 7',
'dip_btn':'M24 9a15 15 0 1 1-.01 0M24 9q-14 15 0 30q14-15 0-30M9 24H39',
'tech_btn':'M18 10h12M21 10v11L11 35q-1 2 3 2H34q4 0 3-2L27 21V10M17 28h14M22 32h2',
'companies_btn':'M10 38V17H21V9H36V38ZM16 22v11M26 14v5m0 3v5m5-13v5m0 3v5',
'society_btn':'M10 12q9-2 14 3q6-5 14-3V34q-9-2-14 3q-5-5-14-3ZM24 15V37',
'pops_btn':'M24 10a6 6 0 1 1-.01 0M14 37q0-12 10-12t10 12M11 17a4 4 0 1 0 0 8M37 17a4 4 0 1 1 0 8M7 35q0-6 6-6M41 35q0-6-6-6',
'journal_btn':'M13 9H36V38H13ZM9 17h7M9 23h7M9 29h7M21 16h10M21 22h10M21 28h5',
'maplist_btn':'M8 14l11-5 11 5 10-5V34l-10 5-11-5-11 5ZM19 9V34M30 14V39',
'powerblocs':'M24 8l15 8V32l-15 8-15-8V16ZM9 16l15 9 15-9M24 25V40',
'close':'M12 12L36 36M12 36L36 12','back':'M21 10L8 23l13 13M9 23h20q9 0 9 10',
'play':'M15 10L37 24 15 38Z','pause':'M17 11V37M31 11V37',
'bureaucracy_icon':'M10 11h28v26h-28zM16 18h16m-16 6h16m-16 6h10',
'authority_icon':'M9 15l8 7 7-12 7 12 8-7-4 19H13Z',
'influence_icon':'M9 23l15-14 15 14-15 15ZM17 23l7-6 7 6-7 7Z',
'convoys':'M7 24H41L34 34H15ZM14 24V15H34V24M24 15V8M10 39h28',
'income_power_icon':'M24 9a15 15 0 1 1-.01 0M31 18h-9q-9 3 0 6h4q9 3 0 6h-9M24 13V35',
}
for key,value in zip(('production','political','diplomatic','military'),('production_overview','pol','dip','mil')):
    glyphs[key+'_lens_button']=glyphs[value+'_btn']

def assets():
    for k,c,fill in [('band','#6394a4','#101e2c'),('active','#67f0da','#15434c'),
                     ('node','#76bbca','#0b1e2a'),('known','#8ce7d7','#164149')]:
        art=rectangle(0,0,400,64,fill)+path('M0 63H400',c,2,.82)
        if k in ('active','known'):
            art+=rectangle(0,0,400,4,c)+rectangle(0,0,6,64,c)
        if k in ('node','known'):
            art+=path('M398 64V2H0',c,3,.7)
        yield k,400,64,art
    yield 'link',32,8,rectangle(0,0,32,8,'#72e5de')
    for key,d in glyphs.items():
        yield key,96,96,'<g transform="scale(2)">'+path(d,'#c2f9ed',4 if key in ('pause','play') else 2.6)+'</g>'
    yield 'blank',4,4,''
    for i,(a,b,bg,shade) in enumerate(colors,1):
        table=rectangle(0,0,1024,1024,shade)
        for x in range(0,1024,64):
            table+=path(f'M{x} 0V1024M0 {x}H1024',a,1,.19)
            for y in range(0,1024,64):
                table+=path(f'M{x-3} {y}h6M{x} {y-3}v6',a,1,.64)
        if i==2:
            for j in range(-12,24):
                table+=path(f'M{j*96} 0l-1024 1024',b,3,.32)
        elif i>=3:
            for x in range(128,1024,256):
                for y in range(128,1024,256):
                    for j in range(1,9):
                        table+=circle(x,y,j*14,b if j%2 else a,1.3,.45)
        yield f'table_{i}',1024,1024,table
        for k,w,h in [('bar',704,80),('time',440,80),('dock',460,80),('strip',1200,112),('plane',1120,720),('header',1280,92),('sheet',400,560)]:
            yield f'{k}_{i}',w,h,plate(i,w,h,k)
        for k in ['key','lit','base']:
            shape=['M5 5H91V91H5Z','M5 5H72L91 24V91H24L5 72Z','M48 2L92 24V72L48 94L4 72V24Z','M48 1L95 48 48 95 1 48Z'][i-1]
            mark=f'<path d="{shape}" fill="{bg if k=="base" else shade}" stroke="{a if k=="lit" else b}" stroke-opacity="{1 if k=="lit" else .55}" stroke-width="{5 if k=="lit" else 2}"/>'
            if k=='lit':mark+=rectangle(32,74,32,5,a)
            if k=='key':mark+=path('M12 30V12H30' if i<3 else 'M34 16L48 9 62 16',a,3)
            yield f'{k}_{i}',96,96,mark
        yield f'dot_{i}',8,8,rectangle(0,0,8,8,a)
        yield f'badge_{i}',240,28,rectangle(0,0,240,28,bg,.96)+''.join(rectangle(8+8*n,8,5,12,a if n<i else shade) for n in range(4))+path('M145 15h22l6-8 8 14 7-8h46',b,2)
        yield f'halt_{i}',96,96,circle(48,48,40,a,3)+circle(48,48,35,b,1)+rectangle(35,30,9,36,a)+rectangle(52,30,9,36,a)


def pixel_font(root):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    patterns=['0e11131519110e','040c040404040e','0e11010204081f','1e01010e01011e',
              '02060a121f0202','1f10101e01011e','0e10101e11110e','1f010204080808',
              '0e11110e11110e','0e11110f01010e','00040400040400','0000041f040400',
              '0000001f000000','00000000000606','19190204081313','01010204081010']
    font=FontBuilder(1000,isTTF=True)
    mapping={ord(k):'u'+str(ord(k)) for k in '0123456789:+-.%/'}
    order=['.notdef',*mapping.values()]
    font.setupGlyphOrder(order)
    font.setupCharacterMap(mapping)
    gly={};metrics={}
    for name,mask in zip(order,['00000000000000']+patterns):
        pen=TTGlyphPen(None)
        for y,v in enumerate(bytes.fromhex(mask)):
            for x in range(5):
                if v&(16>>x):
                    u=x*100+50;t=(6-y)*100
                    pen.moveTo((u,t));pen.lineTo((u,t+100));pen.lineTo((u+100,t+100));pen.lineTo((u+100,t));pen.closePath()
        gly[name]=pen.glyph()
        metrics[name]=(600,50 if name!='.notdef' else 0)
    font.setupGlyf(gly);font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=850,descent=-150)
    font.setupNameTable({'familyName':'ITF Raster','styleName':'Regular','psName':'ITFRaster-Regular','fullName':'ITF Raster Regular'})
    font.setupOS2(sTypoAscender=850,sTypoDescender=-150,usWinAscent=850,usWinDescent=150)
    font.setupPost()
    folder=root/'fonts'
    folder.mkdir(exist_ok=True)
    font.save(folder/'itf_raster.ttf')
    (folder/'itf_raster.font').write_text('''fontfiles = {
    name = "ITFRasterSet"
    always_load = yes
    group = {
        languages = { "l_simp_chinese" "l_english" "l_braz_por" "l_french" "l_german" "l_polish" "l_russian" "l_spanish" "l_turkish" "l_japanese" "l_korean" }
        files = {
            "fonts/itf_raster.ttf"
            "fonts/NotoSans/NotoSansSC-Regular.otf"
            "fonts/NotoSans/NotoSans-Regular.ttf"
            "fonts/NotoSans/NotoSansKR-Regular.otf"
        }
    }
}
font = {
    name = "ITFRaster"
    fontstyle = { style = regular fontfiles = "ITFRasterSet" }
    fontstyle = { style = bold fontfiles = "ITFRasterSet" }
}
''',encoding='utf-8-sig')

