# ⚔️ KIẾM BÚT GIANG HỒ  劍筆江湖
### Wuxia Writing Simulator v1.0
> *Trò chơi luyện viết tiểu thuyết võ hiệp theo phong cách Kim Dung, Cổ Long, Lương Vũ Sinh...*

---

## 🎮 Giới Thiệu

**Kiếm Bút Giang Hồ** là một trò chơi giả lập terminal giúp bạn rèn luyện kỹ năng viết tiểu thuyết võ hiệp. Từ một **Bạch Đinh Học Đồ** không biết gì, bạn sẽ tiến đến **Kim Dung Tái Thế** qua từng nhiệm vụ viết văn được thiết kế chuyên biệt.

---

## ⚙️ Cài Đặt & Chạy

### Kali Linux / Ubuntu / macOS
```bash
cd ~/wuxia-writer
chmod +x run.sh
./run.sh
```
Hoặc:
```bash
pip install rich
python3 game.py
```

### Windows 11
Double-click **`run.bat`** — hoặc:
```cmd
cd C:\path\to\wuxia-writer
pip install rich
python game.py
```

> **Yêu cầu:** Python 3.8+  |  `rich` (tùy chọn, tạo giao diện đẹp hơn)

---

## 🗺️ Hệ Thống Cấp Độ (9 cấp)

| Cấp | Danh Hiệu | XP Cần |
|-----|-----------|--------|
| 0 | 🖊️ Bạch Đinh Học Đồ 白丁學徒 | 0 |
| 1 | 📜 Thư Sinh Lãng Tử 書生浪子 | 120 |
| 2 | ⚔️ Giang Hồ Tân Thủ 江湖新手 | 350 |
| 3 | 🏯 Môn Phái Đệ Tử 門派弟子 | 700 |
| 4 | 🌊 Nội Môn Cao Thủ 內門高手 | 1,200 |
| 5 | 🦅 Chưởng Môn Trưởng Lão 掌門長老 | 1,900 |
| 6 | 🐉 Tông Sư Đại Hiệp 宗師大俠 | 2,800 |
| 7 | ⭐ Võ Lâm Minh Chủ 武林盟主 | 4,000 |
| 8 | 🌟 Kim Dung Tái Thế 金庸再世 | 6,000 |

---

## 📋 Loại Nhiệm Vụ

| Icon | Loại | Mô Tả |
|------|------|--------|
| ✍️ | **Viết Văn** | Bài viết sáng tác chính — nhân vật, cảnh chiến đấu, tình cảm |
| 🔍 | **Phân Tích** | Học từ các bậc thầy — Kim Dung, Cổ Long, Lương Vũ Sinh |
| 📚 | **Bài Tập Về Nhà** | Viết tự do, xây dựng thói quen hàng ngày |
| 🏆 | **Checkpoint** | Bài kiểm tra lên cấp — yêu cầu cao hơn, XP nhiều hơn |

---

## 📊 Hệ Thống Chấm Điểm

Mỗi bài viết được chấm theo **5 tiêu chí** (mỗi tiêu chí tối đa 100 điểm):

| Tiêu Chí | Mô Tả |
|----------|--------|
| **Văn Phong** | Đa dạng câu văn, hình ảnh, ẩn dụ, nhịp điệu |
| **Nhân Vật** | Chiều sâu, cảm xúc, hội thoại, hành động |
| **Tình Tiết** | Mạch truyện, diễn biến, từ nối, độ dài |
| **Bối Cảnh** | Từ vựng võ hiệp, giác quan, không khí giang hồ |
| **Ngôn Ngữ** | Từ vựng đa dạng, không lặp, dấu câu phong phú |

### Xếp Loại (tổng /500)
| Điểm | Hạng | Danh Hiệu |
|------|------|-----------|
| 450–500 | **S** | 🌟 Kim Dung Cấp |
| 400–449 | **A** | ⭐ Cổ Long Cấp |
| 350–399 | **B** | 🦅 Lương Vũ Sinh Cấp |
| 300–349 | **C** | ⚔️ Cao Thủ Giang Hồ |
| 250–299 | **D** | 📜 Môn Sinh |
| 0–249   | **F** | 🖊️ Bạch Đinh |

---

## 🔄 Tính Năng Phúc Khảo

Chọn **"Phúc khảo bài cũ"** từ menu để:
- Đọc lại tác phẩm đã nộp
- Chấm điểm lại với góc nhìn mới
- So sánh sự tiến bộ theo thời gian

---

## 💾 Lưu Trữ

- **Tiến độ game:** `saves/<tên>.json`
- **Tác phẩm đầy đủ:** `portfolio/<tên>_<missionID>_<ngày>.txt`
- Mỗi bài viết được lưu tự động sau khi nộp

---

## 💡 Cách Chơi Hiệu Quả

1. **Chơi mỗi ngày** — chuỗi ngày liên tiếp (streak) giúp bạn duy trì thói quen
2. **Đừng bỏ qua bài phân tích** — học từ Kim Dung/Cổ Long là cách học nhanh nhất
3. **Phúc khảo thường xuyên** — so sánh bài cũ và mới để thấy sự tiến bộ
4. **Mục tiêu thực tế:** Hạng B trở lên là đang viết tốt

---

*"Kiếm trong tay, tình trong lòng — đó là người giang hồ thực sự."* — Cổ Long
