"""Cấu hình hằng số, màu sắc, prompt mẫu và kịch bản dự phòng cho Horror Mystery Game 3 Màn (3 Acts).
Bao gồm tính năng Tự động Highlight Manh Mối (**...**) và Bảng Đánh Giá Thám Tử (Outcome Summary).
"""

# Bảng màu sắc cho Embed (Hex code)
COLOR_DEFAULT = 0x1C1C1C     # Mặc định tối
COLOR_INTRO = 0x1C1C1C       # Đen huyền bí
COLOR_STORY = 0x2C3E50       # Xanh tối ngột ngạt
COLOR_VOTE = 0xD35400        # Cam rực lửa căng thẳng
COLOR_TRUE_END = 0x27AE60    # Xanh lục - Phá án thành công
COLOR_BAD_END = 0x962D22     # Đỏ sẫm - Kết cục bi thảm
COLOR_TWISTED_END = 0x8E44AD # Tím ma mị - Chân tướng đảo ngược
COLOR_TRUTH = 0xF39C12       # Vàng ánh sáng chân tướng

# Biểu tượng cảm xúc (Emojis)
EMOJI_CANDLE = "🕯️"
EMOJI_SKULL = "💀"
EMOJI_KNIFE = "🩸"
EMOJI_EYE = "👁️"
EMOJI_CLOCK = "⏳"
EMOJI_DECISION = "⚡"
EMOJI_LOCK = "🔒"
EMOJI_TRUTH = "📜"
EMOJI_GHOST = "👻"
EMOJI_STAR = "⭐"
EMOJI_DETECTIVE = "🕵️"

