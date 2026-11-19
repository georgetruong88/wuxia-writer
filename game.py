#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║          KIẾM BÚT GIANG HỒ  劍筆江湖  v1.0                     ║
║   Wuxia Writing Simulator | Luyện Viết Tiểu Thuyết Võ Hiệp     ║
╚══════════════════════════════════════════════════════════════════╝
Chạy: python game.py
Yêu cầu: Python 3.8+  |  pip install rich  (tùy chọn, đẹp hơn)
"""

import os, sys, json, re, random, datetime, textwrap
from pathlib import Path

# ── Rich UI (optional) ──────────────────────────────────────────
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt, Confirm
    from rich.rule import Rule
    from rich.text import Text
    from rich.columns import Columns
    console = Console()
    HAS_RICH = True
except ImportError:
    console = None
    HAS_RICH = False

# ── Paths ───────────────────────────────────────────────────────
# Khi chạy từ PyInstaller binary hoặc zipapp,
# dùng ~/.kiembutgianghо/ để lưu dữ liệu (thiết bị).
_src = Path(__file__)
if _src.suffix == '.pyz' or not _src.parent.is_dir() or str(_src).endswith('.pyz'):
    BASE_DIR = Path.home() / ".kiembutgianghо"
else:
    # Chạy từ source hoặc PyInstaller binary
    import sys as _sys
    if getattr(_sys, 'frozen', False):
        BASE_DIR = Path(_sys.executable).parent
    else:
        BASE_DIR = _src.parent
SAVES_DIR     = BASE_DIR / "saves"
PORTFOLIO_DIR = BASE_DIR / "portfolio"
BASE_DIR.mkdir(parents=True, exist_ok=True)
SAVES_DIR.mkdir(exist_ok=True)
PORTFOLIO_DIR.mkdir(exist_ok=True)

# ════════════════════════════════════════════════════════════════
#  GAME DATA
# ════════════════════════════════════════════════════════════════

VERSION = "1.0.0"

LEVELS = [
    {"id":0,"name":"Bạch Đinh Học Đồ",     "cn":"白丁學徒","badge":"🖊️ ","min_xp":0},
    {"id":1,"name":"Thư Sinh Lãng Tử",     "cn":"書生浪子","badge":"📜 ","min_xp":120},
    {"id":2,"name":"Giang Hồ Tân Thủ",     "cn":"江湖新手","badge":"⚔️ ","min_xp":350},
    {"id":3,"name":"Môn Phái Đệ Tử",       "cn":"門派弟子","badge":"🏯 ","min_xp":700},
    {"id":4,"name":"Nội Môn Cao Thủ",      "cn":"內門高手","badge":"🌊 ","min_xp":1200},
    {"id":5,"name":"Chưởng Môn Trưởng Lão","cn":"掌門長老","badge":"🦅 ","min_xp":1900},
    {"id":6,"name":"Tông Sư Đại Hiệp",     "cn":"宗師大俠","badge":"🐉 ","min_xp":2800},
    {"id":7,"name":"Võ Lâm Minh Chủ",      "cn":"武林盟主","badge":"⭐ ","min_xp":4000},
    {"id":8,"name":"Kim Dung Tái Thế",      "cn":"金庸再世","badge":"🌟 ","min_xp":6000},
]

CRITERIA = ["van_phong","nhan_vat","tinh_tiet","boi_canh","ngon_ngu"]
CRITERIA_VN = {
    "van_phong":"Văn Phong",
    "nhan_vat":"Nhân Vật",
    "tinh_tiet":"Tình Tiết",
    "boi_canh":"Bối Cảnh",
    "ngon_ngu":"Ngôn Ngữ",
}

# Xếp loại  (tổng /500)
GRADE_TABLE = [
    (450,"S","🌟 Kim Dung Cấp",  "Tuyệt tác! Ngòi bút đã chạm đến cảnh giới Kim Dung - Cổ Long!"),
    (400,"A","⭐ Cổ Long Cấp",   "Xuất sắc! Kiếm bút sắc bén như Tiểu Lý Phi Đao của Lý Tầm Hoan!"),
    (350,"B","🦅 Lương Vũ Sinh Cấp","Tốt! Vững chắc như pháo đài Thiếu Lâm, đầy tiềm năng phát triển!"),
    (300,"C","⚔️ Cao Thủ Giang Hồ","Khá! Nội công đã có nền tảng, tiếp tục luyện tập mỗi ngày!"),
    (250,"D","📜 Môn Sinh",       "Trung bình. Đọc thêm, chú tâm hơn vào từng tiêu chí."),
    (0,  "F","🖊️ Bạch Đinh",     "Chưa đạt. Đọc nhiều hơn, viết lại. Thất bại là mẹ thành công!"),
]

WUXIA_WORDS = [
    "giang hồ","võ công","kiếm pháp","nội công","khinh công","chưởng pháp",
    "môn phái","đại hiệp","hiệp sĩ","tuyệt kỹ","chiêu thức","bí kíp",
    "kiếm khí","chân khí","thần công","ám khí","trang chủ","bang chủ",
    "giáo chủ","chưởng môn","sư phụ","đệ tử","thiếu lâm","võ đang",
    "hoa sơn","trung nguyên","tây vực","giang hồ","võ lâm","kiếm khách",
    "sư huynh","sư đệ","sư muội","đại ca","huynh đài","tiền bối",
    "hậu bối","lão tiền bối","cô nương","công tử","lão nhân gia",
]

MASTER_QUOTES = [
    ("Kim Dung",      "Hành hiệp trượng nghĩa, kiếm ý tùy tâm. Mỗi nhân vật là một cuộc đời thật sự."),
    ("Cổ Long",       "Giang hồ không chỉ là kiếm — là rượu, là đêm khuya, là nỗi cô đơn không tên."),
    ("Lương Vũ Sinh", "Anh hùng tóc bạc, nhưng lòng vẫn trẻ như thời hàn vi buổi đầu lập nghiệp."),
    ("Ngoạ Long Sinh","Mỗi nhát kiếm đều mang theo tâm tư người cầm — đó là linh hồn của võ hiệp."),
    ("Ôn Thụy An",    "Giang hồ không có chỗ cho kẻ yếu đuối, nhưng lại đầy chỗ cho tình yêu chân thật."),
    ("Kim Dung",      "Người viết giỏi phải biết nhìn cuộc đời qua đôi mắt nhân vật, không phải của mình."),
    ("Cổ Long",       "Câu văn ngắn như kiếm nhanh. Câu văn dài như trăng đêm — mỗi thứ có vẻ đẹp riêng."),
    ("Kim Dung",      "Thế giới rộng lớn, lòng người phức tạp — đó chính là giang hồ trong văn chương."),
    ("Lương Vũ Sinh", "Trước khi viết võ công, phải hiểu tâm công. Chiêu thức là hình, tâm ý là thần."),
    ("Ôn Thụy An",    "Một phản diện hay hơn ngàn anh hùng tẻ nhạt. Khắc họa kẻ ác là thử thách thật sự."),
    ("Ngoạ Long Sinh","Bối cảnh không chỉ là phong cảnh — nó là tâm trạng được hóa thân thành cảnh vật."),
    ("Cổ Long",       "Kết thúc câu chuyện không phải là kết thúc — là một câu hỏi còn đọng lại trong lòng."),
]

# ════════════════════════════════════════════════════════════════
#  MISSIONS
# ════════════════════════════════════════════════════════════════

MISSIONS = [

  # ───── CẤP 0: BẠCH ĐINH ────────────────────────────────────────
  {
    "id":"L0M1","level":0,"type":"writing","xp":30,
    "title":"Gặp Gỡ Đầu Tiên",
    "sub":"Nhiệm vụ nhập môn — Mô tả ngoại cảnh",
    "desc":(
      "Mọi câu chuyện võ hiệp đều bắt đầu bằng một cuộc gặp gỡ.\n\n"
      "Hãy viết cảnh một THIẾU NIÊN lần đầu đặt chân vào một thị trấn "
      "nhỏ ven đường, cảm nhận bầu không khí giang hồ lần đầu tiên.\n\n"
      "Yêu cầu: Tối thiểu 200 chữ. Mô tả ngoại cảnh, cảm xúc nhân vật, "
      "và ít nhất một nhân vật phụ."
    ),
    "tips":[
      "Bắt đầu bằng một chi tiết CỤ THỂ, không phải 'Trời hôm đó...'",
      "Dùng cả 5 giác quan: nhìn, nghe, ngửi, chạm, cảm nhận",
      "Đặt một câu hỏi trong đầu nhân vật để tạo sự tò mò",
    ],
    "example":"Bụi đường còn vương trên vai áo trắng khi Lý Minh bước qua cổng thị trấn. Mùi rượu từ quán trọ đầu phố quyện với tiếng mài kiếm đều đều trong ngõ hẻm...",
    "min_chars":200,
  },
  {
    "id":"L0M2","level":0,"type":"analysis","xp":20,
    "title":"Học Từ Kim Dung",
    "sub":"Phân tích kỹ thuật viết của bậc thầy",
    "desc":(
      "Đọc đoạn văn mẫu dưới đây rồi PHÂN TÍCH:\n\n"
      "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
      "\"Quách Tĩnh ngẩng đầu nhìn bầu trời đêm đầy sao. Hoàng Dung\n"
      "nằm bên cạnh, hơi thở đều đặn. Mười năm giang hồ, bao nhiêu\n"
      "sinh tử, bao nhiêu ân oán — tất cả như ngọn nến trước gió,\n"
      "chỉ còn khoảnh khắc này là thật.\"\n"
      "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
      "Viết 100–150 chữ phân tích: Tác giả dùng kỹ thuật gì để tạo cảm xúc? "
      "Chỉ ra ít nhất 2 kỹ thuật cụ thể."
    ),
    "tips":[
      "Chú ý hình ảnh 'bầu trời đêm đầy sao' — không gian tạo tâm trạng gì?",
      "Đối lập: 'Mười năm sinh tử' >< 'khoảnh khắc này là thật'",
      "Nhịp câu ngắn ở cuối tạo hiệu ứng dừng lại — như dấu chấm hỏi",
    ],
    "example":None,
    "min_chars":100,
  },
  {
    "id":"L0M3","level":0,"type":"homework","xp":15,
    "title":"Bài Tập Về Nhà: 100 Chữ Mỗi Ngày",
    "sub":"Xây dựng thói quen viết lách",
    "desc":(
      "Nhiệm vụ đặc biệt — không cần hoàn hảo, chỉ cần VIẾT.\n\n"
      "Mô tả cảnh này: Một lão võ sĩ già ngồi uống rượu một mình trong\n"
      "quán trọ vắng vào đêm khuya. Hắn đặt kiếm lên bàn.\n\n"
      "Yêu cầu: Tối thiểu 100 chữ. Viết liên tục không dừng — đừng sửa\n"
      "khi đang viết. Xong rồi hẵng đọc lại."
    ),
    "tips":[
      "Đặt hẹn giờ 10 phút và viết không ngừng tay",
      "Đừng xóa, đừng sửa — cứ viết tiếp",
      "Sau khi xong mới đọc lại và nhận xét bản thân",
    ],
    "example":None,
    "min_chars":100,
  },
  {
    "id":"L0CP","level":0,"type":"checkpoint","xp":55,
    "title":"🏆 CHECKPOINT CẤP 0: Bài Kiểm Tra Nhập Môn",
    "sub":"Cửa ải đầu tiên — Viết đoạn mở đầu",
    "desc":(
      "ĐÂY LÀ BÀI KIỂM TRA để lên CẤP 1 (Thư Sinh Lãng Tử)!\n\n"
      "Viết đoạn MỞ ĐẦU hoàn chỉnh (300–500 chữ) cho một câu chuyện\n"
      "võ hiệp của RIÊNG BẠN. Đoạn mở đầu phải:\n\n"
      "  1. Giới thiệu nhân vật chính\n"
      "  2. Thiết lập bối cảnh giang hồ\n"
      "  3. Tạo tình huống kịch tính hoặc bí ẩn kéo người đọc vào\n\n"
      "Yêu cầu: 300–500 chữ. Phải có đủ cả 3 yếu tố trên."
    ),
    "tips":[
      "In medias res: Bắt đầu ở giữa hành động, không phải từ đầu",
      "Câu ĐẦU TIÊN phải khiến người đọc muốn đọc câu tiếp theo",
      "Kết thúc đoạn bằng một câu hỏi hoặc bí ẩn chưa giải đáp",
    ],
    "example":None,
    "min_chars":300,
  },

  # ───── CẤP 1: THƯ SINH ─────────────────────────────────────────
  {
    "id":"L1M1","level":1,"type":"writing","xp":40,
    "title":"Xây Dựng Nhân Vật Sống Động",
    "sub":"Linh hồn của câu chuyện",
    "desc":(
      "Kim Dung từng nói: 'Nhân vật phải sống như người thật.'\n\n"
      "Tạo một nhân vật võ hiệp và viết cảnh GIỚI THIỆU họ (300–400 chữ).\n"
      "Nhân vật cần có:\n"
      "  • Xuất thân rõ ràng\n"
      "  • Tính cách đặc biệt — một điểm mạnh, một điểm yếu\n"
      "  • Động lực cụ thể (muốn gì? sợ gì?)\n"
      "  • Một thói quen hoặc chi tiết nhỏ đặc trưng"
    ),
    "tips":[
      "Tránh nhân vật 'hoàn hảo' — khiếm khuyết mới là điều tạo nên con người thật",
      "Xuất thân ảnh hưởng cách nói chuyện, đi đứng, ăn mặc",
      "Cho nhân vật một thói quen nhỏ: vuốt râu, chơi khăn, huýt sáo...",
    ],
    "example":None,
    "min_chars":300,
  },
  {
    "id":"L1M2","level":1,"type":"writing","xp":45,
    "title":"Cảnh Chiến Đấu Đầu Tiên",
    "sub":"Nhịp điệu và hành động",
    "desc":(
      "Cổ Long viết: 'Kiếm nhanh nhất không phải kiếm tay — mà kiếm lòng.'\n\n"
      "Viết cảnh ĐẤU KIẾM ngắn (250–350 chữ) giữa hai nhân vật. Cảnh đấu\n"
      "phải truyền tải cả hành động vật lý LẪN trạng thái tâm lý.\n\n"
      "Yêu cầu: 250–350 chữ. Không chỉ mô tả kỹ thuật — phải có CẢM XÚC."
    ),
    "tips":[
      "Câu NGẮN = hành động nhanh. Câu DÀI = suy nghĩ, cảm xúc",
      "Mô tả âm thanh: tiếng kiếm chạm nhau, tiếng thở gấp, gió rít",
      "Đừng liệt kê chiêu — tập trung vào cảm giác của người trong cuộc",
    ],
    "example":None,
    "min_chars":250,
  },
  {
    "id":"L1M3","level":1,"type":"writing","xp":40,
    "title":"Đối Thoại Giang Hồ",
    "sub":"Tiếng nói riêng của từng nhân vật",
    "desc":(
      "Viết một đoạn HỘI THOẠI (200–300 chữ) giữa:\n"
      "  → Một lão tiền bối (60+ tuổi, từng trải)\n"
      "  → Một thiếu niên trẻ tuổi (16–20, bồng bột)\n\n"
      "Tính cách của cả hai phải thể hiện QUA LỜI NÓI, không qua mô tả.\n"
      "Kèm theo hành động trong khi nói (đừng chỉ dùng 'hắn nói')."
    ),
    "tips":[
      "Người già nói khác người trẻ: chậm rãi, dùng điển tích, ẩn dụ",
      "Subtext: điều KHÔNG nói thường quan trọng hơn điều nói",
      "Thay 'hắn nói rằng' bằng hành động: 'Lão đặt chén xuống'",
    ],
    "example":None,
    "min_chars":200,
  },
  {
    "id":"L1HW","level":1,"type":"homework","xp":20,
    "title":"Bài Tập Về Nhà: Nhật Ký Giang Hồ",
    "sub":"Viết nhật ký từ góc nhìn nhân vật của bạn",
    "desc":(
      "Viết một trang nhật ký (150–250 chữ) từ góc nhìn nhân vật chính\n"
      "của BẠN — hoặc một nhân vật mới bạn muốn thử.\n\n"
      "Nhật ký ghi lại một ngày bình thường trên giang hồ:\n"
      "hôm đó hắn/nàng gặp ai, thấy gì, nghĩ gì, cảm thấy thế nào.\n\n"
      "Viết theo ngôi thứ NHẤT: 'Hôm nay ta...'"
    ),
    "tips":[
      "Ngôi thứ nhất cho phép đi sâu vào nội tâm hơn",
      "Chi tiết bình thường (ăn gì, đường ra sao) làm câu chuyện thật hơn",
      "Kết nhật ký bằng một suy nghĩ hoặc câu hỏi chưa giải được",
    ],
    "example":None,
    "min_chars":150,
  },
  {
    "id":"L1CP","level":1,"type":"checkpoint","xp":70,
    "title":"🏆 CHECKPOINT CẤP 1: Chương Đầu Tiên",
    "sub":"Thử thách lớn — Viết chương 1 hoàn chỉnh",
    "desc":(
      "ĐÂY LÀ BÀI KIỂM TRA để lên CẤP 2 (Giang Hồ Tân Thủ)!\n\n"
      "Viết CHƯƠNG 1 hoàn chỉnh (600–900 chữ) của tiểu thuyết võ hiệp\n"
      "của bạn. Chương phải có:\n\n"
      "  1. Hook — câu/đoạn mở hấp dẫn\n"
      "  2. Giới thiệu nhân vật chính\n"
      "  3. Sự kiện thay đổi cuộc đời nhân vật\n"
      "  4. Cliffhanger kết chương"
    ),
    "tips":[
      "Sự kiện thay đổi: mất thầy, phát hiện bí mật, gặp kẻ thù nguy hiểm",
      "Cliffhanger không cần kịch tính — có thể là một câu hỏi bí ẩn",
      "Đọc lại, cắt bỏ đoạn 'thừa' — ít là nhiều trong văn xuôi",
    ],
    "example":None,
    "min_chars":600,
  },

  # ───── CẤP 2: GIANG HỒ TÂN THỦ ────────────────────────────────
  {
    "id":"L2M1","level":2,"type":"writing","xp":50,
    "title":"Xây Dựng Thế Giới Võ Lâm",
    "sub":"Giang hồ rộng lớn — môn phái của riêng bạn",
    "desc":(
      "Thiết kế và mô tả một MÔN PHÁI VÕ LÂM hư cấu (300–450 chữ).\n\n"
      "Phải bao gồm:\n"
      "  • Tên phái, địa điểm (núi, sông, vùng đất)\n"
      "  • Lịch sử sáng lập và truyền thừa\n"
      "  • Phong cách võ công đặc trưng\n"
      "  • Văn hóa, quy tắc, triết lý nội bộ\n"
      "  • Điểm đặc biệt — điều gì làm phái này khác biệt?"
    ),
    "tips":[
      "Địa lý ảnh hưởng văn hóa: núi cao → người cứng rắn, sông nước → người linh hoạt",
      "Triết lý thể hiện trong TÊN CHIÊU THỨC — hãy đặt tên 2–3 chiêu",
      "Mâu thuẫn nội tại (chia bè phái trong môn) làm câu chuyện thú vị hơn",
    ],
    "example":None,
    "min_chars":300,
  },
  {
    "id":"L2M2","level":2,"type":"writing","xp":50,
    "title":"Phản Diện Đáng Nhớ",
    "sub":"Kẻ thù làm nên anh hùng",
    "desc":(
      "Kim Dung nổi tiếng với phản diện CÓ CHIỀU SÂU. Đông Phương Bất Bại,\n"
      "Tiêu Viễn Sơn, Kim Mao Sư Vương — đều có lý do để ta hiểu họ.\n\n"
      "Tạo một NHÂN VẬT PHẢN DIỆN (300–400 chữ) với:\n"
      "  • Động lực có thể HIỂU ĐƯỢC (không phải 'ác vì bản chất')\n"
      "  • Câu chuyện bi kịch trong quá khứ\n"
      "  • Ít nhất một điểm mà người đọc có thể cảm thông"
    ),
    "tips":[
      "Phản diện hay nhất là người TIN RẰNG họ đang làm điều đúng",
      "Cho phản diện một điều để yêu, để bảo vệ — dù cách làm sai",
      "Tránh kiểu 'sinh ra đã ác' — bi kịch tạo nên kẻ ác mới đáng nhớ",
    ],
    "example":None,
    "min_chars":300,
  },
  {
    "id":"L2M3","level":2,"type":"analysis","xp":30,
    "title":"So Sánh Văn Phong: Kim Dung vs Cổ Long",
    "sub":"Học từ hai phong cách khác biệt",
    "desc":(
      "Đọc hai đoạn sau và phân tích sự khác biệt văn phong:\n\n"
      "─── Kim Dung ───────────────────────────────────────────────\n"
      "\"Đoàn Dự nói: 'Chúng ta đã kết nghĩa huynh đệ, sinh tử cùng nhau.'\n"
      "Kiều Phong im lặng hồi lâu, rồi gật đầu. Trên khuôn mặt người\n"
      "Khất Đan đó, lần đầu tiên xuất hiện một nụ cười thật sự.\"\n\n"
      "─── Cổ Long ────────────────────────────────────────────────\n"
      "\"Đêm rất dài. Rượu rất nồng. Lý Tầm Hoan không ngủ được.\n"
      "Hắn không biết mình đang chờ điều gì. Hay là hắn biết —\n"
      "chính vì biết nên mới không dám ngủ.\"\n\n"
      "Viết 150–200 chữ phân tích: Mỗi người có điểm mạnh gì? Khi nào\n"
      "nên học Kim Dung, khi nào nên học Cổ Long?"
    ),
    "tips":[
      "Kim Dung: tường thuật rõ ràng, nhân vật sử thi, bối cảnh lịch sử",
      "Cổ Long: văn ngắn gọn, nội tâm, bí ẩn, không khí hơn hành động",
      "Không ai tốt hơn — phụ thuộc vào CÂU CHUYỆN bạn muốn kể",
    ],
    "example":None,
    "min_chars":150,
  },
  {
    "id":"L2CP","level":2,"type":"checkpoint","xp":85,
    "title":"🏆 CHECKPOINT CẤP 2: Đại Cương Tiểu Thuyết",
    "sub":"Thử thách lớn — Phác thảo toàn bộ cốt truyện",
    "desc":(
      "ĐÂY LÀ BÀI KIỂM TRA để lên CẤP 3 (Môn Phái Đệ Tử)!\n\n"
      "Phác thảo toàn bộ cốt truyện cho một tiểu thuyết võ hiệp ngắn\n"
      "(10–15 chương). Viết bản tóm tắt 500–700 chữ gồm:\n\n"
      "  • SETUP: Thế giới, nhân vật chính, trạng thái ban đầu\n"
      "  • RISING ACTION: Các biến cố đẩy câu chuyện tiến lên\n"
      "  • CLIMAX: Đỉnh điểm xung đột\n"
      "  • RESOLUTION: Kết thúc\n"
      "  • Danh sách 5–7 nhân vật chính + vai trò mỗi người"
    ),
    "tips":[
      "Nghĩ KẾT THÚC trước — biết điểm đến mới dễ vạch đường đi",
      "Mỗi nhân vật cần arc riêng, không chỉ phục vụ nhân vật chính",
      "Xung đột trung tâm phải liên quan đến CHỦ ĐỀ bạn muốn khám phá",
    ],
    "example":None,
    "min_chars":500,
  },

  # ───── CẤP 3: MÔN PHÁI ĐỆ TỬ ─────────────────────────────────
  {
    "id":"L3M1","level":3,"type":"writing","xp":60,
    "title":"Cảnh Tình Cảm & Nội Tâm",
    "sub":"Trái tim của câu chuyện võ hiệp",
    "desc":(
      "Ngoạ Long Sinh viết: 'Kiếm không giết người — tình cảm mới giết người.'\n\n"
      "Viết cảnh hai nhân vật — một nam, một nữ — gặp nhau lần đầu\n"
      "hoặc chia tay (400–500 chữ). Thể hiện tình cảm QUA:\n"
      "  • Hành động, không phải câu nói trực tiếp\n"
      "  • Chi tiết nhỏ (ánh mắt, tay run, bước chân chậm lại)\n"
      "  • Điều nhân vật MUỐN NÓI nhưng không nói được"
    ),
    "tips":[
      "Show, don't tell: Đừng viết 'hắn yêu nàng' — hãy CHỨNG MINH điều đó",
      "Chi tiết vật lý nhỏ tạo cảm xúc lớn hơn mọi lời mô tả trực tiếp",
      "Khoảng lặng và im lặng đôi khi nói nhiều hơn mọi lời nói",
    ],
    "example":None,
    "min_chars":400,
  },
  {
    "id":"L3M2","level":3,"type":"writing","xp":65,
    "title":"Màn Tiết Lộ Bí Mật",
    "sub":"Twist và kỳ bí trong cốt truyện",
    "desc":(
      "Mọi tiểu thuyết võ hiệp hay đều có khoảnh khắc TIẾT LỘ sốc người đọc.\n\n"
      "Viết cảnh một nhân vật phát hiện ra sự thật lớn (400–500 chữ):\n"
      "ví dụ sư phụ là kẻ thù năm xưa, người yêu là gián điệp, hay\n"
      "bản thân nhân vật có nguồn gốc bí ẩn.\n\n"
      "Yêu cầu: Phản ứng của nhân vật phải đa lớp — không chỉ sốc, "
      "mà còn phủ nhận, đau đớn, tức giận, và cuối cùng quyết định."
    ),
    "tips":[
      "Dẫn dắt đến revelation từ từ — đừng 'phát nổ' ngay từ đầu",
      "Phản ứng của nhân vật quan trọng hơn bản thân sự tiết lộ",
      "Gợi ý clue trước đó (foreshadowing) làm twist có chiều sâu",
    ],
    "example":None,
    "min_chars":400,
  },
  {
    "id":"L3CP","level":3,"type":"checkpoint","xp":100,
    "title":"🏆 CHECKPOINT CẤP 3: Ba Chương Liên Hoàn",
    "sub":"Thử thách lớn — Viết 3 chương liên tiếp",
    "desc":(
      "ĐÂY LÀ BÀI KIỂM TRA để lên CẤP 4 (Nội Môn Cao Thủ)!\n\n"
      "Viết 3 CHƯƠNG LIÊN TIẾP (tổng 1200–1800 chữ) từ tiểu thuyết\n"
      "của bạn. Ba chương phải:\n\n"
      "  • Có cung bậc cảm xúc khác nhau (hành động / tình cảm / bí ẩn)\n"
      "  • Kết nối mạch truyện liền mạch\n"
      "  • Nhân vật phát triển qua từng chương\n"
      "  • Mỗi chương có mở đầu, cao điểm, kết thúc riêng"
    ),
    "tips":[
      "Mỗi chương là một 'câu chuyện nhỏ' có đầu có đuôi",
      "Đọc lại chương trước khi viết chương sau để giữ nhất quán",
      "Pace thay đổi: chương nhanh xen chương chậm tạo nhịp điệu",
    ],
    "example":None,
    "min_chars":1200,
  },
]

# ════════════════════════════════════════════════════════════════
#  GRADING ENGINE
# ════════════════════════════════════════════════════════════════

def grade(text: str, mission: dict) -> dict:
    """Chấm điểm văn bản theo 5 tiêu chí. Trả về dict kết quả."""
    words  = text.split()
    chars  = len(text)
    wcount = len(words)
    sents  = [s.strip() for s in re.split(r'[.!?…。！？]', text) if s.strip()]

    # ── 1. Văn Phong ────────────────────────────────────────────
    vp = 45
    if sents:
        avg = sum(len(s.split()) for s in sents) / len(sents)
        if 7 <= avg <= 22: vp += 15
        elif 5 <= avg <= 28: vp += 8
        lens = [len(s.split()) for s in sents]
        variance = (max(lens) - min(lens)) if len(lens) > 1 else 0
        if variance >= 12: vp += 18
        elif variance >= 6: vp += 10
    imagery = ["như","tựa","giống","bóng","ánh","hương","tiếng","dường như","tựa như","ví như"]
    vp += min(22, sum(text.lower().count(w) for w in imagery) * 3)
    vp = min(100, vp)

    if vp >= 82: vp_fb = "✅ Văn phong đa dạng, hình ảnh sinh động. Xuất sắc!"
    elif vp >= 62: vp_fb = "📝 Văn phong ổn. Đa dạng hóa độ dài câu và thêm hình ảnh so sánh."
    else: vp_fb = "⚠️ Cần cải thiện văn phong. Thử xen câu ngắn-dài, thêm ẩn dụ, so sánh."

    # ── 2. Nhân Vật ─────────────────────────────────────────────
    nv = 38
    char_cues = ["hắn","nàng","lão","tiểu","cô nương","công tử","cảm thấy",
                 "nghĩ rằng","nhớ lại","muốn","sợ","vui","buồn","tức","lo lắng",
                 "mỉm cười","cau mày","thở dài","ngẩng đầu","cúi đầu"]
    nv += min(32, sum(text.lower().count(w) for w in char_cues) * 2)
    dlg = (text.count('"') + text.count('"') + text.count('"')
           + text.count('—') + text.count('–') + text.count('«') + text.count('»'))
    if dlg >= 6: nv += 30
    elif dlg >= 3: nv += 18
    elif dlg >= 1: nv += 8
    nv = min(100, nv)

    if nv >= 82: nv_fb = "✅ Nhân vật sống động, có cảm xúc và đối thoại rõ ràng!"
    elif nv >= 62: nv_fb = "📝 Nhân vật ổn. Thêm suy nghĩ nội tâm và hành động nhỏ."
    else: nv_fb = "⚠️ Nhân vật mờ nhạt. Thêm cảm xúc, hội thoại, và chi tiết đặc trưng."

    # ── 3. Tình Tiết ────────────────────────────────────────────
    tt = 38
    min_c = mission.get("min_chars", 100)
    if chars >= min_c * 1.5: tt += 32
    elif chars >= min_c: tt += 20
    elif chars >= min_c * 0.6: tt += 8
    connectors = ["sau đó","bỗng nhiên","đột nhiên","cuối cùng","tuy nhiên",
                  "nhưng","vì vậy","thế là","lúc này","bấy giờ","khi đó",
                  "trong lúc","trong khi","bất ngờ","từ từ","dần dần"]
    tt += min(30, sum(text.lower().count(w) for w in connectors) * 4)
    tt = min(100, tt)

    if tt >= 82: tt_fb = "✅ Tình tiết mạch lạc, diễn biến rõ ràng. Tốt lắm!"
    elif tt >= 62: tt_fb = "📝 Tình tiết ổn. Thêm từ nối và đẩy diễn biến lên."
    else: tt_fb = "⚠️ Tình tiết rời rạc. Xây dựng theo: mở → xung đột → cao trào."

    # ── 4. Bối Cảnh ─────────────────────────────────────────────
    bc = 38
    wx_cnt = sum(text.lower().count(w) for w in WUXIA_WORDS)
    bc += min(36, wx_cnt * 6)
    sensory = ["nhìn","nghe","ngửi","cảm","ánh sáng","bóng tối","tiếng",
               "mùi","lạnh","nóng","gió","mưa","nắng","trăng","sao","sương","khói"]
    bc += min(26, sum(text.lower().count(w) for w in sensory) * 3)
    bc = min(100, bc)

    if bc >= 82: bc_fb = "✅ Bối cảnh võ lâm sống động, không khí giang hồ rõ ràng!"
    elif bc >= 62: bc_fb = "📝 Bối cảnh ổn. Thêm từ ngữ võ hiệp và chi tiết cảm quan."
    else: bc_fb = "⚠️ Bối cảnh mờ nhạt. Dùng từ giang hồ, thêm chi tiết thời tiết/cảnh vật."

    # ── 5. Ngôn Ngữ ─────────────────────────────────────────────
    ng = 45
    all_w = re.findall(r'\b\w+\b', text.lower())
    if len(all_w) > 20:
        ratio = len(set(all_w)) / len(all_w)
        if ratio > 0.72: ng += 32
        elif ratio > 0.55: ng += 18
        elif ratio > 0.40: ng += 8
    puncts = set(re.findall(r'[,.:!?;:\-()\[\]]', text))
    ng += min(23, len(puncts) * 4)
    ng = min(100, ng)

    if ng >= 82: ng_fb = "✅ Ngôn ngữ phong phú, từ vựng đa dạng!"
    elif ng >= 62: ng_fb = "📝 Ngôn ngữ ổn. Tránh lặp từ, dùng từ đồng nghĩa."
    else: ng_fb = "⚠️ Ngôn ngữ hạn chế, lặp từ nhiều. Đọc thêm truyện để mở rộng vốn từ."

    scores = {"van_phong":vp,"nhan_vat":nv,"tinh_tiet":tt,"boi_canh":bc,"ngon_ngu":ng}
    fbs    = {"van_phong":vp_fb,"nhan_vat":nv_fb,"tinh_tiet":tt_fb,"boi_canh":bc_fb,"ngon_ngu":ng_fb}
    total  = sum(scores.values())

    grade_letter, grade_title, grade_msg = "F","🖊️ Bạch Đinh","Chưa đạt."
    for thr, gl, gt, gm in GRADE_TABLE:
        if total >= thr:
            grade_letter, grade_title, grade_msg = gl, gt, gm
            break

    return {
        "scores": scores, "feedbacks": fbs,
        "total": total, "max": 500,
        "grade": grade_letter, "grade_title": grade_title, "grade_msg": grade_msg,
        "word_count": wcount, "char_count": chars,
    }


# ════════════════════════════════════════════════════════════════
#  PHÚC KHẢO — Review lại bài cũ
# ════════════════════════════════════════════════════════════════

def review_old_work(player):
    """Đọc lại và chấm điểm lại bài viết cũ."""
    files = list(PORTFOLIO_DIR.glob(f"{_safe(player.name)}_*.txt"))
    if not files:
        _print("\n  Chưa có tác phẩm nào để phúc khảo!\n")
        input("  Enter để quay lại...")
        return

    _print("\n── Tác phẩm có thể phúc khảo ──")
    for i, f in enumerate(sorted(files)[-10:], 1):
        _print(f"  {i}. {f.name}")

    try:
        idx = int(input("\n  Chọn số bài (0 để hủy): ")) - 1
        if idx < 0: return
        fpath = sorted(files)[-10:][idx]
    except (ValueError, IndexError):
        _print("  Lựa chọn không hợp lệ.")
        input("  Enter..."); return

    content = fpath.read_text(encoding="utf-8")
    # Extract writing after the separator
    parts = content.split("═" * 30)
    writing = parts[-1].strip() if len(parts) > 1 else content

    _print(f"\n  📄 Đang phúc khảo: {fpath.name}\n")

    # Show original text
    if HAS_RICH:
        console.print(Panel(writing[:800] + ("..." if len(writing)>800 else ""),
                            title="Nội dung bài viết", border_style="dim"))
    else:
        print(writing[:800] + ("..." if len(writing) > 800 else ""))

    input("\n  Nhấn Enter để xem điểm phúc khảo...")

    # Regrade
    result = grade(writing, {"min_chars": 100})
    _show_grade(result)
    _print("\n💡 NHẬN XÉT PHÚC KHẢO:")
    _print("  Hãy so sánh điểm này với lần chấm đầu tiên.")
    _print("  Bạn đã tiến bộ ở điểm nào? Còn yếu ở đâu?")
    _print("  Thử viết lại đoạn văn đó và xem điểm có cải thiện không!\n")
    input("  Enter để quay lại...")


# ════════════════════════════════════════════════════════════════
#  PLAYER
# ════════════════════════════════════════════════════════════════

def _safe(name: str) -> str:
    return re.sub(r'[^\w\-]', '_', name)

class Player:
    def __init__(self, name: str):
        self.name = name
        self.xp   = 0
        self.completed = []      # mission ids
        self.portfolio = []      # [{title,date,grade,score,words}]
        self.streak    = 0
        self.last_date = None
        self.total_words = 0
        self.created = datetime.datetime.now().isoformat()

    # ── persistence ──────────────────────────────────────────────
    @property
    def save_path(self) -> Path:
        return SAVES_DIR / f"{_safe(self.name)}.json"

    def save(self):
        self.save_path.write_text(json.dumps(self.__dict__, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, name: str):
        p = cls(name)
        data = json.loads((SAVES_DIR / f"{_safe(name)}.json").read_text(encoding="utf-8"))
        p.__dict__.update(data)
        return p

    @classmethod
    def exists(cls, name: str) -> bool:
        return (SAVES_DIR / f"{_safe(name)}.json").exists()

    # ── level logic ───────────────────────────────────────────────
    def level_info(self) -> dict:
        lvl = LEVELS[0]
        for l in LEVELS:
            if self.xp >= l["min_xp"]:
                lvl = l
        return lvl

    def xp_to_next(self) -> int:
        li = self.level_info()
        nxt = li["id"] + 1
        if nxt >= len(LEVELS): return 0
        return LEVELS[nxt]["min_xp"] - self.xp

    def add_xp(self, n: int) -> bool:
        old = self.level_info()["id"]
        self.xp += n
        return self.level_info()["id"] > old

    def update_streak(self):
        today = datetime.date.today().isoformat()
        if self.last_date is None:
            self.streak = 1
        elif self.last_date == today:
            pass
        elif self.last_date == (datetime.date.today()-datetime.timedelta(1)).isoformat():
            self.streak += 1
        else:
            self.streak = 1
        self.last_date = today

    def available_missions(self):
        li = self.level_info()
        return [m for m in MISSIONS
                if m["level"] <= li["id"] and m["id"] not in self.completed]

    def total_by_level(self, lvl_id: int):
        ids = [m["id"] for m in MISSIONS if m["level"] == lvl_id]
        done = [i for i in ids if i in self.completed]
        return len(done), len(ids)


# ════════════════════════════════════════════════════════════════
#  UI HELPERS
# ════════════════════════════════════════════════════════════════

def _cls():
    os.system("cls" if os.name == "nt" else "clear")

def _print(msg="", **kw):
    if HAS_RICH:
        console.print(msg, **kw)
    else:
        print(msg)

def _rule(title=""):
    if HAS_RICH:
        console.print(Rule(title, style="gold1"))
    else:
        print(f"\n{'─'*60}  {title}  {'─'*60}\n" if title else "─"*70)

def _input(prompt=""):
    if HAS_RICH:
        return Prompt.ask(f"[cyan]{prompt}[/cyan]")
    return input(f"{prompt}: ").strip()

def _panel(content, title="", border="blue"):
    if HAS_RICH:
        console.print(Panel(content, title=f"[bold]{title}[/bold]", border_style=border))
    else:
        if title: print(f"\n  ── {title} ──")
        print(content)

def _show_stats(player: Player):
    li = player.level_info()
    xtn = player.xp_to_next()
    done, total = 0, 0
    for m in MISSIONS:
        total += 1
        if m["id"] in player.completed: done += 1

    if HAS_RICH:
        t = Table(show_header=False, box=None, padding=(0,1))
        t.add_column(style="dim", width=22)
        t.add_column(style="bold")
        t.add_row("Bút Danh:", f"[cyan]{player.name}[/cyan]")
        t.add_row("Cấp Độ:", f"{li['badge']}{li['name']}  [dim]({li['cn']})[/dim]")
        t.add_row("Kinh Nghiệm:", f"[yellow]{player.xp} XP[/yellow]" +
                  (f"  [dim](+{xtn} XP lên cấp)[/dim]" if xtn else "  [gold1]MAX ✓[/gold1]"))
        t.add_row("Chuỗi Ngày:", f"[green]{player.streak} ngày[/green] 🔥")
        t.add_row("Nhiệm Vụ:", f"[magenta]{done}/{total}[/magenta] hoàn thành")
        t.add_row("Tổng Chữ:", f"[blue]{player.total_words:,}[/blue] chữ đã viết")
        console.print(Panel(t, title="[bold gold1]📊 Hồ Sơ Kiếm Bút[/bold gold1]", border_style="gold1"))
    else:
        print(f"\n  ┌─ HỒ SƠ KIẾM BÚT ─────────────────────────────────┐")
        print(f"  │  Bút Danh   : {player.name}")
        print(f"  │  Cấp Độ     : {li['badge']}{li['name']} ({li['cn']})")
        print(f"  │  Kinh Nghiệm: {player.xp} XP" + (f" (+{xtn} XP lên cấp)" if xtn else " MAX"))
        print(f"  │  Chuỗi Ngày : {player.streak} ngày 🔥")
        print(f"  │  Nhiệm Vụ   : {done}/{total} hoàn thành")
        print(f"  │  Tổng Chữ   : {player.total_words:,} chữ")
        print(f"  └────────────────────────────────────────────────────┘")

TYPE_ICON = {"writing":"✍️ ","analysis":"🔍","homework":"📚","checkpoint":"🏆"}
TYPE_NAME = {"writing":"VIẾT VĂN","analysis":"PHÂN TÍCH","homework":"BÀI TẬP","checkpoint":"CHECKPOINT"}
TYPE_CLR  = {"writing":"green","analysis":"cyan","homework":"yellow","checkpoint":"red"}

def _show_mission(m: dict):
    icon  = TYPE_ICON.get(m["type"],"📝")
    color = TYPE_CLR.get(m["type"],"white")
    header = f"{icon} [{TYPE_NAME.get(m['type'],m['type'])}]  {m['title']}"
    body = m["desc"] + f"\n\n[yellow]💰 Phần thưởng: +{m['xp']} XP[/yellow]"

    if m.get("tips"):
        body += "\n\n[cyan]💡 Gợi ý từ bậc thầy:[/cyan]"
        for t in m["tips"]:
            body += f"\n  • {t}"
    if m.get("example"):
        body += f"\n\n[dim]📖 Ví dụ mở đầu:\n{m['example']}[/dim]"

    if HAS_RICH:
        console.print(Panel(body, title=f"[bold {color}]{header}[/bold {color}]",
                            subtitle=f"[dim]{m['sub']}[/dim]", border_style=color))
    else:
        print(f"\n{'='*70}")
        print(f"  {header}")
        print(f"  {m['sub']}")
        print(f"{'='*70}")
        print(m["desc"])
        print(f"\n  Phần thưởng: +{m['xp']} XP")
        if m.get("tips"):
            print("\n  💡 Gợi ý:")
            for t in m["tips"]: print(f"    • {t}")
        if m.get("example"):
            print(f"\n  📖 Ví dụ: {m['example']}")

def _show_grade(result: dict):
    g = result["grade"]
    gc = {"S":"gold1","A":"yellow","B":"green","C":"cyan","D":"white","F":"red"}
    color = gc.get(g,"white")

    if HAS_RICH:
        t = Table(title="📊 Bảng Điểm Chi Tiết", show_header=True,
                  header_style="bold magenta")
        t.add_column("Tiêu Chí", style="cyan", width=20)
        t.add_column("Điểm", justify="center", width=10)
        t.add_column("Nhận Xét", width=50)
        for c in CRITERIA:
            sc = result["scores"][c]
            cl = "green" if sc>=80 else "yellow" if sc>=60 else "red"
            bar = "█"*int(sc/10) + "░"*(10-int(sc/10))
            t.add_row(CRITERIA_VN[c], f"[{cl}]{sc}/100[/{cl}]",
                      f"[{cl}]{bar}[/{cl}]  {result['feedbacks'][c]}")
        console.print(t)

        console.print(Panel(
            f"[bold {color}]{result['grade_title']}[/bold {color}]\n\n"
            f"[italic]{result['grade_msg']}[/italic]\n\n"
            f"[dim]📝 ~{result['word_count']} từ  |  {result['char_count']} ký tự[/dim]",
            title=f"[bold {color}]TỔNG ĐIỂM: {result['total']}/500  ─  Hạng {g}[/bold {color}]",
            border_style=color
        ))
    else:
        print("\n" + "═"*60)
        print("  📊 BẢNG ĐIỂM")
        print("═"*60)
        for c in CRITERIA:
            sc = result["scores"][c]
            bar = "█"*int(sc/10) + "░"*(10-int(sc/10))
            print(f"  {CRITERIA_VN[c]:<20} {sc:>3}/100  {bar}")
            print(f"    → {result['feedbacks'][c]}")
        print(f"\n  TỔNG ĐIỂM: {result['total']}/500  |  Hạng: {g}  {result['grade_title']}")
        print(f"  {result['grade_msg']}")
        print(f"  ~{result['word_count']} từ  |  {result['char_count']} ký tự")
        print("═"*60)

def _multiline_input() -> str | None:
    """Thu thập bài viết nhiều dòng. Gõ '---' để kết thúc, 'SKIP' để bỏ qua."""
    if HAS_RICH:
        console.print("\n[dim]Gõ '---' trên một dòng riêng khi hoàn thành. Gõ 'SKIP' để bỏ qua.[/dim]\n")
    else:
        print("\nGõ '---' trên một dòng riêng khi hoàn thành. Gõ 'SKIP' để bỏ qua.\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "---":
            break
        if line.strip().upper() == "SKIP":
            return None
        lines.append(line)
    return "\n".join(lines)

def _quote():
    author, q = random.choice(MASTER_QUOTES)
    _panel(f'[italic]"{q}"[/italic]\n\n[dim]— {author}[/dim]',
           title="💬 Danh Ngôn Giang Hồ", border="dim")


# ════════════════════════════════════════════════════════════════
#  MISSION RUNNER
# ════════════════════════════════════════════════════════════════

def run_mission(player: Player, mission: dict):
    _cls()
    _show_mission(mission)
    _print()

    prompts = {
        "analysis":   "✍️  Viết phân tích của bạn bên dưới:",
        "homework":   "✍️  Bắt đầu viết! Đừng nghĩ quá — cứ viết:",
        "checkpoint": "✍️  Đây là bài kiểm tra. Hãy cố gắng hết sức:",
        "writing":    "✍️  Bắt đầu viết bài của bạn:",
    }
    _print(f"\n[bold cyan]{prompts.get(mission['type'], '✍️  Viết:')}")
    writing = _multiline_input()

    if writing is None:
        _print("\n⚠️  Đã bỏ qua nhiệm vụ.")
        input("\nEnter để tiếp tục..."); return

    if len(writing.strip()) < 30:
        _print("\n⚠️  Bài viết quá ngắn! Nhiệm vụ chưa hoàn thành.")
        input("\nEnter để tiếp tục..."); return

    # Chấm điểm
    result = grade(writing, mission)
    _cls()
    _show_grade(result)

    # Lưu tác phẩm vào portfolio
    date_str  = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    fname     = PORTFOLIO_DIR / f"{_safe(player.name)}_{mission['id']}_{date_str}.txt"
    sep       = "═" * 30
    fname.write_text(
        f"NHIỆM VỤ: {mission['title']}\n"
        f"NGÀY    : {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        f"ĐIỂM    : {result['total']}/500  (Hạng {result['grade']})\n"
        f"{sep}\n\n{writing}\n",
        encoding="utf-8"
    )

    # XP
    xp_base  = mission["xp"]
    xp_bonus = {"S":25,"A":18,"B":12,"C":6,"D":0,"F":0}.get(result["grade"],0)
    xp_total = xp_base + xp_bonus

    _print()
    if HAS_RICH:
        console.print(f"[bold green]✨  Hoàn thành! +{xp_total} XP[/bold green]" +
                      (f"  [yellow](+{xp_bonus} thưởng hạng {result['grade']})[/yellow]" if xp_bonus else ""))
    else:
        print(f"\n✨ Hoàn thành! +{xp_total} XP" + (f" (+{xp_bonus} thưởng)" if xp_bonus else ""))

    leveled = player.add_xp(xp_total)
    player.completed.append(mission["id"])
    player.portfolio.append({
        "id": mission["id"], "title": mission["title"],
        "date": datetime.datetime.now().isoformat(),
        "grade": result["grade"], "score": result["total"],
        "words": result["word_count"],
    })
    player.total_words += result["word_count"]
    player.update_streak()
    player.save()

    if leveled:
        li = player.level_info()
        _print()
        if HAS_RICH:
            console.print(Panel(
                f"[bold gold1]🎉 THĂNG CẤP![/bold gold1]\n\n"
                f"Bạn đã đạt cấp độ mới:\n"
                f"[bold yellow]{li['badge']}{li['name']}  ({li['cn']})[/bold yellow]\n\n"
                f"[dim]Giang hồ rộng mở — hành trình tiếp tục![/dim]",
                border_style="gold1"
            ))
        else:
            print(f"\n🎉 THĂNG CẤP! Bạn đã đạt: {li['badge']}{li['name']}")

    _print()
    _quote()
    input("\nEnter để tiếp tục...")


# ════════════════════════════════════════════════════════════════
#  PORTFOLIO VIEW
# ════════════════════════════════════════════════════════════════

def show_portfolio(player: Player):
    _cls()
    _rule("📚  Hồ Sơ Tác Phẩm")
    gc = {"S":"gold1","A":"yellow","B":"green","C":"cyan","D":"white","F":"red"}

    if not player.portfolio:
        _print("\n  Chưa có tác phẩm nào. Hãy hoàn thành nhiệm vụ đầu tiên!\n")
    else:
        entries = player.portfolio[-15:]
        if HAS_RICH:
            t = Table(show_header=True, header_style="bold cyan")
            t.add_column("#", width=4, justify="right")
            t.add_column("Nhiệm Vụ", width=32)
            t.add_column("Ngày", width=12)
            t.add_column("Hạng", width=5, justify="center")
            t.add_column("Điểm", width=8, justify="right")
            t.add_column("Từ", width=6, justify="right")
            for i, e in enumerate(entries, 1):
                cl = gc.get(e["grade"],"white")
                t.add_row(str(i), e["title"], e["date"][:10],
                          f"[{cl}]{e['grade']}[/{cl}]",
                          f"{e['score']}/500", str(e["words"]))
            console.print(t)
        else:
            for i, e in enumerate(entries, 1):
                print(f"  {i:>2}. [{e['grade']}] {e['title']:<35} {e['date'][:10]}  {e['score']}/500")

    _print(f"\n  📁 File đầy đủ tại: [dim]{PORTFOLIO_DIR}[/dim]")
    _print(f"  📝 Tổng chữ đã viết: [bold]{player.total_words:,}[/bold]")
    input("\nEnter để quay lại...")


# ════════════════════════════════════════════════════════════════
#  LEVEL MAP
# ════════════════════════════════════════════════════════════════

def show_level_map(player: Player):
    _cls()
    _rule("🗺️   Bản Đồ Võ Học")
    li = player.level_info()

    for lvl in LEVELS:
        done, total = player.total_by_level(lvl["id"])
        locked = lvl["id"] > li["id"]
        current = lvl["id"] == li["id"]

        if HAS_RICH:
            if locked:
                status = f"[dim]🔒 Cần {LEVELS[lvl['id']]['min_xp']} XP[/dim]"
            elif current:
                status = f"[yellow]⚔️  Đang ở đây  ({done}/{total} nhiệm vụ)[/yellow]"
            else:
                status = f"[green]✅ Hoàn thành ({done}/{total})[/green]"
            console.print(f"  {lvl['badge']}{lvl['name']:<22} [dim]{lvl['cn']}[/dim]  {status}")
        else:
            if locked:
                mark = "🔒"
            elif current:
                mark = "▶"
            else:
                mark = "✅"
            print(f"  {mark} {lvl['badge']}{lvl['name']} ({lvl['cn']}) — {done}/{total}")

    _print()
    input("Enter để quay lại...")


# ════════════════════════════════════════════════════════════════
#  MAIN MENU
# ════════════════════════════════════════════════════════════════

def main_menu(player: Player):
    while True:
        _cls()

        if HAS_RICH:
            console.print(Panel.fit(
                "[bold gold1]KIẾM BÚT GIANG HỒ[/bold gold1]  [dim]劍筆江湖[/dim]",
                border_style="gold1", padding=(0,4)
            ))
        else:
            print("╔══════════════════════════════╗")
            print("║   KIẾM BÚT GIANG HỒ 劍筆江湖║")
            print("╚══════════════════════════════╝")

        _show_stats(player)

        avail = player.available_missions()
        _print()
        _rule("MENU CHÍNH")
        _print()
        _print("  [bold]1.[/bold]  📋  Danh sách nhiệm vụ")
        _print("  [bold]2.[/bold]  ⚔️   Thực hiện nhiệm vụ")
        _print("  [bold]3.[/bold]  📚  Hồ sơ tác phẩm của tôi")
        _print("  [bold]4.[/bold]  🔄  Phúc khảo bài cũ")
        _print("  [bold]5.[/bold]  🗺️   Bản đồ cấp độ")
        _print("  [bold]6.[/bold]  💬  Nghe danh ngôn bậc thầy")
        _print("  [bold]7.[/bold]  🚪  Thoát game")
        _print()

        if avail:
            n = len(avail)
            _print(f"  [yellow]📌 Có {n} nhiệm vụ đang chờ ngươi![/yellow]")
        else:
            _print("  [green]✅ Đã hoàn thành tất cả nhiệm vụ khả dụng![/green]")
        _print()

        choice = _input("Chọn").strip()

        if choice == "1":
            _cls()
            _rule("📋  Danh Sách Nhiệm Vụ")
            li = player.level_info()
            for m in MISSIONS:
                done   = m["id"] in player.completed
                locked = m["level"] > li["id"]
                icon   = TYPE_ICON.get(m["type"],"📝")
                xp_str = f"+{m['xp']} XP"
                if done:
                    _print(f"  ✅ [dim]{icon}[{m['id']}] {m['title']} ({xp_str})[/dim]")
                elif locked:
                    _print(f"  🔒 [dim]{icon}[{m['id']}] {m['title']} — Cần Cấp {m['level']}[/dim]")
                else:
                    _print(f"  📌 [bold]{icon}[{m['id']}] {m['title']}[/bold] [yellow]({xp_str})[/yellow]")
            _print()
            input("Enter để quay lại...")

        elif choice == "2":
            if not avail:
                _print("\n  Không có nhiệm vụ nào khả dụng!\n")
                input("Enter để tiếp tục..."); continue
            _cls()
            _rule("⚔️  Chọn Nhiệm Vụ")
            for i, m in enumerate(avail, 1):
                icon = TYPE_ICON.get(m["type"],"📝")
                _print(f"  [bold]{i}.[/bold] {icon} {m['title']}  [yellow](+{m['xp']} XP)[/yellow]")
                _print(f"      [dim]{m['sub']}[/dim]")
            _print()
            try:
                idx = int(_input("Chọn số nhiệm vụ")) - 1
                if 0 <= idx < len(avail):
                    run_mission(player, avail[idx])
                else:
                    _print("Lựa chọn không hợp lệ."); input("Enter...")
            except ValueError:
                _print("Lựa chọn không hợp lệ."); input("Enter...")

        elif choice == "3":
            show_portfolio(player)

        elif choice == "4":
            _cls()
            review_old_work(player)

        elif choice == "5":
            show_level_map(player)

        elif choice == "6":
            _cls()
            _quote()
            input("\nEnter để quay lại...")

        elif choice == "7":
            _print("\n[bold]Tạm biệt, đại hiệp! Giang hồ chờ ngươi trở lại! 🙏[/bold]\n")
            break


# ════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════════

def new_game() -> Player:
    _cls()
    if HAS_RICH:
        console.print(Panel.fit(
            "[bold gold1]KIẾM BÚT GIANG HỒ  劍筆江湖[/bold gold1]\n"
            "[dim]Wuxia Writing Simulator v1.0[/dim]",
            border_style="gold1", padding=(1,4)
        ))
        console.print("\n[bold]⚔️  TẠO NHÂN VẬT MỚI[/bold]\n")
    else:
        print("╔══════════════════════════════╗")
        print("║   KIẾM BÚT GIANG HỒ          ║")
        print("╚══════════════════════════════╝")
        print("\nTẠO NHÂN VẬT MỚI\n")

    name = _input("Nhập bút danh của bạn").strip() or "Vô Danh Kiếm Khách"
    player = Player(name)
    player.update_streak()
    player.save()

    _cls()
    _panel(
        f"[bold]Chào mừng, [cyan]{name}[/cyan]![/bold]\n\n"
        "Ngươi bắt đầu hành trình từ một [dim]Bạch Đinh Học Đồ[/dim] —\n"
        "chưa biết gì về giang hồ, chưa biết gì về ngòi bút.\n\n"
        "Qua từng nhiệm vụ, từng trang viết, từng đêm thao thức,\n"
        "ngươi sẽ rèn giũa văn chương như kiếm khách rèn kiếm.\n\n"
        "[bold gold1]Con đường Kim Dung Tái Thế — bắt đầu từ đây.[/bold gold1]",
        title="🎉 Nhập Môn Giang Hồ", border="gold1"
    )
    input("\nEnter để bắt đầu hành trình...")
    return player


def main():
    _cls()
    if HAS_RICH:
        console.print(Panel.fit(
            "[bold gold1]KIẾM BÚT GIANG HỒ  劍筆江湖[/bold gold1]\n"
            "[dim]Wuxia Writing Simulator v1.0[/dim]",
            border_style="gold1", padding=(1,6)
        ))
    else:
        print("╔══════════════════════════════════════╗")
        print("║  KIẾM BÚT GIANG HỒ  劍筆江湖  v1.0  ║")
        print("╚══════════════════════════════════════╝")

    saves = list(SAVES_DIR.glob("*.json"))
    _print()

    if saves:
        _print("  [bold]1.[/bold]  Bắt đầu mới")
        _print("  [bold]2.[/bold]  Tiếp tục game cũ")
        _print()
        choice = _input("Chọn").strip()
    else:
        choice = "1"

    if choice == "2" and saves:
        if len(saves) == 1:
            data = json.loads(saves[0].read_text(encoding="utf-8"))
            player = Player.load(data["name"])
        else:
            _print("\nDanh sách nhân vật:")
            names = []
            for i, s in enumerate(saves, 1):
                d = json.loads(s.read_text(encoding="utf-8"))
                names.append(d["name"])
                _print(f"  {i}. {d['name']}  ({d.get('xp',0)} XP)")
            try:
                idx = int(_input("Chọn số")) - 1
                player = Player.load(names[idx])
            except Exception:
                player = Player.load(names[0])

        player.update_streak()
        player.save()
        _print(f"\n[green]Chào mừng trở lại, {player.name}![/green]")
        input("Enter để tiếp tục...")
    else:
        player = new_game()

    main_menu(player)


if __name__ == "__main__":
    main()
