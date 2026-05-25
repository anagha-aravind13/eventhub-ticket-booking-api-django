from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'Pillow'])
    from PIL import Image, ImageDraw, ImageFont

out = Path('architecture.png')
width, height = 1200, 900
img = Image.new('RGB', (width, height), color='white')
draw = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('arial.ttf', 24)
except Exception:
    font = ImageFont.load_default()

# Helper function to draw boxes with centered text
def draw_box(xy, text, fill='#E8F0FE'):
    draw.rectangle(xy, outline='black', width=3, fill=fill)
    lines = text.split('\n')
    total_height = sum(draw.textbbox((0, 0), line, font=font)[3] - draw.textbbox((0, 0), line, font=font)[1] for line in lines)
    y = xy[1] + (xy[3] - xy[1] - total_height) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = xy[0] + (xy[2] - xy[0] - w) / 2
        draw.text((x, y), line, fill='black', font=font)
        y += h

# Title
title = 'EventHub Architecture'
bbox = draw.textbbox((0, 0), title, font=font)
w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
draw.text(((width - w) / 2, 20), title, fill='black', font=font)

# Boxes
draw_box((100, 140, 320, 240), 'User\nBrowser / Postman\nStreamlit', fill='#D1E8FF')
draw_box((100, 280, 320, 380), 'Auth\nJWT Login / Refresh', fill='#F9E79F')
draw_box((420, 100, 1080, 330), 'Django REST API\n- events app\n- bookings app\n- users app\n- transaction + select_for_update\n- pagination / filtering', fill='#D5F5E3')
draw_box((420, 360, 1080, 530), 'PostgreSQL\n- auth_user\n- events_event\n- bookings_booking', fill='#FADBD8')
draw_box((420, 560, 1080, 710), 'Swagger / Redoc\nAPI docs', fill='#E8DAEF')

# Arrows
arrow = lambda a, b: draw.line([a, b], fill='black', width=4)
arrow((320, 190), (420, 190))
arrow((320, 330), (420, 330))
arrow((750, 330), (750, 360))
arrow((750, 530), (750, 560))

# Labels
draw.text((340, 170), 'request', fill='black', font=font)
draw.text((340, 320), 'auth / token', fill='black', font=font)
draw.text((760, 345), 'DB access', fill='black', font=font)
draw.text((760, 535), 'schema docs', fill='black', font=font)

img.save(out)
print('Created', out)
