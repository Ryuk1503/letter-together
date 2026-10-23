# Bàn giao phiên gần nhất — 22/10/2026

### Trạng thái và điểm bắt đầu

- Dự án **Letter Together**, đường dẫn hiện tại `D:\CODE\Letter Together`; đường dẫn môi trường cũ `D:\CODE\Project A` đã được đổi tên. Luôn đặt working directory đúng khi chạy lệnh.
- Hiện là prototype HTML/CSS/JS chạy cục bộ, chưa phải app Android hoàn chỉnh; chưa có backend hay gửi thư giữa thiết bị. Không có npm/dependency hoặc Git repository.
- Mã giao diện và logic nằm trong `prototype/index.html`. Tra `PROJECT_ARCHITECTURE.md` để tìm symbol, `docs/DESIGN.md` để xem định hướng; README có cách chạy và giới hạn. Một số đoạn thiết kế lịch sử đã cũ: ưu tiên code và phần mô tả cập nhật gần nhất.
- Phạm vi yêu cầu gần nhất đã hoàn tất: tách handoff riêng, tăng ảnh chim sẻ 50%, bỏ khung focus đỏ khi nhập ID trong composer và thêm thống kê thư theo lịch tháng. Nhấn giữ kéo xóa thư và biểu tượng ghim chim sẻ từ yêu cầu trước vẫn giữ nguyên. Không có tác vụ code đang chạy hay phần triển khai dở cần tự tiếp tục. Chờ yêu cầu tiếp theo; không tự mở rộng roadmap.

### Những gì đã hoàn tất

- Giao diện `letter together.`; menu cố định, chữ thường; hộp thư cuộn được và ẩn scrollbar, màn hình `tôi.` cố định. Hồ sơ cho phép bấm trực tiếp tên/ID để sửa bằng dialog gọn, bấm avatar để đổi ảnh, đổi sáng/tối và đăng xuất cục bộ. Dialog viết hoa chữ đầu, nút `lưu` viết thường; không hiện thông báo thừa sau khi sửa thành công.
- Hộp thư có **thư đến / thư đã gửi**, chuyển giữa phong bì và danh sách. Ghim thư đến bằng ký hiệu riêng của từng mẫu, ký hiệu đậm hơn khi ghim; thư ghim lên đầu rồi sắp theo ngày gửi. Quay từ tab khác về hộp thư trở lại bức đầu.
- Animation chuyển menu và trang thư dùng chung kiểu nhấc cả tờ giấy chéo lên trái. Chiều ngược tua ngược cùng động tác; trang bên dưới đứng yên, không lún xuống. Nền sau giấy trắng. Vuốt kéo điều khiển tiến độ animation; đã sửa snapshot làm thay đổi chiều rộng khiến chữ xuống dòng khi lật.
- Thư đến chưa đọc dừng ở mặt sau với sáp, cần bấm 4 lần. Vết nứt có hình bất quy tắc cố định, lớn dần và thêm nhánh qua từng lần; lần cuối vỡ, mảnh sáp rơi rồi mở thư. Thư đã đọc và thư đã gửi mở không cần phá sáp. Trạng thái đọc hiện chỉ trong bộ nhớ, thư minh họa còn lại trở về chưa đọc khi tải lại.
- Soạn thư là overlay giấy trồi lên rồi phóng gần, che menu ngay từ đầu. Thanh trên có × trái, font/cỡ/màu giấy ở giữa, ✓ phải. Tự chia trang theo kích thước thực và xử lý IME; vuốt trên toàn vùng giấy để lật, không có nút mũi tên. Chọn người nhận từ danh sách gợi ý ID/tên cục bộ, cho phép chọn chính mình. Bản nháp và tùy chọn trình bày được lưu.
- Có 7 font hỗ trợ tiếng Việt: Nunito, Mali, Patrick, Dancing Script, Itim, Pangolin, Sriracha; font offline trong `prototype/fonts/` kèm giấy phép.
- Luồng gửi: chọn phong bì → `điền tiêu đề thư,` → `đóng sáp.`. Gallery vuốt mượt và tiếp tục chuyển động khi thả. Phong bì đang chọn bay/phóng từ đúng vị trí hiện tại bằng FLIP, bước tiêu đề phóng 1.65 lần, có thể cắt mép; nhập chỉ có chữ và con trỏ, không khung/gạch dưới. Đóng sáp có bảng màu trực quan, vùng tròn nét đứt, con dấu hạ/ép/nhấc theo góc nhìn từ trên; giữ ép đúng 1 giây trong animation tổng 2.6 giây.
- 5 mẫu theo thứ tự: hồng phấn trơn, chim sẻ nền kem, xanh lá trơn, giấy kraft, sọc xanh. Đúng 2 mẫu chỉ có màu; đã bỏ cánh hoa/caro/viền lá. Chim sẻ trang trí dùng bitmap `prototype/assets/sparrow.png`, không thay bằng hình vẽ code. Biểu tượng ghim riêng của mẫu chim sẻ hiện là hình chim có đầu/mỏ/mắt/cánh/chân, khác lá xanh. Mẫu cũ `wave` được map sang `sage` để giữ tương thích dữ liệu.
- Gửi thử lưu được mới báo thành công, lỗi lưu giữ nguyên bản nháp để thử lại. Gửi cho mình tạo bản nhận và bản gửi độc lập; xem bản gửi không làm bản nhận được đọc. Tối đa 50 bản ghi gửi cục bộ.

