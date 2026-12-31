"""Original vector game emblems. Rebuild using Python, Playwright and installed Chrome."""
from pathlib import Path
import re,json,struct,base64,os,html
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
paths=dict(x.split(' ',1) for x in (root/'tools/emblems.txt').read_text(encoding='utf-8').splitlines() if x and not x.startswith('#'))
designs={}
def group(prefix,lines):
    for entry in lines.split():
        name,art=entry.split(':')
        designs[prefix+name]=art
group('itf_',"""
gas_turbine:turbine transistor:tube-bolt computer:computer industrial_control:gearbox cnc:gear-chip trucking:truck fission:atom cold_chain:snow-truck
integrated_circuit:chip microprocessor:chip-bolt switching:path expert_system:book-chip industrial_arm:arm container:crate solar:sun instrumentation:gauge warehouse:factory-box
vlsi:die internet:world-link distributed_computing:grid-server machine_learning:mind-chip flexible_manufacturing:arm-gear mobile_radio:radio smart_logistics:truck-path smart_grid:tower-bolt
accelerators:chip-repeat cloud:cloud mobile_internet:phone-world deep_learning:neural compute_cluster:server-grid foundation_model:mind-layers vision:lens embodiment:robot-hand
autonomous_compute:server-mind agi:mind autonomous_science:microscope-mind general_robot:robot-star autonomous_transport:wheel-mind synthetic_rubber:rubber-flask
assault_rifles:rifle motor_logistics:truck-star armor_group:tank self_propelled:tank-wheel rocket_artillery:rocket jets:plane radar:radar
carrier_group:ship-plane close_support:plane-target mechanized:truck-shield main_tank:tank-star electronic_warfare:radio-bolt satnav:antenna-world ship_defense:ship-shield
nuclear_navy:ship-atom composite:layers-shield guided:rocket-target stealth:plane-mask digital_infantry:shield-chip drone:drone datalink:link-radio
active_protection:shield-bolt network_fire:target-grid joint_command:star-radio information_infantry:shield-radio unmanned_ship:ship-robot remote_armor:tank-radio
command_ai:star-mind augmented_infantry:shield-arm joint_platform:drone-robot
functionalism:mind-gear structuralism:blocks critical_theory:book-lens rights:scale welfare_state:hand-plus development:chart operations:gearbox-path mass_market:bag modern_banking:bank-coin
deconstruction:blocks-fork identity_politics:mask postindustrial:office-gear systems:gear-grid securitization:paper-coin human_capital:cap-chart dependency:link-coin ecology:leaf
network_society:people-link intersectionality:people-scale lifelong:book-repeat knowledge:cap-bolt digital_state:bank-chip global_finance:world-coin trade_liberalization:ship-repeat
accelerationism:bolt-chart privacy:lock post_work:clock-people platform:phone-bag algorithms:path-bank fintech:chart-chip ethics:scale-robot ai_safety:shield-mind
automation_economics:gear-coin social_dividend:people-coin ai_state:bank-mind ai_finance:chart-mind liability:gavel-fork
chips:chip computers:computer robots:arm compute:server ai_services:mind nuclear_fuel:rod software:screen-gear uav:drone
""")
group('law_itf_',"""manual:pen review:pen-robot system:shield-plus corporate:office-gavel person:robot-scale income_support:hand services:plus-book dividend:people-coin synthetic:robot-seat anchor_metal:coins anchor_fiat:bank-coin anchor_power:bolt-coin anchor_compute:server-coin anchor_output:factory-coin digital_surveillance:screen-lens""")
group('building_itf_',"""chips:factory-chip computers:factory-computer robotics:factory-arm datacenter:office-server models:office-mind fuel:factory-atom business:shop software:office-screen freight:truck rubber:factory-rubber uav:factory-drone""")
group('pm_itf_',"""
sw1:screen-pen sw2:box-screen sw3:cloud-screen sw4:screen-neural sw5:screen-check sw6:screen-mind sw7:screen-robot
t3:gear-robot fe1:mine-gear fe2:mine-mind cu1:mine-bolt cu2:mine-chip pb1:mine-shield pb2:mine-target su1:mine-flask su2:mine-fire wd1:leaf-gear cr1:oil-gauge
c1:chip c2:chip-gear c3:die c4:die-bolt c5:die-mind d1:tube d2:computer-chip d3:computer d4:computer-lens d5:computer-arm r1:arm r2:arm-gear r3:arm-neural r4:arm-drone r5:arm-robot
k1:server k2:cloud k3:server-grid k4:server-gauge k5:server-mind a0:lens a1:neural a2:mind u1:rod-atom
e1:turbine e2:atom e3:sun g1:turbine-tower g2:atom-tower g3:sun-tower f1:seat-arm f2:seat-gear f3:seat-robot s1:shop s2:shop-chart s3:shop-phone s4:talk-chip s5:talk-robot s6:shop-lens
v1:wrench v2:phone-bag v3:bag-mind h1:paper-computer h2:paper-check h3:paper-grid h4:pen-check h5:bank-gear h6:bank-mind h7:paper-world
b1:book-computer b2:microscope-mind b3:cap-cloud q1:bank-coin q2:paper-coin q3:chart-chip q4:coin-mind t1:gear-chip t2:gear-lens
l1:fire-gauge l2:fire-arm l3:fire-mind m1:mine-arm m2:mine-robot w1:wheat-gauge y1:shirt-arm p1:snow-truck n1:crane-crate n2:crate-arm n3:ship-path
j1:rail-radio j2:rail-bolt j3:rail-robot z1:truck z2:truck-robot x1:wall x2:crane-arm x3:crane-computer x4:crane-mind
i1:radio-chip i2:phone i3:phone-world o1:car-arm o2:car-robot d01:turbine-chip a01:rifle a11:rocket-target a21:tank-shield a22:tank-radio a31:plane sr1:rubber-fire sr2:rubber-oil
pap1:gauge-paper pap2:paper-arm pap3:paper-robot fer1:flask-gauge fer2:flask-arm fer3:flask-robot exp1:fire-gauge exp2:flask-arm exp3:fire-robot mot1:turbine-arm mot2:turbine-robot arm1:rifle-arm arm2:rifle-robot mun1:rocket-arm mun2:rocket-robot rub1:rubber-arm rub2:rubber-robot
w2:wheat-arm w3:wheat-robot gz1:wheat-gear gz2:wheat-drone gz3:wheat-robot ky1:leaf-gear ky2:leaf-drone ky3:leaf-robot im1:wheat-check im2:wheat-lens im3:wheat-mind or1:wheat-gauge or2:wheat-drone or3:wheat-robot
lv1:factory-arm lv2:factory-robot cf1:leaf-gear cf2:leaf-robot ch1:leaf-gauge ch2:leaf-robot ct1:shirt-gear ct2:shirt-robot dg1:cup-gear dg2:cup-robot ub1:leaf-check ub2:leaf-robot uz1:sun-gear uz2:sun-robot uo1:shirt-gauge uo2:shirt-robot dy1:flask-gear dy2:flask-robot op1:flask-lens op2:flask-mind zr1:rubber-gear zr2:rubber-robot uy1:ship-gauge uy2:ship-robot ua1:drone-gear ua2:drone-arm ua3:drone-lens ua4:drone-robot
el1:chip-arm el2:chip-robot pg1:turbine-gauge pg2:turbine-robot pn1:atom-gauge pn2:atom-robot ps1:sun-gauge ps2:sun-robot
""")
group('pmg_itf_',"""automation_building_chemical_plant:flask-gear automation_building_explosives_factory:fire-gear automation_rubber:rubber-gear automation_electrics_industry:chip-gear automation_power_plant:tower-gear""")
for k,v in list(designs.items()):
    if k.startswith('building_itf_'):
        designs[k.replace('building_','pmg_')]=v
