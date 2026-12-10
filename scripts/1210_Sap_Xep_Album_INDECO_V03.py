# -*- coding: utf-8 -*-
"""
V03: Chọn lọc & sắp xếp lại thứ tự hiển thị chuyên nghiệp:
1. Ưu tiên hàng đầu: Ảnh tập thể Đại gia đình INDECO trên boong tàu Vịnh Hạ Long.
2. Tiếp theo: Các khoảnh khắc Đêm Gala 20 Năm (pháo hoa, cắt bánh, vinh danh, nâng ly, văn nghệ).
3. Sau cùng: Các khoảnh khắc đồng nghiệp & gia đình trên vịnh (lược bớt ảnh cá nhân lặp lại).
"""

import json
from pathlib import Path

PROJ = Path(r"D:\WebQuaTang\indeco-20-nam-ha-long")
DATA_PATH = PROJ / "assets" / "data" / "photos.json"

# Thứ tự tuyển chọn chuyên nghiệp (theo ID gốc indeco-20-nam-XX)
CURATED_ORDER = [
    # --- 1. TẬP THỂ ĐẠI GIA ĐÌNH INDECO (Đưa lên đầu) ---
    ("57", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Toàn thể đại gia đình INDECO tại Vịnh Hạ Long"),
    ("54", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Tập thể anh em INDECO rạng rỡ trên boong tàu Doris Cruise"),
    ("55", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Sắc xanh rạng ngời của các nữ thành viên & gia đình INDECO"),
    ("56", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Khoảnh khắc gắn kết đầy năng lượng trên boong tàu"),
    ("52", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Đội ngũ INDECO vững vàng hướng tới chặng đường mới"),

    # --- 2. ĐÊM GALA KỶ NIỆM 20 NĂM (Pháo hoa, cắt bánh, vinh danh, bàn tiệc) ---
    ("43", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Pháo hoa rực sáng chúc mừng 20 năm thành lập INDECO"),
    ("40", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Nghi thức cắt bánh mừng sinh nhật 20 năm INDECO"),
    ("42", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khoảnh khắc trang trọng nâng ly khai tiệc 20 năm của BLĐ Công ty"),
    ("35", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khen thưởng tập thể Phòng Kinh Doanh"),
    ("22", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Các thành viên INDECO lưu giữ kỷ niệm Đêm Gala"),
    ("23", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Đại gia đình các thế hệ INDECO hội ngộ"),
    ("20", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Ban lãnh đạo và thành viên chủ chốt tại Đêm Gala"),
    ("24", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khoảnh khắc gắn bó của những người đồng hành"),
    ("25", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tự hào 20 năm chung một mái nhà INDECO"),
    ("26", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Nụ cười rạng rỡ trên sân khấu Doris Cruise"),
    ("27", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tri ân những đóng góp bền bỉ suốt hai thập kỷ"),
    ("28", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Cái bắt tay gắn kết tình đồng nghiệp"),
    ("33", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tri ân các thành viên gắn bó với công ty từ những ngày đầu"),
    ("34", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tri ân những thành viên xuất sắc đã đóng góp cho sự phát triển của công ty"),
    ("37", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tặng quà khen thưởng cho Phòng Hành Chính"),
    ("38", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khen thưởng và chúc mừng tập thể Phòng Hành Chính"),
    ("39", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tri ân những cựu thành viên gắn bó với Công ty từ ngày đầu thành lập"),
    ("44", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Nâng ly chúc mừng tại bàn tiệc Đêm Gala"),
    ("45", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Không khí ấm áp, thân tình bên bàn tiệc"),
    ("31", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Cùng nhau sẻ chia niềm vui ngày hội ngộ"),
    ("30", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Lời phát biểu tri ân của Giám đốc trong đêm Gala kỷ niệm 20 năm"),
    ("32", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Phát biểu của Chủ tịch HĐQT tại Đêm Gala 20 Năm"),
    ("46", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Cái ôm ấm áp đầy xúc động trên sân khấu"),
    ("47", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Tiết mục biểu diễn piano góp vui Đêm Gala"),
    ("48", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Giao lưu tài năng trẻ trên sân khấu"),
    ("49", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Không khí sôi nổi phần giao lưu Đêm Gala"),
    ("50", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khoảnh khắc vui tươi cùng MC chương trình"),
    ("51", "dem-gala-20-nam", "Đêm Gala 20 Năm", "Khép lại đêm tiệc với nhiều tiếng cười"),

    # --- 3. KHOẢNH KHẮC TRÊN VỊNH HẠ LONG (Đồng nghiệp & gia đình, lược bỏ ảnh cá nhân lặp) ---
    ("10", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Thư giãn trên boong tàu Doris Cruise"),
    ("05", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Đồng hành cùng nhau giữa non nước Hạ Long"),
    ("01", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Hướng mắt về vịnh biển di sản"),
    ("06", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Khoảnh khắc bình yên bên người thân"),
    ("13", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Dấu ấn trên boong tàu Doris Cruise"),
    ("11", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Nụ cười hiền hậu của người thân trong đoàn"),
    ("09", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Tuổi thơ rạng rỡ trong làn nước mát"),
    ("04", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Niềm vui mùa hè của thế hệ tiếp nối"),
    ("07", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Khoảnh khắc hồn nhiên đáng nhớ"),
    ("02", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Năng lượng tươi trẻ trên vịnh Hạ Long"),
    ("19", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Nụ cười rạng rỡ trong làn nước mát trên du thuyền"),
    ("15", "tap-the-indeco", "Tập thể & Sắc xanh INDECO", "Phút giây lắng đọng ngắm cảnh vịnh Hạ Long"),
]


def main():
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    by_num = {item["id"].replace("indeco-20-nam-", ""): item for item in raw}

    curated = []
    for num, cat, cat_label, title in CURATED_ORDER:
        if num not in by_num:
            continue
        item = dict(by_num[num])
        item["category"] = cat
        item["categoryLabel"] = cat_label
        item["title"] = title
        curated.append(item)

    DATA_PATH.write_text(
        json.dumps(curated, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    tap_the = sum(1 for x in curated if x["category"] == "tap-the-indeco")
    gala = sum(1 for x in curated if x["category"] == "dem-gala-20-nam")
    print(f"[OK] Đã tuyển chọn & sắp xếp lại {len(curated)} ảnh (Tập thể & Hạ Long: {tap_the} | Đêm Gala: {gala})")


if __name__ == "__main__":
    main()
