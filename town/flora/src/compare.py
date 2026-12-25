"""Today's trees over the new ones, same camera and sun. usage: geo/run.sh py flora/src/compare.py PICDIR"""
import sys
from PIL import Image, ImageDraw, ImageFont
P = sys.argv[1]
ims = [Image.open(f'{P}/{n}_front.png').convert('RGB').crop((0, 0, 1600, 660)) for n in ('today', 'new')]
o = Image.new('RGB', (1600, 1328), (255, 255, 255))
for i, (im, label) in enumerate(zip(ims, ('TODAY (Canopy.cs, ported)', 'NEW (flora assets)'))):
    d = ImageDraw.Draw(im)
    d.text((20, 620), label, fill=(255, 255, 255), font=ImageFont.load_default(28))
    o.paste(im, (0, i * 668))
o.save(f'{P}/compare_today_new.png')
