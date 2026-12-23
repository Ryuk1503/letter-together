# Soạn thư nhiều trang

Trạng thái bản26 (24/10/2026). Giữ giao diện giấy hiện tại, không thêm trình soạn thảo/dependency mới.

## Hành vi

- Nội dung các trang ghép thành một văn bản liên tục; điểm ngắt trang là kết quả đo, không chèn ký tự ngắt trang vào thư.
- Đo div theo font, cỡ chữ, line-height, chiều rộng và khoảng trống thực của giấy; trang sau có thêm phần diện tích không còn dòng người nhận. Không dùng chiều cao caret trống cuối textarea để đẩy từ cuối sang trang mới.
- Chỉ lùi về dấu cách nếu phép cắt thực sự nằm trong một từ; từ hoàn chỉnh cuối dòng được giữ lại nếu vừa. Chuỗi dài không có dấu cách có thể ngắt theo grapheme để không tràn.
- Giữ nguyên newline/khoảng trắng/emoji của người viết. Đổi font/cỡ/khổ giấy sẽ chia lại toàn văn bản; bàn phím chỉ thu vùng chỉnh sửa, không thay khổ giấy.
- Chèn/dán/xóa/cắt trong một trang đều chia lại toàn văn bản, kéo chữ từ trang sau lên và loại trang cuối không còn nội dung. Sửa nội dung không chạy animation chuyển trang để tránh làm gián đoạn nhập.
- Backspace ở đầu trang xóa grapheme trước đó của toàn thư, Delete ở cuối trang xóa grapheme kế tiếp. Ctrl+Backspace/Delete tại mép trang xử lý từ liền kề. Không coi ngắt trang tự động là ký tự cần xóa riêng.
- Dùng offset UTF-16 toàn thư để giữ con trỏ sau reflow; giữ hướng/vùng chọn nếu còn nằm trong trang hiển thị. Bàn phím mũi tên trái/phải tại mép trang đi tiếp sang trang bên cạnh; Ctrl+Home/End về đầu/cuối thư. Alt+trái/phải vẫn đổi trang.
- Hoàn tác/làm lại qua Ctrl/Cmd+Z, Ctrl/Cmd+Shift+Z, Ctrl/Cmd+Y và beforeinput historyUndo/historyRedo. Lịch sử tối đa80snapshot trong phiên; gộp chuỗi gõ/xóa cùng kiểu liên tiếp trong800ms. Có thể hoàn tác nút tẩy; gửi thành công xóa lịch sử của thư vừa gửi. Không lưu undo stack vào database/localStorage.
- IME tiếng Việt giữ textarea nguyên trong composition, chỉ chia lại khi compositionend. Không chủ động đọc clipboard.

## Giới hạn có chủ ý

Đây là soạn thư plain text. Chưa có lựa chọn xuyên nhiều trang bằng tay nắm native, formatting theo từng đoạn, track changes, page break thủ công, widow/orphan control hay keep-with-next như Word. Không nhận là bản sao đầy đủ Word. Menu native của từng WebView/bàn phím có thể khác; undo riêng dùng các phím tắt/input event nêu trên.

## Tham khảo

Microsoft mô tả ngắt trang tự động theo dòng chảy văn bản và phân biệt với ngắt trang thủ công; các tùy chọn giữ đoạn cũng có thể tạo khoảng trống chủ ý. App chỉ áp dụng cơ chế dòng chảy văn bản, không ép giữ đoạn/tạo khoảng trống.

- https://support.microsoft.com/en-us/word/remove-a-page-break-in-word
- https://support.microsoft.com/en-us/word/format-your-word-document

## Kiểm chứng

- `.artifacts/check_last_word_fit.py`: dùng HTML trong OTA25 làm baseline, tái hiện trang kết thúc dự án / trang sau bắt đầu ma...; bản26 giữ trọn từ. Đã chụp và xem last-word-after.png.
- `.artifacts/check_editor_reflow.py`: Chromium390×844 và320×740; kiểm tra từ kế tiếp không vừa trang trước, bảo toàn unicode/newline, xóa đầu/cuối trang, kéo chữ lên khi xóa giữa trang, undo/redo, dán/con trỏ, selection, bỏ trang cuối sau xóa, composition. Đã xem reflow-editor-390.png.
- `.artifacts/check_keyboard_pagination.py`: chạy lại phần liên quan bàn phím ở2kích thước, giữ số trang/nội dung và vuốt sau đóng bàn phím.
- Chưa xác nhận các hành vi mới với IME Android thật. Không chạy test backend hay tính năng không liên quan.

Phát hành26: signed OTA26/minNative5, backend/web20261023T201409Z-4bc617e8e42e; health đúng release, chữ ký/size/SHA256/index gói khớp local. APK giữ0.1.7, không cần cài lại.