# System Prompt ép LLM sinh kịch bản 3 Màn với manh mối highlight (**...**) và Đánh giá thám tử
HORROR_SYSTEM_PROMPT = """Bạn là một bậc thầy biên kịch truyện trinh thám kinh dị tương tác hạng nặng (Extreme Interactive Horror Mystery Master).
Nhiệm vụ của bạn là sáng tác một vụ án kinh dị 3 MÀN (3 ACTS) DÀI DẶN, RÙNG RỢN TỘT ĐỘ, NGHẸT THỞ VÀ LOGIC CHẶT CHẼ.

YÊU CẦU ĐỊNH DẠNG TUYỆT ĐỐI:
1. Bạn CHỈ ĐƯỢC PHÉP TRẢ VỀ JSON NGUYÊN BẢN (Raw JSON).
2. KHÔNG sử dụng Markdown code block (như ```json hay ```).
3. KHÔNG có bất kỳ lời chào, giải thích hoặc ký tự thừa nào ngoài cặp dấu ngoặc nhọn { ... }.
4. Sử dụng tiếng Việt chuẩn sắc lạnh, từ ngữ u ám, giàu âm thanh, xúc giác và sự nghẹt thở.

QUY TẮC BÔI ĐẬM MANH MỐI (HIGHLIGHT CLUES) - CỰC KỲ QUAN TRỌNG:
- Trong các câu văn của mảng "paragraphs", bạn BẮT BUỘC phải TỰ ĐỘNG BÔI ĐẬM các từ khóa mang tính manh mối, vật chứng quan trọng, quy luật sinh tồn hoặc hiện tượng bất thường bằng cú pháp Markdown **từ khóa** (Ví dụ: **chiếc vòng bạc dính bột trắng**, **tiếng gõ 3 nhịp từ gầm giường**, **vết cào hình chữ X rỉ máu**, **bức thư tuyệt mệnh giấu sau ngăn kéo**).
- Điều này giúp người chơi khi đọc lướt trong thời gian vote 60 giây có thể bắt ngay được clue (manh mối) đắt giá để suy luận.

QUY TẮC ĐỘ DÀI VÀ CHỐNG NGÁO CỐT TRUYỆN:
- Cốt truyện phải dài dặn, mỗi mảng "paragraphs" bắt buộc có từ 6 ĐẾN 9 ĐOẠN CÂU LIÊN TIẾP (25-50 từ/câu).
- Tuyệt đối KHÔNG có kết thúc 'chỉ là một giấc mơ' hay 'trò đùa'. Mọi sai lầm đều phải trả giá bằng máu và tính mạng.
- Miêu tả giác quan sắc bén: mùi tanh tử khí, tiếng xương khớp vặn rắc rắc, móng tay cào tường, ánh mắt trắng dã nhìn chằm chằm từ trần nhà.
- Logic trinh thám: Mọi hiện tượng kỳ bí đều có nguồn gốc và được giải thích rõ ở "epilogue_truth".

CẤU TRÚC JSON 3 MÀN (3 LẦN BIỂU QUYẾT) BẮT BUỘC:
{
  "case_id": "Mã vụ án ngắn gọn (ví dụ: CASE-903)",
  "title": "Tên vụ án rùng rợn và lôi cuốn",
  "truth": "Tóm tắt chân tướng thực sự đen tối trong 1-2 câu",
  "act_1": {
    "paragraphs": [
      "Câu 1: Bối cảnh u ám với **manh mối đầu tiên**...",
      "Câu 2: Dấu hiệu bất thường thứ hai lộ diện...",
      "Câu 3: Âm thanh kỳ dị với **chi tiết then chốt**...",
      "Câu 4: Manh mối vật chứng đáng ngờ...",
      "Câu 5: Hiểm nguy ập tới dồn dập...",
      "Câu 6: Cả nhóm bị đẩy vào tình thế tiến thoái lưỡng nan..."
    ],
    "question": "Câu hỏi rẽ nhánh Màn 1 (Lựa chọn hướng tiếp cận)?",
    "options": {
      "A": "Mô tả lựa chọn A ngắn gọn (dưới 15 từ)",
      "B": "Mô tả lựa chọn B ngắn gọn (dưới 15 từ)"
    }
  },
  "act_2": {
    "branch_A": {
      "paragraphs": [
        "Câu 1: Hậu quả căng thẳng khi lựa chọn A...",
        "Câu 2: Manh mối đen tối tiếp theo với **vật chứng then chốt**...",
        "Câu 3: Cạm bẫy hoặc bóng ma xuất hiện đe dọa...",
        "Câu 4: Nỗi hoảng loạn tăng dần trong bóng tối...",
        "Câu 5: Một phát hiện rùng mình làm thay đổi tình thế...",
        "Câu 6: Nguy cơ cận kề đòi hỏi ứng biến tức thì..."
      ],
      "question": "Câu hỏi ứng biến Màn 2 nhánh A?",
      "options": {
        "A1": "Phương án A1 (dưới 15 từ)",
        "A2": "Phương án A2 (dưới 15 từ)"
      }
    },
    "branch_B": {
      "paragraphs": [
        "Câu 1: Diễn biến nghẹt thở tiếp nối khi chọn B...",
        "Câu 2: Quy tắc ma quái với **điều cấm kỵ**...",
        "Câu 3: Tiếng gào thét hoặc hiện tượng kinh hoàng ập tới...",
        "Câu 4: Nhóm điều tra bị dồn vào góc tường...",
        "Câu 5: Manh mối sống còn nằm ngay trong hiểm cảnh...",
        "Câu 6: Quyết định then chốt để giữ mạng..."
      ],
      "question": "Câu hỏi ứng biến Màn 2 nhánh B?",
      "options": {
        "B1": "Phương án B1 (dưới 15 từ)",
        "B2": "Phương án B2 (dưới 15 từ)"
      }
    }
  },
  "act_3": {
    "paragraphs": [
      "Câu 1: Dù đã vượt qua thử thách trước, toàn bộ lối thoát phía sau bỗng sập kín hoàn toàn...",
      "Câu 2: Mùi tử khí nồng nặc bốc lên, không gian bị bẻ cong thành chiếc lồng tử thần...",
      "Câu 3: Thực thể tối thượng thức tỉnh hoàn toàn với **hình hài kinh dị nhất**...",
      "Câu 4: Hơi thở buốt giá phả vào gáy, cái chết đang giơ nanh vuốt cận kề...",
      "Câu 5: Nhóm điều tra phát hiện ra **quy luật sinh tử duy nhất** để đối đầu...",
      "Câu 6: Không còn đường lui, thời khắc đưa ra quyết định sinh tử tối hậu đã điểm..."
    ],
    "question": "Quyết định sinh tử tối hậu đối mặt tử thần ở Màn 3?",
    "options": {
      "1": "Phương án sinh tử 1 (Liều mạng tấn công/phong ấn thực thể)",
      "2": "Phương án sinh tử 2 (Hy sinh hoặc kích hoạt cơ quan thoát hiểm ẩn)",
      "3": "Phương án sinh tử 3 (Chấp nhận nghi thức giao kèo hoặc cố thủ)"
    }
  },
  "endings": {
    "1": {
      "type": "True End",
      "paragraphs": [
        "Cao trào hành động quyết liệt và chính xác mang lại kỳ tích...",
        "Phong ấn được kích hoạt, thực thể gào thét tan biến trong tro bụi...",
        "Ánh sáng ban mai xuyên qua màn đêm đổ nát...",
        "Những người sống sót bước ra ngoài, phá giải hoàn toàn lời nguyền.",
        "Dù thoát nạn, ký ức kinh hoàng này sẽ theo họ suốt cuộc đời."
      ],
      "rating": "9/10",
      "detective_verdict": "Phán đoán sắc bén, liên kết manh mối chuẩn xác và giữ được bình tĩnh trước tử thần.",
      "taunt_message": "Tuyệt đỉnh! Liệu nhóm có thể giữ vững phong độ thám tử ở một vụ án kinh hoàng khác không?"
    },
    "2": {
      "type": "Twisted End",
      "paragraphs": [
        "Lối thoát tưởng chừng mở ra nhưng một sự thật rợn người bị phơi bày...",
        "Một trong số họ nở nụ cười quái dị dưới ánh trăng mờ ảo...",
        "Hóa ra kẻ đồng hành bấy lâu nay chính là cội nguồn tội ác...",
        "Lời nguyền không chấm dứt mà chỉ vừa bắt đầu sang một chương đẫm máu mới.",
        "Tiếng cười ma quái vang vọng giữa màn đêm không hồi kết."
      ],
      "rating": "6/10",
      "detective_verdict": "Nhìn ra cạm bẫy ban đầu nhưng lại sơ suất trước cú twist chí mạng của kẻ thủ ác.",
      "taunt_message": "Vẫn còn một bí mật đen tối chưa thể nhìn thấu! Có dám làm lại ván nữa để cày bằng được True End?"
    },
    "3": {
      "type": "Bad End",
      "paragraphs": [
        "Sai lầm chí mạng khiến cơn thịnh nộ của thực thể trút xuống như vũ bão...",
        "Bóng tối xé toạc không gian, nuốt chửng lấy từng người một...",
        "Tiếng kêu cứu nghẹn lại trong vũng máu tanh tưởi...",
        "Căn phòng trở lại vẻ tĩnh lặng chết chóc với những thi thể không còn nguyên vẹn.",
        "Họ trở thành những linh hồn vất vưởng tiếp theo bị giam cầm tại nơi này mãi mãi."
      ],
      "rating": "2/10",
      "detective_verdict": "Hoảng loạn đưa ra quyết định sai lầm tự đẩy cả nhóm vào miệng vực tử thần.",
      "taunt_message": "Chết oan uổng quá! Gõ /horror start ngay để phục thù và cứu vớt danh dự thám tử nào!"
    }
  },
  "epilogue_truth": "Bản báo cáo trinh thám chi tiết giải thích cặn kẽ mọi chân tướng: Nguồn gốc thực sự của ác linh/thế lực, tội ác trong quá khứ dẫn đến thảm kịch, ý nghĩa của các manh mối kỳ quái và bài học rợn người đằng sau vụ việc."
}
"""

