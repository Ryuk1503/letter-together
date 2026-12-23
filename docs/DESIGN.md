# Letter Together — Design direction

Nhạc YouTube từ0.1.3: nút ♪ ở chân giấy bên trái số trang, không chen thanh font. Bấm mở bảng tìm cao75% màn, chừa1/4 phía trên; tay nắm kéo xuống/×/Back đóng. Tìm tên bài/nghệ sĩ hoặc link YouTube; chọn kết quả mở dialog giữa màn như đổi tên, có player200px và hai tay kéo chọn1–60giây, nghe thử/chọn/bỏ. Lưu đoạn với nháp và thư; reader có ♪ để nghe thủ công, đóng thì dừng. Chỉ YouTube, Spotify để sau theo user.

Sau khi đóng sáp và API xác nhận: phong bì quay từ mặt sau ra mặt trước trong600ms, hiện “thư đã được chuyển đến cho X.” và ID người nhận ở dòng nhỏ để phân biệt tài khoản trùng tên. Giữ thông báo1giây rồi fade màn gửi sang hộp thư đến trong1giây. Không còn nút về hộp thư. Lỗi API giữ nháp và cho thử lại, không chạy xác nhận; demo chỉ báo lưu thử cục bộ. Reduced motion bỏ xoay/fade nhưng vẫn giữ thông báo1giây. Danh bạ online không liệt kê mọi tài khoản khi ô ID trống; phải gõ tên/ID để tìm, trừ admin có thể thấy chính mình.

Kéo xuống làm mới: khi vùng cuộn đang ở đầu, kéo nội dung theo tay có lực cản, tối đa96px; thả sau ngưỡng60px thì giữ nội dung thấp56px, vòng tròn mực hồng xoay trong lúc lấy dữ liệu. Kéo ngắn/hủy trả nội dung về, không request. Không chặn cuộn từ vị trí giữa danh sách, vuốt ngang phong bì/trang, input/editor hoặc thao tác đổi lịch; thống kê chỉ kéo làm mới từ vùng heading/tháng. Trên Android đồng bộ hồ sơ/hộp thư và gửi native check-update để nhận dialog bản mới; trên web tải lại trang sau đồng bộ. Lỗi có thông báo và dừng spinner, giữ phiên/nháp. Không thông báo đã cập nhật code khi chưa áp dụng gói native xác minh.

Tinh chỉnh dropdown/phong bì: ô font/cỡ/giấy chỉ hiển thị chữ, bỏ dấu V; danh sách dùng nền màu cho mục chọn, không dấu ✓. Dòng “Gửi X” trên gallery/phong bì soạn/hộp thư/mở thư dùng font đã lưu trong thư; tiêu đề và metadata giữ font UI. Thuộc tính `--envelope-font` mặc định Mali cho thư cũ không có định dạng.

Đóng màn viết thư/thống kê: giấy trượt thẳng xuống 110% chiều cao trong 720ms, một đoạn liên tục với easing cubic-bezier(.4,0,.6,1), không phóng/co hay dừng giữa đường. Màn nguồn đứng yên phía dưới; lưu nháp trước khi đóng, khóa thao tác lặp trong lúc chạy. × và Back Android dùng cùng hiệu ứng; reduced motion chuyển trực tiếp. Từ số liệu, ‹ vẫn quay về lịch trước khi đóng. Hồ sơ không còn nút cập nhật; native tự kiểm tra và hiện cửa sổ khi có gói mới.

Trạng thái cập nhật 23/10/2026: các phần lịch sử bên dưới về prototype và tự gửi không mô tả đầy đủ bản online. Thanh font/cỡ chữ/màu giấy hiện dùng dropdown HTML trong app, nền giấy kem, mục đang chọn tô hồng, mở ngay dưới box thay vì hộp thoại select mặc định Android. Một menu mở mỗi lần, cuộn khi thiếu chiều cao; chạm ngoài/Escape/Back/đổi màn đóng menu. Hỗ trợ ArrowUp/Down/Home/End/Enter/Space và Tab; select cũ được ẩn nhưng giữ làm nguồn giá trị cho draft/phân trang. Trang số liệu bỏ đường phân cách giữa hai người gửi/nhận nhiều nhất, giữ đường phân nhóm tháng/toàn bộ. Tài khoản thường không chọn/gửi cho chính mình; chỉ admin được API cấp quyền, không suy ra từ tên hiển thị.

Ngày nghiên cứu: 22/10/2026. Trạng thái: định hướng đề xuất và prototype, chưa phải thiết kế Android đã nghiệm thu.

## Mục tiêu

Một góc bàn viết thư riêng tư, ấm áp. Người dùng vào bằng username, viết cho một người, chọn giấy và chữ, gắn một đoạn nhạc ngắn, xem lại và gửi. Giao diện là ưu tiên số một.

## Tài liệu đã đọc và cách áp dụng

