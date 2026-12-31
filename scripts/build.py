"""Build F layouts with the website-native mark and lettering. Requires fonttools; pass local font paths."""
from pathlib import Path
import argparse,json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
p=argparse.ArgumentParser();p.add_argument('--regular',required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1]
fonts={'regular':TTFont(a.regular)}
def lettering(text,font,size,spacing,cx,baseline,color,maxwidth):
 f=fonts[font]; gs=f.getGlyphSet();cmap=f.getBestCmap();scale=size/f['head'].unitsPerEm
 widths=[gs[cmap[ord(c)]].width*scale for c in text]; width=sum(widths)+spacing*(len(text)-1)
 fit=min(1,maxwidth/width);x=cx-width*fit/2;pieces=[]
 for c,w in zip(text,widths):
  pen=SVGPathPen(gs);gs[cmap[ord(c)]].draw(pen)
  pieces.append(f'<path transform="translate({x:.4f} {baseline}) scale({scale*fit:.6f} {-scale*fit:.6f})" d="{pen.getCommands()}"/>');x+=(w+spacing)*fit
 return f'<g fill="{color}">'+''.join(pieces)+'</g>'
def mark(x,y,size,fg,accent,stroke=2):
 # Native greeter: 91px tiles, 13px gap/radius, 2px border.
 # The upper-right yellow outline and glow are mandatory in every variant.
 glow=f'<rect x="134" y="30" width="91" height="91" rx="13" fill="none" stroke="{accent}" stroke-width="8" opacity=".58" filter="url(#accent-glow)"/>'
 rects=''.join(f'<rect x="{xx}" y="{yy}" width="91" height="91" rx="13" fill="{accent if i==1 else "none"}" fill-opacity="{.22 if i==1 else 1}" stroke="{accent if i==1 else fg}"/>' for i,(xx,yy) in enumerate([(30,30),(134,30),(30,134),(134,134)]))
 return f'<g transform="translate({x} {y}) scale({size/256})" stroke-width="{stroke}">{glow}{rects}</g>'
colors={'dark':('#F4EFE5','#FFB12D'),'light':('#102018','#FFB12D'),'black':('#000000','#FFB12D'),'white':('#FFFFFF','#FFB12D'),'gold':('#FFB12D','#FFB12D')}
manifest=[]
for variant,(fg,accent) in colors.items():
 for layout in ['icon','stacked','horizontal']:
  if layout=='icon':w=h=256;body=mark(0,0,256,fg,accent,4)
  elif layout=='stacked':
   w=h=512;body=mark(128,28,256,fg,accent)+lettering('OUTPOST','regular',61,24,256,367,fg,432)+lettering('Desktop','regular',30,9,256,421,fg,260)
  else:
   w,h=960,256;body=mark(0,0,256,fg,accent)+lettering('OUTPOST','regular',80,32,598,140,fg,646)+lettering('Desktop','regular',32,10,434,196,fg,338)
  name=f'outpost-{layout}-{variant}'
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">Outpost Desktop — {layout}, {variant}</title><defs><filter id="accent-glow" filterUnits="userSpaceOnUse" x="110" y="6" width="139" height="139"><feGaussianBlur stdDeviation="8"/></filter></defs>{body}</svg>\n'
  (root/'svg'/f'{name}.svg').write_text(svg)
  sizes=[16,24,32,48,64,128,256,512,1024] if layout=='icon' else ([256,512,1024,2048] if layout=='stacked' else [480,960,1920,3840])
  for width in sizes:manifest.append({'source':f'svg/{name}.svg','target':f'png/{layout}/{name}-{width}.png','width':width,'height':round(h*width/w)})
(root/'exports.json').write_text(json.dumps(manifest,indent=2)+'\n')