### Chi tiết tính năng nhấn giữ kéo xóa mới nhất

- Giữ thư 450ms ở cả hai thư mục và cả hai cách xem để vào chế độ kéo. Toàn app/menu mờ 6px và tạm inert; phong bì thu nhỏ 124px đi theo con trỏ, overlay z80 giữ rõ. Góc trên phải là vùng đỏ một phần tư hình tròn bán kính 142px; tính hit theo hình tròn, không dùng cả hộp chữ nhật.
- Thả trong vùng đỏ xóa sau hiệu ứng thu/fade 180ms; thả ngoài hủy. Hủy an toàn khi Escape, pointercancel/lost capture, resize, blur hoặc đổi màn hình/thư mục. Chặn click phát sinh sau nhấn giữ để không vô tình mở thư. Biểu tượng ghim không kích hoạt kéo xóa.
- Hỗ trợ chuột, touch, pen; bàn phím focus thư rồi Delete, Escape hủy, Enter ở vùng xóa để xóa. Vuốt ngang bình thường vẫn lật thư, kéo dọc vẫn cuộn hộp thư; di chuyển quá 10px trước thời gian giữ sẽ hủy kích hoạt nhấn giữ.
- Ghi dấu xóa thành công vào storage trước khi đổi UI. Xóa độc lập theo thư mục; xóa bản gửi giữ dữ liệu gốc cần cho bản nhận của chính mình. Tải lại vẫn giữ trạng thái xóa. Lỗi storage giữ nguyên thư và hiển thị lỗi.
- Điểm vào: `enableMailDelete`; helpers `restoreDeletedMail`, `resetMailDelete`, `updateMailDeletePosition`, `startMailDelete`, `commitMailDeletion`, `finishMailDelete`. `goToMail` dùng settle ease-out 360ms; `cancelMailScroll` dừng tại vị trí hiện tại khi bắt đầu thao tác mới.

### Dữ liệu và kiểm chứng

