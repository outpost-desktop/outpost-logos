"""Build approved F direction. Requires fonttools; pass local font paths."""
from pathlib import Path
import argparse,json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
p=argparse.ArgumentParser();p.add_argument('--regular',required=True);p.add_argument('--bold',required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1]
fonts={k:TTFont(v) for k,v in [('regular',a.regular),('bold',a.bold)]}
def lettering(text,font,size,spacing,cx,baseline,color,maxwidth):
 f=fonts[font]; gs=f.getGlyphSet();cmap=f.getBestCmap();scale=size/f['head'].unitsPerEm
 widths=[gs[cmap[ord(c)]].width*scale for c in text]; width=sum(widths)+spacing*(len(text)-1)
 fit=min(1,maxwidth/width);x=cx-width*fit/2;pieces=[]
 for c,w in zip(text,widths):
  pen=SVGPathPen(gs);gs[cmap[ord(c)]].draw(pen)
  pieces.append(f'<path transform="translate({x:.4f} {baseline}) scale({scale*fit:.6f} {-scale*fit:.6f})" d="{pen.getCommands()}"/>');x+=(w+spacing)*fit
 return f'<g fill="{color}">'+''.join(pieces)+'</g>'
def mark(x,y,size,fg,accent,stroke=10):
 rects=''.join(f'<rect x="{xx}" y="{yy}" width="92" height="92" rx="20" stroke="{accent if i==1 else fg}"/>' for i,(xx,yy) in enumerate([(24,24),(140,24),(24,140),(140,140)]))
 return f'<g transform="translate({x} {y}) scale({size/256})" fill="none" stroke-width="{stroke}">{rects}</g>'
colors={'dark':('#F4EFE5','#FFC247'),'light':('#102018','#A56A00'),'black':('#000000','#000000'),'white':('#FFFFFF','#FFFFFF'),'gold':('#FFC247','#FFC247')}
manifest=[]
for variant,(fg,accent) in colors.items():
 for layout in ['icon','stacked','horizontal']:
  if layout=='icon':w=h=256;body=mark(0,0,256,fg,accent,12)
  elif layout=='stacked':
   w=h=512;body=mark(128,28,256,fg,accent)+lettering('OUTPOST','bold',61,12,256,367,fg,432)+lettering('Desktop','regular',30,9,256,421,fg,260)
  else:
   w,h=960,256;body=mark(0,0,256,fg,accent)+lettering('OUTPOST','bold',91,16,598,140,fg,646)+lettering('Desktop','regular',38,12,444,201,fg,338)
  name=f'outpost-{layout}-{variant}'
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">Outpost Desktop — {layout}, {variant}</title>{body}</svg>\n'
  (root/'svg'/f'{name}.svg').write_text(svg)
  sizes=[16,24,32,48,64,128,256,512,1024] if layout=='icon' else ([256,512,1024,2048] if layout=='stacked' else [480,960,1920,3840])
  for width in sizes:manifest.append({'source':f'svg/{name}.svg','target':f'png/{layout}/{name}-{width}.png','width':width,'height':round(h*width/w)})
(root/'exports.json').write_text(json.dumps(manifest,indent=2)+'\n')
