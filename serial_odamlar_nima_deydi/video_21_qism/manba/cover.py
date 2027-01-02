import sys
sys.path[:0]=['/home/claude/ep1','/home/claude/ep2','/home/claude/ep3','/home/claude/ep6','/home/claude/ep7','/home/claude/ep8','/home/claude/ep21']
import ep21x
from animkit.scene import load_episode, render_frame
from PIL import Image, ImageDraw, ImageFont
ep = load_episode('/home/claude/ep21/episode.json')
ep.ep['subtitles'] = False
ep._subtitle = lambda *a, **k: None
sf = render_frame(ep, float(sys.argv[1]), (1080, 1920))
im = Image.frombuffer('RGBA', (1080, 1920), bytes(sf.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
d = ImageDraw.Draw(im, 'RGBA')
F = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
d.rectangle([0, 1380, 1080, 1820], fill=(20, 20, 24, 200))
def ct(s, y, size, col):
    f = ImageFont.truetype(F, size); w = d.textlength(s, font=f); assert w < 1020, (s, w)
    d.text(((1080 - w) / 2, y), s, font=f, fill=col, stroke_width=max(3, size // 18), stroke_fill=(0, 0, 0))
ct("ODAMLAR NIMA DEYDI?", 1435, 84, (255, 255, 255))
ct("HECH KIM QARAMAYAPTI!", 1550, 76, (255, 69, 58))
ct("Odamlar nima deydi · 21-qism · Final", 1730, 50, (255, 210, 74))
im.save(sys.argv[2], quality=92)
