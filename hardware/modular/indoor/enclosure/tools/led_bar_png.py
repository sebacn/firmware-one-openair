#!/usr/bin/env python3
"""Drawing of the LED bar in the front cover: docs/led-bar.png.

    python3 hardware/modular/indoor/enclosure/tools/led_bar_png.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402


def slices(cover):
    out = {("z", z): [np.array(p) for p in cover.slice(z).to_polygons()] for z in (-14.8, -14.0, -12.45)}
    turned = cover.rotate([-90, 0, 0])                       # (x, y, z) -> (x, z, -y): slice at -y
    for y in (-82.5,):
        out[("y", y)] = [np.array(p) for p in turned.slice(-y).to_polygons()]
    return out


def main():
    S = slices(bi.front_cover())
    lb=bi.LED_BAR; ys=bi.led_bar_y(); fx0,fx1,fy0,fy1=bi.led_bar_fpc()
    def draw(ax,polys,f,fc='#c8c8c8',ec='k',lw=.5,**kw):
        v=[];c=[]
        for p in polys:
            pts=[f(*q) for q in p]; pts.append(pts[0]); v+=pts; c+=[MPath.MOVETO]+[MPath.LINETO]*(len(pts)-2)+[MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(v,c),fc=fc,ec=ec,lw=lw,**kw))
    front=lambda x,y:(-y,-x)   # seen from the front: right = -y, up = -x
    fig=plt.figure(figsize=(16,15))
    gs=fig.add_gridspec(3,2,height_ratios=[1,0.9,1.1])
    ax2=fig.add_subplot(gs[0,:]); draw(ax2,S[('z',-14.8)],front)
    for y in ys: ax2.add_patch(Rectangle((-y-1.5,-lb['x']-1.2),3.0,2.4,fc='#7fd17f',ec='#1a7f1a',lw=1,ls='--'))
    ax2.set_title('Front, seen from the front: LED bar, 11 windows 3.0 × 2.4 mm, pitch 6.25 mm, centred on the front (y −82.5), 14.8 mm below the top edge line x=0',fontsize=13,loc='left')
    for a in (ax2,):
        a.set_xlim(14,152); a.set_ylim(-66,-4); a.set_aspect('equal'); a.grid(alpha=.25)
        a.set_xlabel('mm (−y)'); a.set_ylabel('mm (−x, up)')
    ax2.annotate('window "skin": 0.4 mm of the face left in front of each LED,\nlight shows through in white/light filament, invisible when off\nwindow "open": the same windows cut through',xy=(-ys[0],-lb['x']),xytext=(18,-57),fontsize=10,color='#1a7f1a',arrowprops=dict(arrowstyle='->',color='#1a7f1a'))
    ax2.annotate('',xy=(-ys[0],-20),xytext=(-ys[-1],-20),arrowprops=dict(arrowstyle='<->'))
    ax2.text(82.5,-21.5,f'{(lb["n"]-1)*lb["pitch"]:.1f} mm between first and last LED',ha='center',fontsize=10)
    # inside zoom
    ax3=fig.add_subplot(gs[1,:])
    inside=lambda x,y:(y,-x)   # seen from behind (inside): right = +y
    draw(ax3,S[('z',-12.45)],inside)
    ax3.add_patch(Rectangle((fy0,-fx1),fy1-fy0,fx1-fx0,fc='#f4d27a',ec='#b8860b',lw=1,alpha=.75))
    for y in ys: ax3.add_patch(Rectangle((y-1,-lb['x']-1),2,2,fc='white',ec='#444',lw=.8))
    ax3.text(fy0-0.5,-lb['x']-3.2,'wires to the S2 Mini:\n5V, GND, DIN (GPIO18)',ha='left',fontsize=9,color='#8a6500')
    ax3.text(-82.5,-lb['x']+0.1,'',fontsize=1)
    ax3.text(fy1+0.8,-lb['x'],'strip FPC 2.7 mm wide\n(cut after LED 11)',va='center',fontsize=9,color='#8a6500')
    ax3.text(-123,-21,'OLED corner guide /\nflex bay: kept clear',fontsize=9,ha='center')
    ax3.set_xlim(-128,-40); ax3.set_ylim(-24,-7); ax3.set_aspect('equal'); ax3.grid(alpha=.25)
    ax3.set_title('Inside, seen from behind (mirrored), 0.55 mm above the face: dust trays, the strip on the face, LED pockets (white); hold it with dots of hot glue',fontsize=12,loc='left')
    # sections
    sec=lambda X,Z:(Z,-X)   # horizontal = z (front at left), vertical up = -x
    for i,(y,title) in enumerate([(-82.5,'Section through an LED (y −82.5)')]):
        a=fig.add_subplot(gs[2,0]); draw(a,S[('y',y)],sec)
        a.add_patch(Rectangle((bi.FACE,-fx1),lb['fpc'][1],fx1-fx0,fc='#f4d27a',ec='#b8860b'))   # placeholder
        if i==0:
            a.patches[-1].remove()
            a.add_patch(Rectangle((bi.FACE-lb['led'][1],-lb['x']-1),lb['led'][1],2,fc='white',ec='#444'))
        a.add_patch(Rectangle((bi.FACE,-fx1),lb['fpc'][1],fx1-fx0,fc='#f4d27a',ec='#b8860b'))
        a.set_xlim(-16,-4); a.set_ylim(-22,-6); a.set_aspect('equal'); a.grid(alpha=.25)
        a.set_title(title,fontsize=12,loc='left'); a.set_xlabel('z (front face at left)'); a.set_ylabel('−x (up)')
        a.text(-15.8,-6.8,'room',fontsize=9)
    ax_=fig.axes[-1]
    ax_.annotate('0.4 mm skin',xy=(-14.8,-lb['x']),xytext=(-15.8,-19),fontsize=9,arrowprops=dict(arrowstyle='->'))
    ax_.annotate('LED 2.0 in pocket 2.4 × 3.0',xy=(-13.4,-lb['x']),xytext=(-11.5,-20.5),fontsize=9,arrowprops=dict(arrowstyle='->'))
    ax_.annotate('dust tray',xy=(-10,-12.5),xytext=(-8,-9),fontsize=9,arrowprops=dict(arrowstyle='->'))
    ax_.annotate('strip FPC',xy=(-12.9,-15.5),xytext=(-11,-17.5),fontsize=9,arrowprops=dict(arrowstyle='->'))
    from matplotlib.patches import Ellipse
    ax_.add_patch(Ellipse((bi.FACE + lb['fpc'][1] + 0.6, -lb['x'] - 1.6), 1.6, 3.0, fc='#e9eef7', ec='#6a7da8', lw=0.8))
    ax_.annotate('hot glue dot', xy=(-12.2, -16.2), xytext=(-9.5, -16.5), fontsize=9, arrowprops=dict(arrowstyle='->'))
    an = fig.add_subplot(gs[2, 1]); an.axis('off')
    an.text(0, 0.95, "Fitting", fontsize=13, weight='bold', va='top')
    an.text(0, 0.82, "1. Cut the strip after the 11th LED; solder 5 V, GND and DIN\n   (GPIO18) at its input end, on the OLED side.\n"
            "2. Lay it LEDs-down with each LED in its pocket.\n"
            "3. Press it flat and put a small dot of hot glue on its back\n   between the LEDs, every two or three LEDs, and at both ends,\n   onto the face and the dust trays beside it.\n"
            "4. Keep the glue off the pockets: glue in front of an LED\n   shows as a blot in the light.", fontsize=11, va='top', linespacing=1.5)
    plt.tight_layout(); out=bi.ENC/'docs'/'led-bar.png'; plt.savefig(out,dpi=70); print('wrote',out)


if __name__ == "__main__":
    main()
