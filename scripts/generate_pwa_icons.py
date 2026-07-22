"""
Générer les icônes PWA pour STOCKPRO.
"""
from PIL import Image, ImageDraw, ImageFont
import os

def generate_icon(size, output_path):
    """Générer une icône PWA."""
    img = Image.new('RGBA', (size, size), (37, 99, 235, 255))  # Bleu STOCKPRO
    
    draw = ImageDraw.Draw(img)
    
    # Dessiner un cercle blanc
    margin = size // 6
    circle_bbox = [margin, margin, size - margin, size - margin]
    draw.ellipse(circle_bbox, fill=(255, 255, 255, 255))
    
    # Ajouter le texte "S"
    try:
        font_size = size // 2
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    text = "S"
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    text_x = (size - text_width) // 2
    text_y = (size - text_height) // 2
    
    draw.text((text_x, text_y), text, fill=(37, 99, 235, 255), font=font)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"Icône {size}x{size} générée: {output_path}")

def main():
    sizes = [72, 96, 128, 144, 152, 192, 384, 512]
    base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'img')
    
    for size in sizes:
        output_path = os.path.join(base_dir, f'icon-{size}x{size}.png')
        generate_icon(size, output_path)
    
    print("✅ Toutes les icônes PWA ont été générées !")

if __name__ == '__main__':
    main()