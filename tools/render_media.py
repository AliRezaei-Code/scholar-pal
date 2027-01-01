#!/usr/bin/env python3
"""Render Scholar Pal's editorial motion graphics, from the checked-in guide.

Requires Pillow and ffmpeg. Set SCHOLAR_SERIF / SCHOLAR_SANS / SCHOLAR_BOLD to
installed font files if the default DejaVu family is unavailable. No downloads.
The film and GIF are silent by design: every feature is expressed on screen.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
GUIDE = json.loads((ROOT / 'scholarpal/attention.json').read_text())
MEDIA = ROOT / 'media'
W, H = 1280, 720
PAPER, SURFACE, RAIL = '#f7f7f2', '#fffefa', '#eeefe8'
INK, MUTED, LINE = '#202b25', '#56645b', '#d9ddd3'
ACCENT, SELECTED, DARK, GOLD = '#24644c', '#dce8db', '#19382c', '#bd8246'
SERIF = os.environ.get('SCHOLAR_SERIF', '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf')
SANS = os.environ.get('SCHOLAR_SANS', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
BOLD = os.environ.get('SCHOLAR_BOLD', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')

@lru_cache(maxsize=100)
def font(size, family):
    return ImageFont.truetype({'serif':SERIF,'sans':SANS,'bold':BOLD}[family],size)

def text(d, xy, value, size, color=INK, family='sans', anchor='lt'):
    d.text(xy,value,font=font(size,family),fill=color,anchor=anchor)

def wrap(d, value, size, width, family='sans'):
    lines=[]; row=''; f=font(size,family)
    for word in value.split():
        test=(row+' '+word).strip()
        if row and d.textlength(test,font=f)>width:
            lines.append(row);row=word
        else:row=test
    if row:lines.append(row)
    return lines

def paragraph(d, xy, value, size, width, color=INK, family='sans', line=1.35):
    x,y=xy
    for row in wrap(d,value,size,width,family):
        text(d,(x,y),row,size,color,family);y+=round(size*line)
    return y

def ease(v):
    v=max(0,min(1,v));return 1-(1-v)**3

def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def rect(d, box, fill, radius=0, outline=None):
    if radius:d.rounded_rectangle(box,radius,fill,outline,width=1)
    else:d.rectangle(box,fill,outline,width=1)

def logo(d,x,y,s=1,light=False):
    def p(points):return [(x+a*s,y+b*s) for a,b in points]
    d.polygon(p([(1,5),(7,5),(14,10),(14,29),(7,25),(1,24)]),fill='#dce8db' if light else ACCENT)
    d.polygon(p([(31,5),(25,5),(18,10),(18,29),(25,25),(31,24)]),fill='#89aa82')
    d.ellipse((x+13*s,y+1*s,x+19*s,y+7*s),fill=GOLD)

def mast(d,label,light=False):
    c='#dce8db' if light else MUTED
    logo(d,62,45,.85,light);text(d,(99,50),'Scholar Pal',20,'#f7f7f2' if light else INK,'bold')
    text(d,(1218,51),label,17,c,anchor='rt')
    d.line((62,88,1218,88),fill='#496759' if light else LINE,width=1)

def label(d,x,y,value,light=False):text(d,(x,y),value,18,'#b5d2b9' if light else ACCENT,'bold')
def heading(d,x,y,value,w,size=63,light=False):return paragraph(d,(x,y),value,size,w,PAPER if light else INK,'serif',1.08)

def title_page(d,x,y,t):
    rect(d,(x,y,x+448,y+492),SURFACE,8,LINE)
    d.line((x+34,y+54,x+414,y+54),fill=LINE,width=1)
    text(d,(x+35,y+25),'NeurIPS 2017',15,MUTED,'bold')
    heading(d,x+34,y+91,GUIDE['title'],375,43)
    text(d,(x+36,y+208),'Vaswani et al.',19,MUTED)
    d.line((x+35,y+259,x+413,y+259),fill=LINE,width=1)
    label(d,x+35,y+287,'Central finding')
    paragraph(d,(x+35,y+324),GUIDE['finding'],21,375,INK,'serif',1.38)
    # A moving reading rule represents progress through the actual central finding.
    rect(d,(x+35,y+461,x+35+378*ease(t/1.9),y+464),ACCENT)

def scene_intro(im,d,t):
    mast(d,'Paper study, on your terms')
    heading(d,62,174,'A paper is only the beginning.',685,67)
    paragraph(d,(64,402),'Turn research into a guide you can read, explore and listen to.',26,615,MUTED, line=1.35)
    title_page(d,760+int(90*(1-ease(t/0.9))),154,t)

def scene_read(im,d,t):
    mast(d,'Overview')
    heading(d,62,148,'Read for the idea.',570,68)
    paragraph(d,(65,320),'Summaries grounded in page references. Keep the original paper one click away.',25,490,MUTED)
    x=615;y=153
    rect(d,(x,y,1217,619),SURFACE,7,LINE)
    label(d,x+31,y+29,'Attention Is All You Need')
    y+=88
    for i,item in enumerate(GUIDE['summary'][:2]):
        if i and t<.8: continue
        text(d,(x+31,y),item['title'],27,INK,'serif')
        text(d,(1185,y+5),f"p. {item['page']}",16,ACCENT,'bold',anchor='rt')
        y=paragraph(d,(x+31,y+43),item['body'],19,538,MUTED,line=1.35)+28
        if i==0:d.line((x+31,y-11,1186,y-11),fill=LINE,width=1)
    d.line((x+31,605,x+31+535*ease(t/1.8),605),fill=ACCENT,width=3)

def scene_math(im,d,t):
    mast(d,'Math lab')
    heading(d,62,127,'Unpack the equation.',1100,61)
    rect(d,(62,232,1218,346),SURFACE,8,LINE)
    text(d,(640,289),GUIDE['math'][0]['formula'],39,INK,'sans',anchor='mm')
    d.line((62,387,1218,387),fill=LINE,width=1)
    # Exact values from the checked-in numerical example: raw scores [2, 0], d_k=4.
    cols=[(64,'Raw scores','[2, 0]'),(343,'Scale by √4','[1, 0]'),(625,'Softmax','[0.731, 0.269]'),(948,'Weighted value','7.85')]
    for i,(x,k,v) in enumerate(cols):
        strength=ease((t-.18-i*.5)/.50)
        c=mix((247,247,242),(86,100,91),strength)
        vc=mix((247,247,242),(32,43,37),strength)
        text(d,(x,425),k,18,c,'bold');text(d,(x,463),v,31,vc,'sans')
        if i<3 and strength>.2:
            d.line((x+225,482,x+250,482),fill=c,width=2);d.line((x+245,476,x+251,482,x+245,488),fill=c,width=2)
    y=560;progress=ease((t-1.35)/.75)
    text(d,(64,y),'Attention weights',18,MUTED);rect(d,(274,y,1050,y+25),RAIL,5)
    if progress>0:
        a=round(776*.731*progress);b=round(776*.269*progress)
        rect(d,(274,y,274+a,y+25),ACCENT,4);rect(d,(274+a,y,274+a+b,y+25),'#8da988',4)
    text(d,(1080,y+2),'73% / 27%',18,ACCENT,'bold')
    text(d,(64,625),'Teaching example · 4 key features · values 10 and 2',17,MUTED)

def scene_context(im,d,t):
    mast(d,'Foundations · Glossary · Research lineage')
    heading(d,62,137,'Follow the ideas.',620,64)
    label(d,64,263,'Self-attention')
    paragraph(d,(64,299),GUIDE['glossary'][4]['body'],24,475,MUTED,'serif',1.35)
    d.line((64,466,515,466),fill=LINE,width=1)
    text(d,(64,488),'Definitions · prerequisites · source pages',17,ACCENT,'bold')
    x=610;d.line((x,247,x,252+int(280*ease(t/1.3))),fill='#90ad95',width=2)
    rows=[('2014','Sutskever et al.','Sequence to sequence'),('2014','Bahdanau et al.','Learned alignment'),('2017','Gehring et al.','Convolutional sequence models')]
    for i,(yr,who,what) in enumerate(rows):
        y=247+119*i;k=ease((t-i*.38)/.5)
        c=mix((247,247,242),(36,100,76),k); cf=mix((247,247,242),(32,43,37),k)
        d.ellipse((x-6,y-6,x+6,y+6),fill=c)
        text(d,(x+24,y-15),yr,17,c,'bold');text(d,(x+137,y-21),who,25,cf,'serif');text(d,(x+137,y+15),what,19,cf)
    text(d,(635,619),'Selected antecedents of the Transformer',17,MUTED)

def scene_audio(im,d,t):
    mast(d,'Audiobook',True)
    heading(d,62,126,'Take the paper with you.',1145,62,True)
    text(d,(65,231),'18 chapters · browser narration · adjustable speed',23,'#b5d2b9')
    # Stylized chapter strip (feature motion, not a playback-state screenshot).
    x=62;y=306
    rect(d,(x,y,1218,625), '#254a3b',9)
    text(d,(x+32,y+28),'CHAPTER 07 / 18',16,'#b5d2b9','bold')
    text(d,(x+32,y+74),GUIDE['chapters'][6]['title'],40,PAPER,'serif')
    # A measured graphic of chapter position, not simulated listening progress.
    for i in range(18):
        left=x+34+i*60
        rect(d,(left,y+166,left+46,y+172),'#b5d2b9' if i<7 else '#486b59',3)
    cx=640;cy=y+245
    d.ellipse((cx-27,cy-27,cx+27,cy+27),fill=SELECTED)
    d.polygon([(cx-7,cy-12),(cx+13,cy),(cx-7,cy+12)],fill=DARK)
    for bx,dr in [(567,-1),(713,1)]:
        d.polygon([(bx-dr*7,cy-10),(bx+dr*8,cy),(bx-dr*7,cy+10)],fill='#b5d2b9')
        d.line((bx+dr*10,cy-10,bx+dr*10,cy+10),fill='#b5d2b9',width=2)
    text(d,(1178,y+235),'1×',20,PAPER,'bold',anchor='rt')
    text(d,(x+34,y+235),'Narration',17,'#b5d2b9')

def scene_workflow(im,d,t):
    mast(d,'Your agent. Your files.')
    heading(d,62,138,'Bring your own agent.',1160,64)
    paragraph(d,(64,232),'Codex, Claude Code, OpenCode, Pi, Oh My Pi, Antigravity — or your own command.',24,1030,MUTED)
    rect(d,(62,324,1218,586),DARK,8)
    text(d,(94,356),'$ scholar-pal run paper.pdf studies/mine --agent codex',23,PAPER,'sans')
    d.line((94,414,1186,414),fill='#496759',width=1)
    for i,(name,kind) in enumerate([('index.html','Interactive guide'),('lecture.txt','Audio transcript'),('guide.json','Portable study data')]):
        k=ease((t-i*.35)/.55);x=94+i*366;c=mix((25,56,44),(247,247,242),k);m=mix((25,56,44),(181,210,185),k)
        text(d,(x,449),name,24,c,'bold');text(d,(x,494),kind,19,m)
    text(d,(64,625),'A static reader. No separate app server or account.',19,MUTED)

def scene_pages(im,d,t):
    mast(d,'GitHub Pages',True)
    heading(d,62,144,'Make it yours.',1148,75,True)
    paragraph(d,(64,260),'Fork the repository. Publish the guide from /docs.',26,1000,'#b5d2b9')
    x=64;y=355
    rect(d,(x,y,1216,y+81),'#254a3b',8)
    text(d,(x+22,y+25),'Settings → Pages → main /docs',27,PAPER)
    d.line((64,474,1216,474),fill='#496759',width=1)
    logo(d,64,520,2,True)
    text(d,(148,527),'Scholar Pal',46,PAPER,'bold')
    text(d,(150,583),'github.com/AliRezaei-Code/scholar-pal',20,'#b5d2b9')

SCENES=[scene_intro,scene_read,scene_math,scene_context,scene_audio,scene_workflow,scene_pages]
DURATIONS=[4,4,4.8,4,4,3.6,3.6]
DARK_SCENES={4,6}

def render(idx,t):
    im=Image.new('RGB',(W,H),DARK if idx in DARK_SCENES else PAPER);d=ImageDraw.Draw(im)
    SCENES[idx](im,d,t);return im

def frame(time,durations):
    start=0
    for i,length in enumerate(durations):
        if time<start+length or i==len(durations)-1:
            t=time-start;im=render(i,t)
            # 0.22-second editorial wipe across the shared page, no blank flare.
            if i and t<.22:
                old=render(i-1,durations[i-1]);w=int(W*ease(t/.22));old.paste(im.crop((0,0,w,H)),(0,0));im=old
            return im
        start+=length

def encode(path,durations,fps,size):
    width,height=size
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{width}x{height}','-framerate',str(fps),'-i','-','-an','-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(round(sum(durations)*fps)):
            im=frame(i/fps,durations)
            if size!=(W,H):im=im.resize(size,Image.Resampling.LANCZOS)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg video encode failed')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--stills',type=Path,help='Write a representative still from every scene');args=parser.parse_args();MEDIA.mkdir(exist_ok=True)
    if args.stills:
        args.stills.mkdir(parents=True,exist_ok=True)
        for i in range(len(SCENES)):render(i,2.5).save(args.stills/f'{i+1:02}.png')
    encode(MEDIA/'scholar-pal.mp4',DURATIONS,24,(W,H))
    with tempfile.TemporaryDirectory() as temp:
        clip=Path(temp)/'tour.mp4';encode(clip,[2.1,2.1,3,2.1,2,2,2.2],10,(960,540))
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(clip),'-vf','split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle','-loop','0',str(MEDIA/'overview.gif')],check=True)

if __name__=='__main__':main()