- localStorage: `letter-together-design-draft-v1` (object v2, đọc tương thích v1), `letter-together-favorites-v1`, `letter-together-profile-v1`, `letter-together-theme-v1`, `letter-together-session-v1`, `letter-together-sent-v1`, `letter-together-deleted-v1`. Dấu xóa có tập received/sent riêng; không xóa bản ghi gửi dùng chung khi chỉ xóa một bản trong thư mục.
- Đã kiểm tra bằng Playwright Chromium với chuột và touch thật qua CDP, nhiều viewport 320×568, 360×640, 390×500/844, 430×932 và desktop 800×900. Các luồng đã thử không báo lỗi JavaScript: giữ/kéo/xóa/hủy, hit vùng tròn, reload giữ xóa, bản gửi/nhận độc lập, xóa thư cuối, lỗi storage, Escape/resize, ghim, vuốt ngang settle và cuộn dọc giữ menu cố định.
- Các kiểm chứng trước đó bao gồm FLIP/title input ở viewport thấp, thời gian đóng sáp 1 giây, phân trang/font tiếng Việt, gửi cho bản thân và đọc lại, hồ sơ. Ảnh kiểm tra gần nhất: `prototype/preview-mail-delete.png`, `prototype/preview-mail-delete-hover.png`. Test chạy bằng script tạm, chưa có bộ test tự động thường trực; chưa thử trên thiết bị Android, bàn phím Android hoặc TalkBack thật.
- Có thể mở prototype trực tiếp hoặc chạy `python -m http.server 8080 --directory prototype`. Playwright Chromium hiện có ở `%LOCALAPPDATA%/ms-playwright/chromium-1248/chrome-win64/chrome.exe`. PowerShell pipe script tiếng Việt sang Python cần `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)` và `PYTHONIOENCODING=utf-8`.

### Phần chưa triển khai của sản phẩm

- Chưa có bản Android native, backend, tìm người dùng thật, gửi qua mạng hoặc nhạc đính kèm/phát nhạc. Đây là phần dự kiến của sản phẩm, không phải công việc dở của yêu cầu vừa hoàn tất.
- Quy tắc `End.` chỉ nằm trong `WORKING_GUIDELINES.md`; bản bàn giao này nằm riêng trong `handoff.md`, không chuyển nội dung trở lại working guide.


### Cập nhật gần nhất sau khi tách handoff

- Ảnh chim sẻ thật trên phong bì tăng từ 78×74 lên 117×111px (+50%); giữ nguyên icon ghim. Ô ID người nhận bỏ viền focus đỏ/box-shadow, giữ danh sách gợi ý.
- Hồ sơ có nút **thống kê** phía trên giao diện. Màn mới có lịch **gửi thư** ở trên và **nhận thư** ở dưới, cùng tháng; mỗi ngày một ô chữ nhật, phong bì thu nhỏ không chữ theo mẫu thư đầu tiên, badge xN khi có nhiều thư. Tuần bắt đầu CN, tô ngày hiện tại, hiển thị tổng tháng và ngày giáp tháng mờ.
- Vuốt ngang cả vùng lịch đổi tháng; có nút tháng trước/sau và bàn phím. Màn thấp cho cuộn lịch nhưng menu cố định; hai lịch tháng 10 hiển thị trọn ở viewport 390×844. Soạn từ thống kê rồi đóng quay về đúng màn thống kê.
- Dữ liệu thống kê lấy các bản gửi local và thư đến còn hiển thị, loại thư đã xóa theo từng folder. Không có bộ đếm lịch sử độc lập hoặc dữ liệu server. Helpers: `statisticsDate`, `renderStatistics`, `changeStatisticsMonth`, `resetStatisticsDrag`; state `statisticsMonth`.
- Đã kiểm tra Playwright: nhóm x2 cùng ngày, chỉ một phong bì không text, đúng màu mẫu chim sẻ, tháng nhuận 29 ngày, ranh giới năm, mouse swipe và touch CDP thật, sáng/tối, viewport nhỏ/không tràn ngang/menu cố định, quay về hồ sơ, composer return và kích thước ảnh +50%. Không có lỗi JS ở các luồng kiểm tra. Khi nhận lostpointercapture từ ô con phải lọc target để không hủy swipe touch (đã sửa và test lại).
- Ảnh kiểm tra: `prototype/preview-statistics.png`, `prototype/preview-statistics-dark.png`. Cả hai ảnh đã chụp lại ở bố cục cuối, sau khi animation kết thúc. Chưa kiểm tra Android thật.
