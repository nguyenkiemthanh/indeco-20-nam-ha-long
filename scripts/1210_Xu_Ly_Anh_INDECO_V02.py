# -*- coding: utf-8 -*-
"""
V02: Quét toàn bộ thư mục 'D:\THƯ VIỆN ẢNH\Lễ kỷ niệm 20 năm thành lập' + ảnh bổ sung,
chống trùng lặp thông minh (MD5 + perceptual hash), chuẩn hóa EXIF, phân nhóm theo
mốc thời gian (Sắc xanh INDECO / Đêm Gala 20 Năm / Gia đình & Niềm vui) và tạo
ảnh bìa Open Graph (1200x630) từ ảnh tập thể đại gia đình INDECO.
"""

import hashlib
import json
import os
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

PRIMARY_DIR = Path(r"D:\THƯ VIỆN ẢNH\Lễ kỷ niệm 20 năm thành lập")
UPLOAD_DIR = Path(
    r"C:\Users\Lenovo\.gemini\antigravity\brain\ccbbecab-d337-48aa-8d6f-122fb9f4d4d0\.user_uploaded"
)
LOGO_SRC = Path(r"D:\INDECO\Website\INDECO-Facebook-Avatar-2048.png")
PROJECT_DIR = Path(r"D:\WebQuaTang\indeco-20-nam-ha-long")

THUMBS_DIR = PROJECT_DIR / "assets" / "images" / "thumbs"
FULL_DIR = PROJECT_DIR / "assets" / "images" / "full"
DATA_DIR = PROJECT_DIR / "assets" / "data"

SKIP_NAMES = {
    "2022-07-15 082130.png",
    "media_1796891853769_db3969b7.png",
}

HERO_FILENAME = "2022-07-30 071244.jpg"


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


def dhash(img: Image.Image, hash_size: int = 8) -> int:
    """Compute 64-bit difference hash on EXIF-normalized grayscale image."""
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    bits = 0
    for row in range(hash_size):
        row_start = row * (hash_size + 1)
        for col in range(hash_size):
            if pixels[row_start + col] > pixels[row_start + col + 1]:
                bits |= 1 << (row * hash_size + col)
    return bits


def hamming_dist(h1: int, h2: int) -> int:
    return (h1 ^ h2).bit_count()


def classify_primary(name: str) -> tuple[str, str, str]:
    """Phân loại theo mốc thời gian thực tế trong tên file."""
    if name.startswith("2022-07-30"):
        if name == HERO_FILENAME or name == "2022-07-30 071246.jpg":
            return (
                "tap-the-indeco",
                "Tập thể & Sắc xanh INDECO",
                "Đại gia đình INDECO trên boong tàu Vịnh Hạ Long",
            )
        return (
            "tap-the-indeco",
            "Tập thể & Sắc xanh INDECO",
            "Sáng bình minh trên Vịnh Hạ Long · 30/07/2022",
        )
    if name.startswith("2022-07-29 16") or name.startswith("2022-07-29 17"):
        return (
            "tap-the-indeco",
            "Tập thể & Sắc xanh INDECO",
            "Khoảnh khắc trên du thuyền Doris Cruise · 29/07/2022",
        )
    # 18:xx - 20:xx: Gala kỷ niệm 20 năm
    return (
        "dem-gala-20-nam",
        "Đêm Gala 20 Năm",
        "Đêm Gala Kỷ niệm 20 Năm INDECO · Doris Cruise",
    )