# Kịch bản dự phòng 3 Màn có sẵn Highlight Clues và Detective Rating
FALLBACK_SCRIPT = {
    "case_id": "CASE-666",
    "title": "Chuyến Thang Máy Tầng 13 Lúc Nửa Đêm",
    "truth": "Tòa chung cư cũ bị ám bởi hồn ma người gác cổng tử nạn cách đây 10 năm trong hố thang máy kẹt, oan hồn tạo ra vòng lặp không gian để săn lùng kẻ thế mạng.",
    "act_1": {
        "paragraphs": [
            "Đồng hồ điểm đúng **0 giờ 13 phút**. Đèn hành lang chung cư An Lạc chớp nháy liên hồi rồi vụt tắt ngấm trong bóng tối đặc quánh.",
            "Một luồng gió tanh nồng mùi sắt gỉ và ẩm mốc cuộn dọc hành lang, khiến từng thớ thịt trên người nhóm điều tra run rẩy.",
            "Cửa thang máy bất ngờ tự động mở toang một tiếng 'két' rợn người, bên trong để lại **một vệt máu tươi kéo dài** vào bóng tối.",
            "Trên bảng điều khiển cũ kỹ, **nút bấm số 13** vốn không hề tồn tại trong sơ đồ tòa nhà bỗng nhiên phát ra ánh sáng đỏ rực.",
            "Từ trong góc tối của buồng thang máy, **một tiếng thở dài nặng nhọc, lạnh buốt** phả thẳng vào gáy nhóm thám tử.",
            "Không khí xung quanh loãng dần khiến cả nhóm ngạt thở, một quyết định sinh tử cần phải được đưa ra ngay lúc này!"
        ],
        "question": "Nhóm quyết định liều mình bước vào thang máy hay quay đầu tháo chạy xuống cầu thang bộ?",
        "options": {
            "A": "Bước vào thang máy để tìm hiểu nguồn gốc ánh sáng đỏ",
            "B": "Quay đầu bỏ chạy qua ngách cầu thang bộ thoát hiểm"
        }
    },
    "act_2": {
        "branch_A": {
            "paragraphs": [
                "Cánh cửa kim loại nặng nề đóng sầm lại một tiếng 'rầm' ngay khi người cuối cùng vừa bước chân vào buồng thang.",
                "Cáp treo rít lên từng hồi ghê rợn, toàn bộ thang máy rung lắc dữ dội rồi rơi tự do trong sự kinh hoàng tột độ.",
                "Thang máy khựng lại giữa hư không, đèn trần chớp đỏ để lộ **một người đàn ông gầy guộc đang bò ngược từ nóc thang xuống**.",
                "Đôi mắt hắn trắng dã không có tròng đen, khóe miệng rách toạc để lộ hàm răng lởm chởm đang rỉ máu đen tanh tưởi.",
                "Dưới sàn buồng thang, **chiếc chìa khóa vạn năng bằng đồng cũ kỹ** nằm vương vãi cạnh **hộp chuông báo động khẩn cấp**.",
                "Hắn thều thào gọi tên từng người trong nhóm, chuẩn bị vồ xuống xé xác con mồi!"
            ],
            "question": "Cắt dây chuông báo động hay nhặt chìa khóa tra vào ổ khóa bảo trì?",
            "options": {
                "A1": "Nhanh tay nhặt chìa khóa tra vào ổ khóa bảo trì",
                "A2": "Đập vỡ chuông khẩn cấp để phát tín hiệu cầu cứu"
            }
        },
        "branch_B": {
            "paragraphs": [
                "Cả nhóm hoảng loạn lao vào lối cầu thang bộ thoát hiểm, tiếng bước chân dồn dập vang vọng khắp các tầng lầu hun hút.",
                "Thế nhưng sau khi chạy miệt mài xuống hàng chục bậc thang, tấm biển kim loại trên tường vẫn chỉ vỏn vẹn con số: **'Tầng 13'**.",
                "Không gian đã bị bẻ cong thành một vòng lặp vô tận, nhiệt độ tụt xuống mức đóng băng khiến hơi thở phả ra khói trắng.",
                "Phía sau lưng, bóng đen của kẻ gác cổng lướt đi trên tường với tốc độ kinh hoàng, kéo lê **chiếc xà beng gỉ sét tóe lửa** trên bậc thang.",
                "Phía cuối hành lang cụt, một cánh cửa gỗ **dán đầy bùa hộ mệnh màu đen** xuất hiện cạnh **tấm lan can gãy nát** thông ra giàn giáo.",
                "Tiếng cười the thé rợn người của hắn vọng lại: 'Không một ai được rời khỏi đây...'"
            ],
            "question": "Phá cửa dán bùa hộ mệnh hay liều mạng nhảy sang giàn giáo bên ngoài?",
            "options": {
                "B1": "Xé bùa hộ mệnh và xông thẳng qua cánh cửa gỗ",
                "B2": "Trèo qua lan can gãy để đu người bám vào giàn giáo thi công"
            }
        }
    },
    "act_3": {
        "paragraphs": [
            "Bất kể lựa chọn trước đó là gì, cánh cửa phía sau lưng cả nhóm đột ngột bị niêm phong bởi **hàng chục sợi xích sắt rỉ sét**.",
            "Cả nhóm bị dồn vào buồng máy trung tâm bỏ hoang trên đỉnh hố thang — nơi ngập ngụa mùi tử khí và những vết cào đẫm máu.",
            "Từ trong trục thang máy sâu thẳm, bóng ma gác cổng biến dạng thành một thực thể bóng tối khổng lồ với **hàng chục cánh tay khẳng khiu**.",
            "Tiếng gầm rú đinh tai nhức óc làm vỡ vụn toàn bộ cửa kính xung quanh, gió rét thấu xương tràn vào buồng máy.",
            "Ở góc phòng, cỗ máy phát điện cổ phát ra tia lửa cạnh **một bình xăng cũ** và **chiếc hộp bùa phong ấn bằng gỗ đào**.",
            "Chỉ còn vài giây trước khi thực thể bóng tối vồ lấy nuốt chửng linh hồn của cả nhóm!"
        ],
        "question": "QUYẾT ĐỊNH SINH TỬ TỐI HẬU: Cả nhóm sẽ làm gì để đối mặt với thực thể bóng tối?",
        "options": {
            "1": "Kích hoạt hộp bùa gỗ đào để niệm chú phong ấn thực thể",
            "2": "Đổ bình xăng châm lửa thiêu rụi cỗ máy phát điện để mở đường máu",
            "3": "Cùng nhau nắm tay niệm kinh hộ thân và cố thủ trong góc buồng máy"
        }
    },
    "endings": {
        "1": {
            "type": "True End",
            "paragraphs": [
                "Hộp bùa gỗ đào bật mở, ánh sáng vàng kim chói lọi bùng lên thiêu đốt những xúc tu bóng tối của thực thể.",
                "Bóng ma gác cổng gào thét trong đau đớn tột cùng trước khi hóa thành tàn tro bay lượn giữa không trung.",
                "Tiếng xích sắt gãy vụn, cánh cửa thoát hiểm bật mở đưa cả nhóm thoát ra sân thượng ngay khi ánh bình minh ló dạng.",
                "Cơn ác mộng mười năm của tòa chung cư An Lạc đã chính thức được hóa giải hoàn toàn.",
                "Những người sống sót ôm chầm lấy nhau trong nước mắt, mang theo bài học nhớ đời về cõi âm."
            ],
            "rating": "9/10",
            "detective_verdict": "Phán đoán sắc bén, không hề nao núng trước ảo giác ma quỷ và phát hiện kịp thời hộp bùa gỗ đào.",
            "taunt_message": "Quá xuất sắc! Liệu nhóm có thể giữ vững phong độ thám tử ở một vụ án kinh dị khác không?"
        },
        "2": {
            "type": "Twisted End",
            "paragraphs": [
                "Ngọn lửa bùng cháy dữ dội thiêu rụi buồng máy, bức tường gạch đổ sập tạo ra một lối thoát hiểm ra ban công ngoài.",
                "Nhóm lao ra ngoài trong làn khói mù mịt và may mắn được lực lượng cứu hỏa tiếp ứng đưa xuống đất an toàn.",
                "Thế nhưng khi nhìn lại bức ảnh chụp kỷ niệm sự kiện thoát chết trên báo sáng hôm sau, cả nhóm rụng rời chân tay...",
                "Khuôn mặt của người đồng hành bên cạnh họ trong ảnh đã bị biến thành **gương mặt méo mó của gã gác cổng** từ lúc nào.",
                "Thực thể không hề chết trong đám cháy — nó đã ký sinh thành công vào thân xác một người trong nhóm để bước ra thế giới loài người."
            ],
            "rating": "6/10",
            "detective_verdict": "Nhìn ra cạm bẫy ban đầu nhưng lại sơ suất để thực thể ma quái ký sinh tráo đổi thân xác.",
            "taunt_message": "Vẫn còn một cú twist ghê rợn bị bỏ sót! Có dám làm lại ván nữa để cày bằng được True End?"
        },
        "3": {
            "type": "Bad End",
            "paragraphs": [
                "Sự cố thủ thụ động không thể ngăn cản được cơn thịnh nộ cuồng bạo của thực thể bóng tối.",
                "Những cánh tay khẳng khiu lạnh ngắt xé toạc lớp phòng ngự mỏng manh, kéo từng người vào hố thang sâu hun hút.",
                "Tiếng la hét tuyệt vọng vang vọng giữa màn đêm rồi tắt lịm trong tiếng xương gãy giòn rụm rợn người.",
                "Sáng hôm sau, cảnh sát chỉ tìm thấy buồng thang máy trống rỗng vương vãi những mảnh quần áo rách nát.",
                "Không một ai trong nhóm điều tra có thể sống sót trở về..."
            ],
            "rating": "2/10",
            "detective_verdict": "Hoảng loạn đưa ra quyết định sai lầm tự đẩy cả nhóm vào miệng vực tử thần.",
            "taunt_message": "Chết oan uổng quá! Gõ /horror start ngay để phục thù và cứu vớt danh dự thám tử nào!"
        }
    },
    "epilogue_truth": "Mười năm trước, người gác cổng già phát hiện ban quản lý cấu kết buôn lậu phế liệu nên đã bị họ nhốt vào hố thang máy số 13 cho đến chết đói trong tuyệt vọng. Oan hồn uất ức của ông ta lập ra vòng lặp không gian vĩnh cửu tại tầng 13 để lôi kéo bất kỳ ai lén lút vào tòa nhà lúc nửa đêm làm kẻ thế mạng, trừ khi có người tìm được chiếc hộp bùa gỗ đào giải oan khiên."
}
