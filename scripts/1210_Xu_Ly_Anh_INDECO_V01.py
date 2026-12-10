# -*- coding: utf-8 -*-
"""
Script xử lý, chuẩn hóa EXIF, nén ảnh tối ưu và tạo ảnh bìa Open Graph (1200x630)
cho Website Quà tặng Kỷ niệm 20 năm INDECO tại Hạ Long.
"""

import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

UPLOAD_DIR = Path(
    r"C:\Users\Lenovo\.gemini\antigravity\brain\ccbbecab-d337-48aa-8d6f-122fb9f4d4d0\.user_uploaded"
)
LOGO_SRC = Path(r"D:\INDECO\Website\INDECO-Facebook-Avatar-2048.png")
PROJECT_DIR = Path(r"D:\WebQuaTang\indeco-20-nam-ha-long")

THUMBS_DIR = PROJECT_DIR / "assets" / "images" / "thumbs"
FULL_DIR = PROJECT_DIR / "assets" / "images" / "full"
DATA_DIR = PROJECT_DIR / "assets" / "data"

# Danh sách 14 ảnh kỷ niệm Hạ Long (loại bỏ ảnh thiệp mẫu Sun Ivy .png)
PHOTO_MANIFEST = [
    {
        "src": "media_1796891853750_86d38def.jpg",
        "id": "indeco-ha-long-01",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Rạng rỡ trên boong tàu Doris Cruise",
        "featured": True,
    },
    {
        "src": "media_1796891853736_0136bbbb.jpg",
        "id": "indeco-ha-long-02",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Đồng hành giữa non nước Hạ Long",
        "featured": False,
    },
    {
        "src": "media_1796891856813_7cefc18f.jpg",
        "id": "indeco-ha-long-03",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Khoảnh khắc an nhiên trên du thuyền",
        "featured": False,
    },
    {
        "src": "media_1796891856829_d2fcbf46.jpg",
        "id": "indeco-ha-long-04",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Tự hào sắc áo xanh INDECO",
        "featured": False,
    },
    {
        "src": "media_1796891853745_ee1be5ea.jpg",
        "id": "indeco-ha-long-05",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Gắn kết bên vịnh di sản",
        "featured": False,
    },
    {
        "src": "media_1796891854158_a6256348.jpg",
        "id": "indeco-ha-long-06",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Dấu ấn trên hành trình Doris Cruise",
        "featured": False,
    },
    {
        "src": "media_1796891856834_1bf93f8f.jpg",
        "id": "indeco-ha-long-07",
        "category": "sac-xanh-indeco",
        "categoryLabel": "Sắc xanh INDECO",
        "title": "Hướng về chân trời mới",
        "featured": False,
    },
    {
        "src": "media_1796891857171_1d4dd344.jpg",
        "id": "indeco-ha-long-08",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Nụ cười ấm áp của đại gia đình",
        "featured": False,
    },
    {
        "src": "media_1796891857180_f7b4af92.jpg",
        "id": "indeco-ha-long-09",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Bình yên giữa vịnh biển xanh",
        "featured": False,
    },
    {
        "src": "media_1796891857230_2147912e.jpg",
        "id": "indeco-ha-long-10",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Tuổi thơ rạng rỡ trong làn nước mát",
        "featured": False,
    },
    {
        "src": "media_1796891856810_8a27188d.jpg",
        "id": "indeco-ha-long-11",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Niềm vui mùa hè trên vịnh Hạ Long",
        "featured": False,
    },
    {
        "src": "media_1796891856817_d9b72366.jpg",
        "id": "indeco-ha-long-12",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Khoảnh khắc hồn nhiên đáng nhớ",
        "featured": False,
    },
    {
        "src": "media_1796891856823_0e356e78.jpg",
        "id": "indeco-ha-long-13",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Ánh mắt trong veo ngày hội ngộ",
        "featured": False,
    },
    {
        "src": "media_1796891857166_299a03af.jpg",
        "id": "indeco-ha-long-14",
        "category": "gia-dinh-niem-vui",
        "categoryLabel": "Gia đình & Niềm vui",
        "title": "Năng lượng tươi trẻ thế hệ tiếp nối",
        "featured": False,
    },
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def process_photos() -> list[dict]:
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    for item in PHOTO_MANIFEST:
        src_path = UPLOAD_DIR / item["src"]
        if not src_path.exists():
            raise FileNotFoundError(f"Không tìm thấy ảnh nguồn: {src_path}")

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            orig_w, orig_h = img.size

            # Full version (max edge 1800px, quality 90)
            full_img = img.copy()
            full_img.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
            full_path = FULL_DIR / f"{item['id']}.jpg"
            full_img.save(full_path, "JPEG", quality=90, optimize=True, progressive=True)
            fw, fh = full_img.size

            # Thumb version (max edge 720px, quality 82)
            thumb_img = img.copy()
            thumb_img.thumbnail((720, 720), Image.Resampling.LANCZOS)
            thumb_path = THUMBS_DIR / f"{item['id']}.jpg"
            thumb_img.save(thumb_path, "JPEG", quality=82, optimize=True, progressive=True)

            results.append(
                {
                    "id": item["id"],
                    "category": item["category"],
                    "categoryLabel": item["categoryLabel"],
                    "title": item["title"],
                    "thumb": f"assets/images/thumbs/{item['id']}.jpg",
                    "full": f"assets/images/full/{item['id']}.jpg",
                    "downloadName": f"{item['id']}.jpg",
                    "width": fw,
                    "height": fh,
                    "orientation": "landscape" if fw >= fh else "portrait",
                    "featured": item["featured"],
                }
            )
            print(f"[OK] {item['id']}: {fw}x{fh} ({full_path.stat().st_size // 1024} KB)")

    manifest_path = DATA_DIR / "photos.json"
    manifest_path.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[OK] Đã xuất {len(results)} ảnh vào {manifest_path}")
    return results


def build_branding_and_og() -> None:
    img_dir = PROJECT_DIR / "assets" / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    # 1. Logo & Favicon
    if LOGO_SRC.exists():
        with Image.open(LOGO_SRC) as logo:
            logo_rgba = logo.convert("RGBA")
            logo_resized = logo_rgba.resize((256, 256), Image.Resampling.LANCZOS)
            logo_resized.save(img_dir / "logo-indeco.png", "PNG", optimize=True)

            favicon = logo_rgba.resize((192, 192), Image.Resampling.LANCZOS)
            favicon.save(img_dir / "favicon.png", "PNG", optimize=True)
            print("[OK] Đã tạo logo-indeco.png & favicon.png")

    # 2. Open Graph Cover 1200x630
    og_w, og_h = 1200, 630
    canvas = Image.new("RGB", (og_w, og_h), "#0B1D3A")
    draw = ImageDraw.Draw(canvas)

    # Subtle gradient-like top/bottom bands & gold frame
    draw.rectangle([18, 18, og_w - 19, og_h - 19], outline="#C9A253", width=2)
    draw.rectangle([26, 26, og_w - 27, og_h - 27], outline="#5A4A28", width=1)

    # Right panel photo (smartly cropped landscape photo with no face cut-off)
    hero_src = UPLOAD_DIR / "media_1796891853750_86d38def.jpg"
    with Image.open(hero_src) as hero:
        hero = ImageOps.exif_transpose(hero).convert("RGB")
        # Fit into 590x534 panel on right, biased toward top-center (0.5, 0.22) to keep faces intact
        panel_w, panel_h = 580, 534
        fitted = ImageOps.fit(
            hero, (panel_w, panel_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.22)
        )
        # Gold border around photo
        photo_x, photo_y = 576, 48
        draw.rectangle(
            [photo_x - 3, photo_y - 3, photo_x + panel_w + 2, photo_y + panel_h + 2],
            outline="#D4AF61",
            width=3,
        )
        canvas.paste(fitted, (photo_x, photo_y))

    # Left panel logo & typography
    if LOGO_SRC.exists():
        with Image.open(LOGO_SRC) as logo:
            logo_sm = logo.convert("RGBA").resize((76, 76), Image.Resampling.LANCZOS)
            # Paste with white rounded badge behind logo for crispness
            badge = Image.new("RGBA", (88, 88), (255, 255, 255, 0))
            bdraw = ImageDraw.Draw(badge)
            bdraw.rounded_rectangle([0, 0, 87, 87], radius=18, fill=(248, 246, 240, 245))
            badge.paste(logo_sm, (6, 6), logo_sm)
            canvas.paste(badge.convert("RGB"), (64, 62))

    font_tag = load_font(20, bold=True)
    font_title = load_font(54, bold=True)
    font_sub = load_font(26, bold=True)
    font_body = load_font(22, bold=False)
    font_footer = load_font(19, bold=False)

    draw.text((170, 74), "CÔNG TY CỔ PHẦN", fill="#D4AF61", font=font_tag)
    draw.text((170, 102), "ĐẦU TƯ PHÁT TRIỂN CÔNG NGHIỆP", fill="#F4EFE6", font=font_tag)

    draw.text((64, 188), "20 NĂM", fill="#E5C57B", font=font_title)
    draw.text((64, 252), "INDECO", fill="#FFFFFF", font=font_title)

    draw.line([(64, 332), (240, 332)], fill="#C9A253", width=3)

    draw.text((64, 354), "30.07.2002 – 30.07.2022", fill="#E5C57B", font=font_sub)
    draw.text((64, 404), "Album Kỷ Niệm Tại Vịnh Hạ Long", fill="#F4EFE6", font=font_body)
    draw.text((64, 440), "Quà tặng tri ân đại gia đình INDECO", fill="#B8C7DC", font=font_body)

    draw.text((64, 542), "Trân trọng gửi tặng: Nguyễn Kiêm Thành", fill="#D4AF61", font=font_footer)

    og_path = img_dir / "og-cover.jpg"
    canvas.save(og_path, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"[OK] Đã tạo og-cover.jpg ({og_w}x{og_h}, {og_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    process_photos()
    build_branding_and_og()