palette={5:'#c5b99e',6:'#ffb75c',7:'#ff8260',8:'#64dfa9',9:'#5dcaff',10:'#c099ff'}
shapes={
'tech':'M50 2A47 47 0 1 1 49.99 2Z',
'law':'M50 2L94 13V49Q94 78 50 98Q6 78 6 49V13Z',
'goods':'M50 2L94 24V75L50 98L6 75V24Z',
'pm':'M16 4H84L96 16V84L84 96H16L4 84V16Z',
'building':'M5 95V34Q50-27 95 34V95Z',
'pmg':'M4 50L50 3L96 50L50 97Z'}
def svg(kind,design,era):
    color=palette[era];shape=shapes[kind]
    def glyph(name,tiny=False):
        result=''
        for i,d in enumerate(paths[name].split('|')):
            c=['#ffefc5' if not tiny else '#102128','#17262d' if not tiny else color,color if not tiny else '#102128'][i]
            fill='none' if name in ('atom','snow','neural','fork','path') and i==0 else c
            result+=f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{4 if i==0 else 3.6}"/>'
        return result
    parts=design.split('-')
    x=19 if len(parts)>1 else 22
    if kind=='pmg':x+=4
    body=f'<g transform="translate({x} {15 if kind!="building" else 19}) scale({.78 if kind!="pmg" else .68})">{glyph(parts[0])}</g>'
    if len(parts)>1:
        body+=f'<circle cx="76" cy="57" r="19" fill="{color}" stroke="#0c1822" stroke-width="4"/><g transform="translate(64 45) scale(.375)">{glyph(parts[1],True)}</g>'
    roman=['•','VI','VII','VIII','IX','X'][era-5]
    plate=f'<rect x="26" y="72" width="48" height="22" rx="6" stroke="#0e1b25" stroke-width="2" fill="{color}"/><text x="50" y="90" fill="#102027" text-anchor="middle" font-family="Arial" font-size="21" font-weight="900">{roman}</text>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">
    <defs><linearGradient id="bg" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="{color}"/><stop offset=".28" stop-color="#324350"/><stop offset="1" stop-color="#07151f"/></linearGradient></defs>
    <g stroke-linecap="round" stroke-linejoin="round"><path d="{shape}" stroke="#111a20" stroke-width="4" fill="url(#bg)"/><path d="{shape}" transform="translate(3 3)scale(.94)" stroke="{color}" stroke-width="3" fill="none"/>{body}{plate}</g></svg>'''
def dds(size,raw):
    # Uncompressed BGRA8 with a complete mip chain.
    count=size.bit_length()
    header=[124,0x2100f,size,size,size*4,0,count]+[0]*11+[32,65,0,32,0xff0000,0xff00,0xff,0xff000000,0x401008,0,0,0,0]
    assert len(raw)==4*sum((size>>k)**2 for k in range(count))
    return b'DDS '+struct.pack('<31I',*header)+raw
render="""async ([svg,n])=>{
 const img=new Image();img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg); await img.decode();
 const c=document.createElement('canvas');const ctx=c.getContext('2d',{willReadFrequently:true});let data='';
 for(;n;n>>=1){ c.width=c.height=n;ctx.imageSmoothingQuality='high';ctx.drawImage(img,0,0,n,n);
 const v=ctx.getImageData(0,0,n,n).data;for(let k=0;k<v.length;k+=4){let r=v[k];v[k]=v[k+2];v[k+2]=r}
 for(let k=0;k<v.length;k+=8192)data+=String.fromCharCode(...v.subarray(k,k+8192))}
 return btoa(data)
}"""
def build(items,only=None):
    dest=root/'gfx/itf';dest.mkdir(parents=True,exist_ok=True)
    assert designs.keys()==items.keys(),(designs.keys()-items.keys(),items.keys()-designs.keys())
    cards=[]
    with sync_playwright() as w:
        chrome=Path(os.environ.get('ITF_CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe'))
        b=w.chromium.launch(executable_path=str(chrome) if chrome.exists() else None)
        page=b.new_page()
        for key,(kind,era,name) in items.items():
            art=svg(kind,designs[key],era)
            size=128 if kind in ['pm','pmg'] else 256
            if only is None or key in only:
                raw=base64.b64decode(page.evaluate(render,[art,size]))
                (dest/(key+'.dds')).write_bytes(dds(size,raw))
            url='data:image/svg+xml;base64,'+base64.b64encode(art.encode()).decode()
            cards.append(f'<article data-t="{kind}" data-e="{era}"><img src="{url}"><div>{html.escape(name)}</div></article>')
        b.close()
    template=(root/'tools/gallery.html').read_text(encoding='utf8')
    (root/'docs/图标图鉴.html').write_text(template.replace('<!--gallery-->',''.join(cards)),encoding='utf8')