def classify_uploaded(name: str) -> tuple[str, str, str]:
    pool_kids = {
        "media_1796891856810_8a27188d.jpg": "Niềm vui mùa hè trên vịnh Hạ Long",
        "media_1796891856817_d9b72366.jpg": "Khoảnh khắc hồn nhiên đáng nhớ",
        "media_1796891856823_0e356e78.jpg": "Ánh mắt trong veo ngày hội ngộ",
        "media_1796891857166_299a03af.jpg": "Năng lượng tươi trẻ thế hệ tiếp nối",
        "media_1796891857230_2147912e.jpg": "Tuổi thơ rạng rỡ trong làn nước mát",
        "media_1796891857171_1d4dd344.jpg": "Nụ cười ấm áp của đại gia đình",
        "media_1796891857180_f7b4af92.jpg": "Bình yên giữa vịnh biển xanh",
    }
    if name in pool_kids:
        return ("gia-dinh-niem-vui", "Gia đình & Niềm vui", pool_kids[name])
    return (
        "tap-the-indeco",
        "Tập thể & Sắc xanh INDECO",
        "Rạng rỡ sắc xanh INDECO trên du thuyền Doris Cruise",
    )


def gather_sources() -> list[dict]:
    sources = []
    # 1. Primary folder (higher resolution originals first)
    for p in sorted(PRIMARY_DIR.iterdir()):
        if not p.is_file():
            continue
        if p.name in SKIP_NAMES:
            continue
        if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".heic"}:
            continue
        cat, cat_label, title = classify_primary(p.name)
        sources.append(
            {
                "path": p,
                "category": cat,
                "categoryLabel": cat_label,
                "title": title,
                "is_hero": p.name == HERO_FILENAME,
            }
        )

    # 2. Uploaded folder (extra photos not already in primary)
    if UPLOAD_DIR.exists():
        for p in sorted(UPLOAD_DIR.iterdir()):
            if not p.is_file() or p.name in SKIP_NAMES:
                continue
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".heic"}:
                continue
            cat, cat_label, title = classify_uploaded(p.name)
            sources.append(
                {
                    "path": p,
                    "category": cat,
                    "categoryLabel": cat_label,
                    "title": title,
                    "is_hero": False,
                }
            )
    return sources


def process_all() -> list[dict]:
    # Clean old generated thumbs & full so no stale files remain
    if THUMBS_DIR.exists():
        shutil.rmtree(THUMBS_DIR)
    if FULL_DIR.exists():
        shutil.rmtree(FULL_DIR)
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    sources = gather_sources()
    seen_md5 = set()
    seen_hashes: list[int] = []
    results = []
    skipped_dups = 0

    idx = 0
    for item in sources:
        src_path: Path = item["path"]
        raw_bytes = src_path.read_bytes()
        file_md5 = hashlib.md5(raw_bytes).hexdigest()
        if file_md5 in seen_md5:
            skipped_dups += 1
            continue
        seen_md5.add(file_md5)

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            img_hash = dhash(img)
            if any(hamming_dist(img_hash, h) <= 4 for h in seen_hashes):
                skipped_dups += 1
                continue
            seen_hashes.append(img_hash)

            idx += 1
            photo_id = f"indeco-20-nam-{idx:02d}"

            # Full version (max edge 1600px, quality 88)
            full_img = img.copy()
            full_img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            full_path = FULL_DIR / f"{photo_id}.jpg"
            full_img.save(full_path, "JPEG", quality=88, optimize=True, progressive=True)
            fw, fh = full_img.size

            # Thumb version (max edge 680px, quality 80)
            thumb_img = img.copy()
            thumb_img.thumbnail((680, 680), Image.Resampling.LANCZOS)
            thumb_path = THUMBS_DIR / f"{photo_id}.jpg"
            thumb_img.save(thumb_path, "JPEG", quality=80, optimize=True, progressive=True)

            results.append(
                {
                    "id": photo_id,
                    "category": item["category"],
                    "categoryLabel": item["categoryLabel"],
                    "title": item["title"],
                    "thumb": f"assets/images/thumbs/{photo_id}.jpg",
                    "full": f"assets/images/full/{photo_id}.jpg",
                    "downloadName": f"{photo_id}.jpg",
                    "width": fw,
                    "height": fh,
                    "orientation": "landscape" if fw >= fh else "portrait",
                    "featured": item["is_hero"],
                }
            )

    # Put hero photo first so gallery & hero stay consistent, or keep chronological
    manifest_path = DATA_DIR / "photos.json"
    manifest_path.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    total_mb = sum(f.stat().st_size for f in FULL_DIR.iterdir()) / (1024 * 1024)
    thumbs_mb = sum(f.stat().st_size for f in THUMBS_DIR.iterdir()) / (1024 * 1024)
    print(f"[OK] Tổng số ảnh duy nhất: {len(results)} (đã lọc {skipped_dups} ảnh trùng)")
    print(f"[OK] Dung lượng full/: {total_mb:.2f} MB | thumbs/: {thumbs_mb:.2f} MB")
    return results


