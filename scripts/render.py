import base64, io, math, os
from html import escape
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageOps
from fontTools.ttLib import TTFont
import resvg_py

SIZES = dict(main=(3600,4800),light=(2400,3200),preview=(1080,1440),
             mobile=(2160,3840),long=(2160,4800),desktop=(3840,2160),
             journal=(4800,3600),card=(2400,3600),a4=(2480,3508))
INK,RED,GOLD,PAPER='#1A1714','#C25566','#C9A96E','#FAFAF7'
FONTDIR=Path(os.getenv('ALICE_FONTS','/usr/share/fonts/opentype/noto'))
FILES=[str(FONTDIR/f'Noto{s}CJK-Regular.ttc') for s in ('Sans','Serif')]

@lru_cache
def glyphs(i):
    with TTFont(FILES[i],fontNumber=2,lazy=True) as font:
        return set(font.getBestCmap())

def accent(c):
    rgb=[int(c[j:j+2],16) for j in (1,3,5)]
    def lum(v):
        return sum(w*((a/255+.055)/1.055)**2.4 for a,w in zip(v,[.2126,.7152,.0722]))
    while (lum([250,250,247])+.05)/(lum(rgb)+.05)<4.6:
        rgb=[int(a*.88) for a in rgb]
    return '#%02x%02x%02x'%tuple(rgb)

def page(rows,t,layout,art=None,voice='',aside='',draft=False,stamp=None):
    W,H=SIZES[layout]
    wide=W>H
    mobile=layout in ('mobile','long')
    card=layout=='card'
    w=2020 if wide else 1080
    h=w*H/W
    x,b=(w-1000,h*.16) if wide else (40,h*(.54 if mobile else .51))
    bottom=h*(.90 if mobile else .955)
    if card:
        b=h*.78
    year,month=rows[0]['date'][:4],rows[0]['date'][5:7]
    col=t['color']
    dark=accent(col)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {w} {h}">',
         f'<rect width="100%" height="100%" fill="{PAPER}"/>']
    def text(cx,cy,s,size,color=INK,serif=0,anchor='middle',limit=0):
        if not s:
            return
        if set(map(ord,s))-glyphs(serif):
            raise ValueError('字体缺字 '+s)
        if limit:
            size=min(size,limit/len(s))
        if size<12:
            raise ValueError('文字太长 '+s)
        face=('Sans','Serif')[serif]
        out.append(f'<text x="{cx}" y="{cy}" font-family="Noto {face} CJK SC" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(s)}</text>')
    aw,ah=(x-36,h) if wide else (w,b-15)
    if art:
        with Image.open(art) as im:
            im=ImageOps.exif_transpose(im).convert('RGBA')
            im.thumbnail((round(aw*W/w),round(ah*W/w)))
            buf=io.BytesIO()
            im.save(buf,'PNG')
        data=base64.b64encode(buf.getvalue()).decode()
        out.append(f'<image width="{aw}" height="{ah}" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{data}"/>')
    else:
        out.append(f'<rect width="{aw}" height="{ah}" fill="{col}" opacity=".22"/>')
        text(aw/2,ah*.52,'无字插画留位  /  排版校样',26,dark)
    text(x+12,b+73,month,84,dark,1,'start')
    if card:
        text(x+145,b+44,t['name'],32,INK,1,'start')
        text(x+145,b+76,year+'   /   '+col,18,dark,0,'start')
        out.append(f'<circle cx="{x+335}" cy="{b+50}" r="16" fill="{col}" stroke="#C9B896"/>')
    text(x+945,b+38,voice,23,INK,1,'end',500)
    text(x+945,b+74,aside,18,'#5C4632',0,'end',500)
    if stamp:
        with Image.open(stamp) as icon:
            icon.verify()
        if icon.format!='PNG':
            raise ValueError('印章须为 PNG')
        payload=base64.b64encode(Path(stamp).read_bytes()).decode()
        out.append(f'<image x="{x+365}" y="{b+4}" width="68" height="68" xlink:href="data:image/png;base64,{payload}"/>')
    if not card:
        left=x+10
        width=940/7
        start=rows[0]['week']-1
        n=math.ceil((start+len(rows))/7)
        step=(bottom-b-143)/n
        for j,s in enumerate('一二三四五六日'):
            text(left+(j+.5)*width,b+124,s,22,RED if j>=5 else dark)
        for i,r in enumerate(rows):
            k,j=divmod(i+start,7)
            cx=left+(j+.5)*width
            top=b+143+k*step
            y=top+step*.36
            flag=r['status']
            birth=r['date'].endswith('04-08')
            color=RED if flag=='休' or (j>=5 and not flag) else INK
            if birth:
                out.append(f'<ellipse cx="{cx}" cy="{top+step*.48}" rx="58" ry="{step*.48}" fill="#FAE7E8"/>')
                pts=' '.join(f'{cx+34+rad*math.sin(a*math.pi/5)},{y-27-rad*math.cos(a*math.pi/5)}' for a,rad in enumerate([8,3.7]*5))
                out.append(f'<polygon points="{pts}" fill="{GOLD}"/>')
            text(cx,y,str(i+1),min(40,step*.37),'#973649' if birth else color,1)
            text(cx-43,y-9,flag,17,RED if flag=='休' else '#4A7FA5')
            text(cx,top+step*.58,r['lunar'],min(18,step*.18),'#5C4632')
            names=r['events'].split('|')
            if len(names)>2:
                raise ValueError('请人工排版 '+r['date'])
            for line,name in enumerate(names):
                tone=INK if r['date'][5:] in ('09-03','09-18','09-30','12-13') else dark
                text(cx,top+step*(.77+.18*line),name,min(17,step*.16),tone,limit=124)
    if draft:
        text(x+480,bottom+24,'预览 · 未标休班',16,RED)
    return ''.join(out)+'</svg>'

def raster(svg):
    raw=resvg_py.svg_to_bytes(svg_string=svg,font_files=FILES,skip_system_fonts=True)
    return Image.open(io.BytesIO(raw)).convert('RGB')
