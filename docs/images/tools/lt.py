"""LustrousSignal の図の部品（信号灯の計器盤）。色は LustrousTechnica_Instrument の docs/assets/site.css と同じ。"""
BG,PANEL,LINE,INK,MUTE,LAMP,OFF='#14110f','#1d1916','#3a322b','#efe6d8','#a3978a','#ffb347','#5a4a35'
SANS="'Zen Kaku Gothic New','Hiragino Kaku Gothic ProN','Yu Gothic',sans-serif"; MONO="'IBM Plex Mono',Consolas,'Zen Kaku Gothic New',monospace"
_n=0
def box(x,y,w,h,inner='',css=''): return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; box-sizing: border-box; {css}">{inner}</div>\n'
def txt(x,y,w,s,size=18,color=INK,lh=None,weight=400,font=None,align='left',css=''):
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; font-size: {size}px; line-height: {lh or round(size*1.6)}px; font-weight: {weight}; color: {color}; text-align: {align};{f" font-family: {font};" if font else ""} {css}">{s}</div>\n'
def lamp(x,y,on=True,r=10):
    return box(x,y,r,r,'',f'border-radius: 50%; '+(f'background: {LAMP}; box-shadow: 0 0 12px {LAMP}' if on else f'border: 2px solid {MUTE}'))
def line(x1,y1,x2,y2,name=None,color=LAMP,head=False,dash=False,w=2):
    """まっすぐな 1 本。name があれば読み上げ名、無ければ飾り。"""
    global _n; h=2*w if head else 0; hor=y1==y2; n=abs(x2-x1) if hor else abs(y2-y1); rev=(x2<x1) or (y2<y1)
    L,T=(min(x1,x2),y1-4) if hor else (x1-4,min(y1,y2)); W,H=(n,8) if hor else (8,n)
    a,b=(n,h) if rev else (0,n-h); d=f'M {a} 4 L {b} 4' if hor else f'M 4 {a} L 4 {b}'
    df=mk=''
    if head:
        _n+=1; i=f'dc-arrow-head-filled-{_n}'
        df=f'<defs><marker id="{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="{color}" stroke="none" style="stroke: none; fill: {color}; fill: context-stroke"/></marker></defs>'; mk=f' marker-end="url(#{i})"'
    al=f'role="img" aria-label="{name}"' if name else 'aria-hidden="true"'
    return f'<svg {al} width="{W}" height="{H}" viewBox="0 0 {W} {H}" preserveAspectRatio="none" style="position: absolute; left: {L}px; top: {T}px; width: {W}px; height: {H}px; overflow: visible; fill: none; stroke: {color}; stroke-width: {w}; stroke-linecap: round; stroke-linejoin: round;{" stroke-dasharray: 6 6;" if dash else ""}">{df}<path d="{d}"{mk}></path></svg>\n'
def panel(x,y,w,h,title,body,tag='',on=True):
    bd=f'1px solid {LINE}' if on else f'2px dashed {OFF}'
    s=box(x,y,w,h,'',f'background: {PANEL if on else BG}; border: {bd}; border-radius: 6px')+lamp(x+24,y+33,on)
    s+=txt(x+46,y+20,w-70,title,22,INK,36,700)
    if tag: s+=txt(x+w-164,y+22,140,tag,17,LAMP if on else MUTE,32,700,None,"right")
    return s+txt(x+24,y+66,w-48,body,18,INK if on else MUTE,30)
def tubes(x,y,cells,w=36,g=4,h=66):
    """cells: (字, 点灯, 左点) の列"""
    s=''
    for i,(c,on,dot) in enumerate(cells):
        X=x+i*(w+g); col=LAMP if on else '#3a322b'; gl=f'text-shadow: 0 0 14px rgba(255,179,71,.65);' if on else ''
        s+=box(X,y,w,h,c,f'border: 1px solid {"#6b5435" if on else LINE}; border-radius: 15px 15px 5px 5px; background: {"#241b12" if on else BG}; display: flex; align-items: center; justify-content: center; font-family: {MONO}; font-size: 34px; line-height: 1; font-weight: 400; color: {col}; {gl}')
        if dot: s+=box(X-5,y+h-16,6,6,'',f'border-radius: 50%; background: {LAMP}; box-shadow: 0 0 10px {LAMP}')
    return s
def page(title,W,H,body,logo):
    head=f'''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<style>
body{{margin:0;background:{BG}}}
a{{color:{LAMP}}}a:hover{{color:{INK}}}
</style>'''
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{head}
</helmet>
<div style="position: relative; width: {W}px; height: {H}px; background: {BG}; color: {INK}; font-family: {SANS}; font-feature-settings: 'palt' 0">
{body.replace("@LOGO@",logo)}</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
def mast(W,fig,ver,title,sub):
    s=f'<img src="@LOGO@" alt="ラストラステクニカ・インストゥルメントの紋章" style="position: absolute; left: 64px; top: 52px; width: 65px; height: 72px">\n'
    s+=txt(152,54,700,'LUSTROUS TECHNICA INSTRUMENT',16,LAMP,24,600,MONO,css='letter-spacing: .22em; white-space: nowrap')
    s+=f'<h1 style="position: absolute; left: 152px; top: 82px; width: 800px; margin: 0; font-size: 34px; line-height: 46px; font-weight: 700">{title}</h1>\n'
    s+=txt(W-64-260,54,260,f'LustrousSignal&nbsp; {fig}',16,INK,24,600,MONO,'right')+txt(W-64-260,82,260,ver,16,MUTE,26,400,None,'right')
    return s+txt(64,146,W-128,sub,18,MUTE,30)+box(64,192,W-128,1,'',f'background: {LINE}')
