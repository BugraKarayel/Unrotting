from PIL import Image, ImageDraw


def make_image(size=256):
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 5, fill=(24, 24, 32, 255))
    # dikey telefon
    d.rounded_rectangle([s * .30, s * .14, s * .70, s * .86], radius=s // 14,
                        outline=(240, 240, 240, 255), width=max(2, s // 28))
    # play üçgeni
    d.polygon([(s * .43, s * .38), (s * .43, s * .62), (s * .60, s * .50)], fill=(240, 240, 240, 255))
    # yasak işareti
    d.ellipse([s * .12, s * .12, s * .88, s * .88], outline=(230, 50, 60, 255), width=max(3, s // 18))
    d.line([s * .22, s * .78, s * .78, s * .22], fill=(230, 50, 60, 255), width=max(3, s // 18))
    return img


def save_ico(path):
    make_image(256).save(path, format="ICO",
                         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