def build_og_cover() -> None:
    img_dir = PROJECT_DIR / "assets" / "images"
    og_w, og_h = 1200, 630
    canvas = Image.new("RGB", (og_w, og_h), "#0B1D3A")
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([18, 18, og_w - 19, og_h - 19], outline="#C9A253", width=2)
    draw.rectangle([26, 26, og_w - 27, og_h - 27], outline="#5A4A28", width=1)

    hero_src = PRIMARY_DIR / HERO_FILENAME
    with Image.open(hero_src) as hero:
        hero = ImageOps.exif_transpose(hero).convert("RGB")
        # Full team group photo fits beautifully in landscape right panel (620x420) or full-width lower/right
        panel_w, panel_h = 620, 440
        fitted = ImageOps.fit(
            hero, (panel_w, panel_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)
        )
        photo_x, photo_y = 532, 95
        draw.rectangle(
            [photo_x - 3, photo_y - 3, photo_x + panel_w + 2, photo_y + panel_h + 2],
            outline="#D4AF61",
            width=3,
        )
        canvas.paste(fitted, (photo_x, photo_y))

    if LOGO_SRC.exists():
        with Image.open(LOGO_SRC) as logo:
            logo_sm = logo.convert("RGBA").resize((72, 72), Image.Resampling.LANCZOS)
            badge = Image.new("RGBA", (84, 84), (255, 255, 255, 0))
            bdraw = ImageDraw.Draw(badge)
            bdraw.rounded_rectangle([0, 0, 83, 83], radius=18, fill=(248, 246, 240, 245))
            badge.paste(logo_sm, (6, 6), logo_sm)
            canvas.paste(badge.convert("RGB"), (54, 60))

    font_tag = load_font(18, bold=True)
    font_title = load_font(52, bold=True)
    font_sub = load_font(25, bold=True)
    font_body = load_font(21, bold=False)
    font_footer = load_font(18, bold=False)

    draw.text((154, 72), "CÔNG TY CỔ PHẦN", fill="#D4AF61", font=font_tag)
    draw.text((154, 98), "ĐẦU TƯ PHÁT TRIỂN CÔNG NGHIỆP", fill="#F4EFE6", font=font_tag)

    draw.text((54, 186), "20 NĂM", fill="#E5C57B", font=font_title)
    draw.text((54, 248), "INDECO", fill="#FFFFFF", font=font_title)

    draw.line([(54, 326), (225, 326)], fill="#C9A253", width=3)

    draw.text((54, 348), "30.07.2002 – 30.07.2022", fill="#E5C57B", font=font_sub)
    draw.text((54, 396), "Album Kỷ Niệm Tại Vịnh Hạ Long", fill="#F4EFE6", font=font_body)
    draw.text((54, 430), "Quà tặng tri ân đại gia đình INDECO", fill="#B8C7DC", font=font_body)

    draw.text((54, 540), "Trân trọng gửi tặng: Nguyễn Kiêm Thành", fill="#D4AF61", font=font_footer)

    og_path = img_dir / "og-cover.jpg"
    canvas.save(og_path, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"[OK] Đã cập nhật og-cover.jpg ({og_w}x{og_h}, {og_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    process_all()
    build_og_cover()