| Nguồn chính thức | Nội dung nguồn | Áp dụng đề xuất cho Letter Together |
| --- | --- | --- |
| [Finch](https://finchcare.com/about-finch) | Hoạt động nhỏ, nhân vật đồng hành, tùy biến và lời động viên. | Lời chào nhẹ, trạng thái trống có minh họa nhỏ; không đưa thêm hệ thống nhiệm vụ vào app thư. |
| [Slowly](https://slowly.app/) và [giới thiệu](https://help.slowly.app/hc/en-us/articles/115001740772-What-is-Slowly) | Thư, con tem và nhịp giao tiếp chậm; thư đến theo khoảng cách. | Tạo cảm giác phong bì là một vật có ý nghĩa. Không tự áp dụng cơ chế trì hoãn gửi thư. |
| [Bears Gratitude — thông tin từ nhà phát triển](https://apps.apple.com/us/app/bears-gratitude/id6443609622) | Minh họa vẽ tay, bảng màu pastel, sticker và lời động viên. | Một vài họa tiết có chủ đích, nhiều khoảng trống cho nội dung. Không sao chép tranh hoặc nhân vật. |
| [Google: nghiên cứu expressive design](https://design.google/library/expressive-material-design-google-research) | Màu, hình, kích thước, chuyển động và nhóm nội dung giúp định hướng chú ý. | Nút viết thư nổi bật; phân cấp bằng cỡ chữ và khoảng cách thay vì nhiều thẻ trang trí. |
| [Material motion](https://m3.material.io/styles/motion/overview/how-it-works) | Spring cho chuyển động không gian; hiệu ứng opacity/color không overshoot. | Mở nắp phong bì, nâng giấy, nhấn nút có phản hồi; không bounce liên tục. |
| [Android accessibility](https://developer.android.com/design/ui/mobile/guides/foundations/accessibility) | Vùng chạm ít nhất 48dp, tương phản chữ ít nhất 4.5:1, hỗ trợ cỡ chữ và screen reader. | Pastel cho nền, mực đậm cho chữ; nút có nhãn, tránh thao tác chỉ bằng cử chỉ. |

Những quyết định trong cột cuối là diễn giải thiết kế của dự án, không phải kết luận nghiên cứu trực tiếp về app này.

## Visual system

- Background: `#F8F4EC`, giấy: `#FFFCF5`, mực: `#43372F`.
- Primary: `#864653`, chữ trên primary: `#FFFFFF`.
- Màu giấy phụ: hồng `#F4DFDC`, sage `#E3E9DD`, xanh trời `#E0EAF0`.
- Chữ phụ: `#6F5F54`. Màu nhạt hơn chỉ cho họa tiết không truyền tải thông tin.
- Spacing theo nhịp 4/8; padding màn hình 24; card radius 20–28; border mỏng, bóng nhẹ.
- Không dùng emoji làm bộ icon chính. SVG cùng nét, minh họa phong bì tự dựng; chưa cần ảnh AI.
- Texture rất nhẹ; không phủ noise lên chữ và không làm nền giấy giảm khả năng đọc.

## Typography tiếng Việt

- UI: Nunito, 16px body, 13–14px metadata; tiêu đề 28–34px.
- Thư: Mali hoặc Patrick Hand, mặc định 23px, line-height khoảng 1.65.
- [Mali metadata](https://github.com/google/fonts/blob/main/ofl/mali/METADATA.pb), [Patrick Hand metadata](https://github.com/google/fonts/blob/main/ofl/patrickhand/METADATA.pb), [Nunito metadata](https://github.com/google/fonts/blob/main/ofl/nunito/METADATA.pb) đều khai báo subset Vietnamese và license OFL. Lưu font và bản license tại `prototype/fonts/`.
- Test thị giác cả ký tự dựng sẵn và chuỗi tổ hợp: “Gửi cậu, hôm nay trời dịu dàng quá. Ắ ằ ễ ộ ự Đ đ.” Không suy ra chỉ từ metadata rằng mọi cỡ chữ đều hiển thị đẹp.
- Font thư không áp dụng lên toàn bộ điều hướng. Khi người dùng tăng cỡ chữ, tránh cắt dấu và chiều cao cố định cho đoạn văn.

## Luồng màn hình

Khung app nằm gọn trong màn hình. Nội dung Hộp thư được cuộn dọc khi cần; màn hồ sơ cố định trong một khung; thanh dưới cố định: **hộp thư**, nút tròn **viết thư**, **tôi** — viết thường toàn bộ. Brand là một cụm “letter together.”, không tách dấu chấm thành phần tử cách xa tên. Dùng chiều cao viewport thực tế và safe area. Không có avatar ở header.

1. **Phiên sử dụng:** bản mẫu mặc định mở hồ sơ Mây để thử giao diện. Khi đăng xuất, về “mình gọi cậu là gì?” → nhập username → bắt đầu lại trên thiết bị. Không có email/mật khẩu, xác thực server, kiểm tra trùng hay nhiều tài khoản độc lập; đổi username tại đây chỉ đổi hồ sơ local của bản mẫu. Đăng xuất không xóa nháp, yêu thích, tên/ảnh hoặc giao diện đã lưu.
2. **Hộp thư:** heading viết thường “hộp thư của cậu.”; nút chữ “phong bì” nằm cùng hàng bên phải, không icon, bấm một lần đổi sang “danh sách”, bấm tiếp đổi lại. Không có menu lọc hoặc lọc theo trạng thái đọc. Mặc định phong bì hiển thị tên người gửi, username, người nhận, ngày gửi, tiêu đề và dấu chưa đọc. Vuốt cảm ứng hoặc kéo chuột ngang để đổi thư, có animation và chấm vị trí; không có nút mũi tên. Danh sách dài vẫn cuộn dọc, menu đứng yên. Ẩn scrollbar của các vùng cuộn trong app ở cả hai trục. Hiện có 5 thư local để thử, thông tin minh họa ghi ở màn Tôi; trạng thái đọc và chế độ xem chỉ giữ trong phiên.
   **Yêu thích:** dấu tim trên phong bì và ở hàng danh sách là nút độc lập, bấm không mở thư. Tim đầy là đã yêu thích/ghim; bấm lại bỏ ghim. Thư ghim xếp trước, mỗi nhóm ghim/không ghim vẫn theo ngày gửi mới nhất trước; cùng ngày giữ thứ tự gốc. Khi ghim/bỏ ghim giữ lá đang xem và cập nhật thứ tự ngay. ID yêu thích lưu riêng trong localStorage (`letter-together-favorites-v1`), không lưu thời điểm bấm để làm thứ tự. Nếu trình duyệt không cho lưu thì giữ trong phiên và thông báo qua status truy cập.

   **Về Hộp thư:** chuyển từ tab Tôi hoặc Viết thư về Hộp thư đặt lại vị trí đầu (lá đầu theo thứ tự sau khi ghim), cuộn dọc về đầu; giữ chế độ phong bì/danh sách. Back từ màn đọc là quay lại màn con nên vẫn giữ lá đang xem.
3. **Viết thư:** bỏ toàn bộ màn viết cũ. Nút bút mở một tờ giấy kéo từ đáy lên, dừng ở mức che một phần rồi phóng gần đầy khung, phủ cả thanh menu (820ms). Mặc định giấy kem, Mali 23px. Thanh công cụ nằm trên cùng như trình soạn thảo, nút x bên trái và ✓ tiếp tục bên phải: chọn font Mali/Nunito/Patrick/Dancing Script/Itim/Pangolin/Sriracha, cỡ 18/20/23/26/30px, giấy kem/hồng/lá/xanh/tím. Các font offline đều có glyph tiếng Việt. Chọn áp dụng toàn thư, lưu trong nháp và phân trang lại theo font/cỡ mới, không mất ký tự. Nhạc chưa triển khai. Bấm x giữ nháp và đóng; bấm ✓ chọn phong bì cơ bản. Snapshot của màn trước không chứa nav, nên giấy trồi lên không còn thanh menu vẽ xuyên ở đáy.
4. **Người nhận:** dòng “Gửi ____” nhận ID; Khi gõ hiện danh sách gần nhất theo ID hoặc tên (không phân biệt dấu, hỗ trợ lỗi gõ gần đúng), gồm cả chính mình. Chọn gợi ý hoặc Enter trên ID chính xác để chuyển thành tên; ArrowUp/Down chọn gợi ý, Escape đóng. Không có nút xác nhận riêng ở dòng Gửi. Bấm tên để sửa ID. Prototype chỉ tìm trong danh bạ 5 người mẫu và hồ sơ local; ID lạ báo chưa tìm thấy trong danh bạ mẫu, không giả lập tra cứu online.
5. **Nội dung:** cách một dòng sau người nhận, vùng viết dùng phần giấy còn lại, không cuộn bên trong. Khi đầy tự phân trang theo kích thước vùng nhập và font thật, bảo toàn xuống dòng/ký tự tiếng Việt. IME ghép chữ xong mới phân trang. Tự lật sang trang chứa caret bằng cùng animation giấy; các trang sau chỉ có nội dung. Chân giấy chỉ có số trang, không mũi tên. Touch/pen vuốt ngang trên vùng viết, chuột hoặc touch kéo trên toàn giấy (vùng chữ, lề và chân giấy); lúc giữ kéo scrub cùng animation như màn đọc, đủ 45px mới đổi trang, kéo ngắn/hủy trả về. Nhấn trong vùng nhập vẫn đặt caret; kéo ngang đủ ngưỡng chuyển trang, bỏ qua toolbar và input người nhận. Alt+ArrowLeft/Right đổi trang bằng bàn phím. Nháp tự lưu, tương thích body của nháp màn cũ.
6. **Đọc thư:** chia trang theo vùng giấy thật. Vuốt/kéo ngang trực tiếp trên giấy, dùng `createPaperTurnAnimations` chung với menu. Chiều quay về **chạy ngược chính timeline**, đổi vai hai tờ, không nhấc đối xứng sang phải. Kéo điều khiển currentTime xuôi/ngược; thả đủ xa tiếp tục từ đúng frame, kéo ngắn/hủy trở về endpoint cũ. Nền trắng; chiều tới 680ms, chiều quay về 340ms chỉ tua ngược đoạn nhấc giấy. Tờ hiện tại đứng yên, không co/lún và không chờ trước khi tờ trước phủ lên. Nội dung được giữ theo grapheme; có số trang, ArrowLeft/ArrowRight, reduced motion chuyển trực tiếp.
7. **Sau khi gửi thật:** xác nhận gửi thành công chỉ khi có phản hồi từ dịch vụ. Prototype chỉ lưu bản nháp cục bộ và xem trước, không giả lập đã gửi thật.
8. **tôi.:** không có eyebrow/chú thích local; dùng cùng `.inbox-heading` với Hộp thư. Màn cố định, không cuộn; avatar và khoảng cách co theo viewport. Bấm avatar để chọn ảnh, bấm thẳng tên hoặc ID để mở dialog sửa; không có hàng “đổi tên” riêng. Tên tối đa 40 ký tự; ID tối đa 24 chữ/số/dấu chấm/gạch ngang/gạch dưới, bỏ @ ở đầu. Đổi ID chỉ sửa hồ sơ local, không xác thực hay kiểm tra trùng online. Settings rộng tối đa 300px, chỉ gồm sáng/tối và đăng xuất không icon. Không hiện thông báo thành công sau đổi tên/ID/ảnh; vẫn hiện lỗi đọc ảnh hoặc lưu. Ảnh tối đa 8MB, crop vuông 256px, không upload. Tên/ID/ảnh/theme lưu localStorage.
9. **Đọc thư đến:** xoay phong bì sang mặt sau (520ms). Thư chưa đọc dừng chờ **4 lần bấm sáp**. Dùng mẫu bất đối xứng vẽ sẵn: độ dài, hướng gãy và độ dày khác nhau, các nhánh nối ở nhiều vị trí thay vì 8 tia đồng tâm. Hình có vẻ tự nhiên, nhưng vẫn giống nhau mỗi lần mở, không RNG lúc chạy. Lần 1 chỉ một vết dài 8 đơn vị SVG; lần 2 kéo dài vết đầu và thêm 2 vết; lần 3 kéo dài và thêm 3 vết; lần 4 cả 8 tia chạy về tâm và mỗi tia có một nhánh ngắn (16 đường). Vết đã có giữ hình học và dài dần; độ dày đường chính khác nhau 1.9–2.4 đơn vị ban đầu, tăng dần theo lần bấm. Các vết phân bố quanh mặt sáp, tránh búi hoặc hình ngôi sao đều. Lần 4 giữ nứt hoàn chỉnh qua nhịp nhấn 180ms rồi tách 8 mảnh rơi khoảng 480–590ms, mở nắp 360ms và chuyển giấy 180ms. Sáp tròn, không icon, rộng 32.4% phong bì (75.6–118.8px). Thư đã đọc bỏ qua sáp; đánh dấu đã đọc chỉ sau khi giấy hiện. Rời màn hủy/reset vết nứt; lần mở sau dùng đúng mẫu cũ. Reduced motion vẫn cần 4 lần bấm. Không có nút về hộp thư dưới giấy, dùng Back phía trên. Cả 5 thư mẫu khởi đầu chưa đọc mỗi lần tải lại.


Dấu sáp trong giao diện mô phỏng **wax seal**, dùng sáp niêm phong được làm chảy rồi ép dấu lên thư. Nguồn tham khảo: [Smithsonian National Postal Museum](https://postalmuseum.si.edu/exhibition/out-of-the-mails-just-for-kids/create-your-own-loyalist-seal). Cơ chế bấm 4 lần là tương tác thiết kế của app.

## Motion specification đề xuất

- Chuyển tab **Hộp thư ↔ Tôi**: cả màn hình app (bao gồm header và thanh dưới) là một tờ giấy. Nhấc tờ trên chéo lên góc trái, nghiêng nhẹ trong mặt phẳng, đưa ra ngoài khung; tờ mới phóng nhẹ về vị trí ban đầu. Chiều tới 680ms; Hộp thư → Tôi nhấc chéo lên trái. Chiều về đổi vai hai tờ và chạy ngược đoạn nhấc giấy 340ms, bỏ đoạn settling: tờ hiện tại đứng yên, tờ trước phủ lên ngay. Nền phía sau chỉ màu trắng `#FFFFFF`; tờ cũ ẩn khi đã ra ngoài khung, không vẽ trở lại dưới tờ mới. Bỏ viền và bóng của lớp hiệu ứng để góc trên trái không bị nhòe màu. Không xoay quanh gáy hay lật trang sách, không thêm các tờ giấy trống lật liên tiếp.
- Từ màn đọc/xem trước thư sang tab tôi cũng chạy hiệu ứng nhấc giấy. Mở Viết thư có animation kéo giấy/phóng gần riêng, đóng quay lại màn nguồn; bấm lại tab đang chọn không chạy. Bấm nhanh liên tiếp hoặc đổi kích thước hủy hiệu ứng cũ, giữ đúng tab mới nhất. Snapshot chỉ trang trí, không nhận focus. Reduced motion chuyển trực tiếp. Chưa có sound effect.
- Nhấn nút: scale 0.98 và hồi lại, khoảng 120–180ms.
- Mở phong bì: nắp xoay quanh cạnh trên khoảng 350ms; giấy xuất hiện khoảng 450ms sau một nhịp ngắn. Tổng trải nghiệm khoảng 700–900ms, được phép bỏ qua.
- Lần đọc lại ưu tiên mở nhanh, không buộc xem hoạt cảnh dài mỗi lần.
- Tuân thủ reduced motion / animation scale của hệ thống. Prototype dùng `prefers-reduced-motion`; bản Android cần nối với hành vi nền tảng.
- Không phát nhạc tự động khi vào app hoặc mở màn hình. Người đọc chủ động bấm nghe.

## Quality of life ưu tiên

- Giữ nội dung khi đổi trang, đóng màn viết và thay đổi kích thước vùng hiển thị.
- Auto-save nháp; hiển thị lỗi nếu lưu thất bại, không báo thành công giả.
- Gửi cần xem trước, không đặt nút gửi cạnh thao tác dễ nhấn nhầm.
- Nhạc có trạng thái không tải được, hết quyền hoặc không có mạng; vẫn đọc được thư.
- Android: kiểm tra bàn phím, back gesture, system insets, TalkBack, font scale 200%, màn hình 360dp, thư dài và tên dài.
- Dữ liệu cá nhân, danh tính username và cách giao thư phải được thiết kế riêng trước khi làm backend.

## Phạm vi prototype hiện tại

`prototype/index.html`: hộp thư 5 thư minh họa, các tương tác giấy/sáp, profile local với tên/ảnh, sáng/tối, thoát/vào lại bằng username, viết trên giấy tự phân trang, nháp localStorage và đọc thư phân trang. Nhạc chưa triển khai. Chưa có Android app, backend, danh tính trực tuyến, gửi thư giữa thiết bị hoặc catalog nhạc.

## Tiêu chí trước khi chuyển sang Android

- Kiểm tra bố cục 360/390/430px; các nút tối thiểu 48px trong prototype, 48dp trong Android.
- Chữ và nút chính đạt contrast 4.5:1; focus bàn phím nhìn thấy; nhãn icon có tên truy cập.
- Viết tiếng Việt dài không bị cắt dấu; preview giữ xuống dòng và không thực thi nội dung như HTML.
- Luồng: mở giấy → xác nhận ID → viết đầy tự sang trang → quay lại sửa → đóng/mở hoặc reload vẫn giữ nháp nếu trình duyệt cho phép lưu.
- Chốt cảm giác thị giác từ prototype, rồi chọn stack Android. Tài liệu [Compose quick start](https://developer.android.com/develop/ui/compose/setup) là nguồn tham khảo triển khai native; chưa quyết định kiến trúc trong bước nghiên cứu này.

## Kiểm chứng prototype ngày 22/10/2026

- Chromium qua Playwright: không tràn ngang tại 360/390/430px ở hộp thư và editor; font local tải thành công.
- Đã kiểm tra chặn preview thư trống, đổi giấy/font, giữ nội dung khi quay lại, khôi phục nháp sau reload, mở thư mẫu và reduced motion; không có JavaScript runtime error trong các luồng này.
- Nội dung được đặt bằng textContent, kiểm tra chuỗi có thẻ script vẫn hiển thị như văn bản.
- Đã xem ảnh chụp hộp thư và editor; kiểm tra số học tương phản các cặp chữ/nền chính. Đây chưa phải audit accessibility đầy đủ hoặc kiểm thử trên thiết bị Android thật.
- Ảnh tham khảo: `preview-home.png`, `preview-editor.png`, `preview-envelope.png` trong cùng thư mục.
- Sau chỉnh theo phác thảo: kiểm tra không cuộn/tràn khung tại 320×568, 360×640, 390×500, 390×844, 430×932 trên các màn Hộp thư/Tôi/Viết thư; kiểm tra bảng tùy chọn, khôi phục nháp, phân trang và đổi kích thước khi đọc. Ảnh đọc thư: `preview-reading.png`. Chiều cao 500px là mô phỏng vùng hiển thị ngắn, chưa phải kiểm thử bàn phím Android thật.
- Sau sửa Hộp thư: kiểm tra vuốt bằng touch events trên Chromium, nút/bàn phím chuyển thư, bộ lọc và trạng thái đọc, hủy animation khi quay lại, scroll danh sách giữ nguyên menu, giữ scroll sau đổi tab, đọc đúng nội dung ở 320/360/390/430px, preview bản nháp và reduced motion. Hộp thư hiện được cuộn theo yêu cầu mới; các lần kiểm chứng một màn hình ở trên mô tả bản trước. Ảnh mới: `preview-home.png`, `preview-received-opening.png`, `preview-reading.png`.
- Sau thêm dấu sáp: kiểm tra đủ 4 lần bấm mới mở, từng nhánh nứt, không đọc sau 1–3 lần bấm, hủy/reset vết nứt, mở lại thư đã đọc không còn sáp, touch/keyboard, reduced motion vẫn giữ cổng 4 lần bấm và kích thước ở 320/360/390/430px. Ảnh: `preview-wax-seal.png`, `preview-wax-cracks.png`.
- Kiểm tra tương tác sáp/trang hiện tại: 6 lần mở có mẫu nứt khác nhau, một vết đầu ngắn, vết cũ dài dần và giữ hình học cũ; chuột/cảm ứng giữ kéo thấy giấy nhấc chéo, kéo lùi/tua ngược khi hủy, thả tiếp tục đúng frame, resize dọn hiệu ứng và reduced motion giữ nội dung. Các kiểm tra trước đó về bố cục 4 cỡ, 8 mảnh rơi, Back và draft vẫn áp dụng. Ảnh: `preview-wax-first-crack.png`, `preview-wax-cracks.png`, `preview-letter-drag.png`.

Các kiểm chứng lịch sử về editor/bảng chọn/preview nháp ở trên mô tả phiên bản cũ đã được thay thế. Bản hiện tại kiểm tra ở 320/360/390/430px và vùng cao 500px: phân trang giữ nguyên văn bản, chỉnh trang cũ, resize, khôi phục nháp, đổi ID thành tên; kiểm tra IME, nháp legacy, reduced motion và timeline đảo chiều thật của menu/reader. Chưa kiểm thử bàn phím Android thật.

Kiểm chứng sau chỉnh hồ sơ/sáp: profile không cuộn và không tràn ở 320×568, 360×640, 390×500/844, 430×932; sửa trực tiếp tên/ID, kiểm tra ID lỗi và reload, đổi avatar không báo thành công. Hai lần mở sáp chưa đọc cho cùng hình học và độ dày ở từng bước; kiểm tra 1/3/6/16 đường, đủ 4 lần mới mở, 8 mảnh rơi, lần đọc lại bỏ sáp. Các ghi chú kiểm chứng ngẫu nhiên ở trên là lịch sử trước thay đổi này. Ảnh hiện tại: `preview-profile.png`, `preview-wax-first-crack.png`, `preview-wax-cracks.png`, `preview-wax-final-cracks.png` trong prototype.

Kiểm chứng thanh công cụ: đổi cả 3 font tiếng Việt, cỡ 18–30px và màu giấy, giữ nguyên văn bản qua phân trang và reload tại 320/360/390/430px và chiều cao 500px. Kiểm tra chiều quay về menu/trang đọc: tờ dưới transform:none suốt animation, tờ trên hiện ngay và chỉ tua ngược 340ms; giữ kéo, hủy và thả đều giữ đúng trang.

Sửa bố cục lớp giấy khi lật: snapshot phải có cùng border box với giấy đứng yên; bù inset theo border thật để không co vùng chữ hoặc làm xuống dòng lại. Kiểm chứng kích thước vùng chữ và vị trí từng ký tự trước/khi bắt đầu lật ở 320/360/390/430/557/800px, cả chiều tới và quay về.


### Font viết tay bổ sung và bước phong bì

Nguồn trực tiếp Google Fonts (metadata khai báo handwriting/vietnamese và OFL): [Dancing Script](https://github.com/google/fonts/blob/main/ofl/dancingscript/METADATA.pb), [Itim](https://github.com/google/fonts/blob/main/ofl/itim/METADATA.pb), [Pangolin](https://github.com/google/fonts/blob/main/ofl/pangolin/METADATA.pb), [Sriracha](https://github.com/google/fonts/blob/main/ofl/sriracha/METADATA.pb). TTF và OFL tải từ cùng thư mục nguồn, lưu offline; đã kiểm tra cmap các ký tự tiếng Việt U+1EA0–U+1EF9 và Đ/đ/Ă/ă/Ơ/ơ/Ư/ư.

✓ ở header kiểm tra người nhận/nội dung rồi chuyển sang “chọn phong bì,”. Có 5 mẫu cuộn ngang; bấm mẫu phóng nhẹ, đổi heading thành “điền tiêu đề thư,” và nhập tiêu đề trực tiếp trên phong bì. ✓ xoay mặt sau để “đóng sáp.”; Back giữ nguyên nháp/định dạng/trang và các lựa chọn.

Kiểm chứng: 320×568, 360×640, 390×500, 430×932; 4 font mới phân trang không mất chữ và giữ qua reload. Gợi ý chính mình/chọn bằng bàn phím; vuốt touch thực trên Chromium, kéo chân giấy bằng chuột, reduced motion và kéo ngắn; bước phong bì/quay lại; mẫu nứt giống nhau qua hai lần mở, đủ 4 lần mới hiện giấy. Các ghi chú cũ về nứt 8 tia đều/nút mũi tên/font cố định mô tả bản trước.


### Phong bì và gửi thử local

Nguồn phong bì thật: [Paper Source — bảng màu phong bì](https://www.papersource.com/collections/paper-envelopes), [Luxe Blush với nắp nhọn](https://www.papersource.com/products/luxe-blush-a9-envelopes-0196940045321), [Papier — màu trơn và họa tiết/viền](https://www.papier.com/au/envelopes/). Dựng lại các đặc điểm đơn giản bằng CSS/SVG: cành nhỏ trên giấy kem, cánh hoa trên giấy hồng, mép caro xanh lá, kraft và sọc xanh. Không dùng ảnh/nhãn hiệu nhà bán làm nội dung thư. Gallery điều khiển bằng touch/pen/chuột và ArrowLeft/Right, giữ vị trí thật khi thả rồi ease-out 360ms sang tờ gần nhất; chỉ bật scroll snap sau khi dừng. Bấm sau kéo không chọn nhầm.

Ở “đóng sáp.” có dòng nhỏ “Ấn vào khoảng trống bên dưới để đóng sáp và gửi đi.”. Mặt sau có vòng nét đứt tại chỗ sáp. Thanh màu hiện trực tiếp 8 swatch, cuộn ngang, có nhãn truy cập. Bấm vùng bên dưới header hoặc vòng nét đứt: cây dấu hạ xuống, sáp xuất hiện dưới đế, giữ đúng 1 giây rồi nhấc lên; tổng 2.6 giây. Khóa màu/back và chống bấm lặp trong lúc đóng; rời màn hủy, không gửi. Reduced motion thực hiện trực tiếp.

Prototype lưu bản gửi thử vào localStorage rồi mới báo thành công; tự gửi cho ID hiện tại thêm thư vào inbox, giữ mẫu phong bì/màu sáp/nội dung/font/giấy khi đọc lại. Gửi ID khác chỉ lưu bản thử local, không có chuyển qua mạng. Lỗi lưu không báo thành công và không mất nháp. Thành công xóa nháp, có nút về hộp thư. Hiện giữ tối đa 50 bản gửi thử. Cửa sổ đổi tên/ID chỉ viết hoa chữ đầu; bỏ uppercase toàn bộ.

Kiểm chứng hiện tại: màn 320×568/360×640/390×500/430×932, kéo chuột ở textarea và touch từ lề giấy; gallery/tiêu đề/back/màu sáp không tràn khung; tự gửi → mở sáp/đọc đúng nội dung và màu → reload còn thư. Kiểm tra chặn tiêu đề rỗng, thời gian giữ dấu, không gửi lặp, storage lỗi/cho thử lại/giữ nháp, reduced motion và rời màn giữa lúc đóng dấu. Ảnh: `preview-envelope-choice.png`, `preview-envelope-title.png`, `preview-compose-seal.png`, `preview-compose-stamp.png`, `preview-compose-sent.png`.


Điều chỉnh gallery/đóng dấu: bỏ mẫu viền lá; nếu nháp/thư cũ dùng mẫu đó thì đổi sang caro lá khi khôi phục, không xóa dữ liệu. Các màu trơn có motif riêng dạng nét mảnh ở mép/góc, giữ vùng chữ thoáng. FLIP dùng đúng phong bì đang nhìn, từ rect hiện tại tới ô nhập tiêu đề, không dựng một tờ mới rồi scale tại chỗ. Nhãn người gửi/người nhận/ngày cũng chuyển đến vị trí cuối; ô tiêu đề hiện khi tờ đến nơi.

Góc nhìn dấu khớp với mặt phong bì: nhìn từ trên xuống, đế đồng tròn đồng tâm sáp, cán gỗ thu ngắn theo phép chiếu. Hạ dọc trục vuông góc giấy, kích thước chiếu giảm, bóng gần mặt giấy thu lại/đậm hơn. Giọt sáp có trước tiếp xúc, dàn khi ép, giữ khoảng 2 giây, sau đó nhấc dọc trục và vết hằn mới lộ. Không dựng cây dấu nhìn ngang đặt lên mặt giấy nhìn thẳng.

Kiểm chứng: thả ở hơn nửa trang bằng chuột/touch thật cho scrollLeft đi qua nhiều frame trung gian (không snap tức thời); kiểm tra rect đầu/đích FLIP chính xác tại 320×568, 390×500, 430×932; tâm đế dấu và sáp trùng nhau, vết hằn ẩn lúc ép/hiện sau khi nhấc, gửi thử vẫn lưu một lần. Giữ lại nháp/thư legacy dùng mẫu wave. Các thông số mẫu/animation ở ghi chú lịch sử trước đó mô tả phiên bản cũ.


### Thư đã gửi và bộ phong bì hiện tại

Dưới heading hộp thư có “thư đến” / “thư đã gửi”. Hai mục dùng chung nút phong bì/danh sách, carousel và menu cố định. Sent lấy dữ liệu gửi thử đã lưu trên thiết bị, mới nhất trước; thể hiện đúng tên người nhận, tiêu đề và ngày. Mở để đọc trực tiếp, không bắt xem mở sáp; không có tim ghim trong sent. Back giữ mục và lá đang xem. Đọc bản sent không đánh dấu bản self-received là đã đọc. Nếu chưa có bản gửi thì hiện “Cậu chưa gửi lá thư nào.”.

Thứ tự phong bì: hồng phấn trơn → chim sẻ trên giấy kem → xanh lá trơn → kraft → sọc xanh. Chỉ rose/sage là hai mẫu màu trơn. Chim sẻ là ảnh PNG nền trong suốt tạo/chỉnh bằng built-in image_gen, không vẽ bằng code; lưu `prototype/assets/sparrow.png`, prompt đầy đủ trong README cùng thư mục. Bỏ SVG cành nhỏ, cánh hoa và caro. ID mẫu không đổi nên nháp/thư cũ vẫn giữ dữ liệu. Mẫu mặc định là rose.

Kiểm chứng: 320×568/360×640/390×500/430×932, sent rỗng/có dữ liệu, tên người nhận và nội dung đúng, đổi list/carousel, Back giữ vị trí, favorite/unread ở thư đến độc lập; bản gửi mới vào sent và reload giữ dữ liệu. Gallery giữ năm mẫu, chim ở số 2, đúng hai mẫu không có pattern; xem ảnh chim ở góc phong bì.


### Zoom tiêu đề và ký hiệu ghim

Bước nhập tiêu đề phóng 1.65×, pan về vùng nhập; mép phong bì tràn khung và bị crop có chủ đích. Input tự thu chiều rộng trước transform để chữ/caret không tràn vùng nhìn thấy, không viền/underline/focus box. Vẫn có label truy cập và placeholder. FLIP xuất phát từ tờ gallery thật; khi sang seal co về toàn phong bì trong 600ms cùng lúc xoay.

Các stamp symbol chung cho cả gallery/title/mailbox: hoa (hồng), hình chim (chim sẻ), lá (xanh lá), nút dây (kraft), máy bay giấy (sọc xanh). Nút ghim trong inbox/list dùng symbol đúng template, nét từ 1.35 lên 2.5 khi ghim; giữ nguyên form và kích thước. Không thêm icon tim hoặc tô kín symbol. 5 thư mẫu có ánh xạ tương ứng; thư đã gửi hiển thị symbol trang trí, không phát sinh chức năng ghim sent. Chim trang trí trên phong bì cream vẫn dùng PNG imagegen.

Timeline dấu hiện tại: hạ đến 720ms → ép hoàn chỉnh 900ms → giữ đến 1900ms (1000ms) → nhấc đến 2600ms. Bóng, sáp và vết hằn đồng bộ các mốc này; reduced motion bỏ hoạt cảnh. Các ghi chú giữ 2 giây phía trên là bản cũ.

Kiểm chứng: ghim tăng nét, bấm không mở thư, thứ tự ghim/ngày và reload giữ lựa chọn; 5 symbol khác nhau đúng cả gallery và mailbox. Rect đầu/đích của FLIP khớp, phóng >1.6 lần và crop thật; input không viền vẫn nhìn trọn ở 320×568/360×640/390×500/430×932 và khi giảm chiều cao mô phỏng bàn phím. Đo keyframe giữ đúng 1000ms và gửi thử hoàn tất.


### Kéo thư vào góc đỏ để xóa

Nhấn giữ 450ms lên thư trong mục thư đến hoặc thư đã gửi, ở phong bì hoặc danh sách. Toàn bộ app/header/menu được blur 6px và vô hiệu hóa tạm thời; chỉ mini envelope 124px cùng vùng xóa góc trên phải rõ nét. Mini theo tay/con trỏ; góc đỏ có hình phần tư tròn và trash icon, đậm lên khi nhận thư. Thả trong vùng xóa để xóa sau nhịp thu/fade 180ms. Thả ngoài hoặc hủy thì thư trở về; không mở nhầm thư sau khi nhấc. Không yêu cầu confirm thêm sau thao tác thả có chủ đích.

Xóa lưu riêng theo mục: xóa sent không xóa received của thư tự gửi, và ngược lại. Sau reload không hiện lại. Nếu localStorage lỗi, thư vẫn còn và có thông báo thử lại. Không thay thao tác ghim; nhấn giữ symbol ghim không kích hoạt xóa. Di chuyển sớm trước hold vẫn vuốt carousel/cuộn list, menu đứng yên. Escape/pointercancel/mất capture/đổi màn/resize/blur dọn overlay và hủy. Keyboard: focus thư → Delete → Enter ở trash để xóa, Escape để hủy. Reduced motion bỏ nhịp thu/fade, giữ thao tác có chủ đích.

Ký hiệu chim sẻ hiện là hình chim side profile đơn giản với mỏ, mắt, cánh và chân, thay lông chim trước đó; nét ghim 1.35/2.5 vẫn như cũ. Ảnh trang trí PNG không đổi.

Kiểm chứng: mouse hold/drag/release và touch thật bằng Chromium; hover trash/hit circle, thả ngoài/hủy không xóa hoặc mở thư; cuộn list/vuốt carousel trước ngưỡng hold giữ hoạt động. Xóa fixture/sent/self-received độc lập và bền qua reload, xóa lá cuối về trạng thái trống. Keyboard và storage lỗi/giữ dữ liệu, resize/Escape hủy, fixed navigation. Bố cục 320×568/390×844/430×932 và desktop 800×900; bird SVG có outline và mắt, leaf SVG riêng. Ảnh: `preview-mail-delete.png`, `preview-mail-delete-hover.png`.

24/10: cảnh gửi mới dùng hòm thư AI vẽ tay hồng đất/kem trên nền trong suốt; giữ phong bì đang chọn làm vật bay. Thu nhỏ, bay2vòng rồi trượt vào khe hòm, thay fade cũ. Xem SEND_ANIMATION.md để lấy prompt/asset/timing.
