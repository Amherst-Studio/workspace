"""compare_maple.png / compare_pine.png: today | new textures | hybrid, at 15 m and 40 m, same lens and sun."""
import sys
from PIL import Image, ImageDraw, ImageFont
P = sys.argv[1]
for name, tree in (('maple', 'sugar_maple_1'), ('pine', 'white_pine_1')):
    out = Image.new('RGB', (1800, 1500), 'white')
    d = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=30)
    for r, dist in enumerate((15, 40)):
        files = [f'{P}/vs_{tree}_{dist}m_old.png', f'{P}/vs_{tree}_{dist}m_new.png', f'{P}/hybrid/vs_{tree}_{dist}m_new.png']
        for c, (f, label) in enumerate(zip(files, ("today's tree", 'round 2 new textures', "hybrid (today's textures)"))):
            out.paste(Image.open(f).convert('RGB').resize((600, 750), Image.LANCZOS), (c * 600, r * 750))
            d.rectangle([c * 600, r * 750, c * 600 + 430, r * 750 + 44], fill='white')
            d.text((c * 600 + 10, r * 750 + 6), f'{label}, {dist} m', fill='black', font=font)
    out.save(f'{P}/compare_{name}.png')
