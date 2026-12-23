# Working Guidelines

## Core rules

1. Đọc file này và tra `PROJECT_ARCHITECTURE.md` trước khi sửa. Mở trực tiếp file liên quan, kiểm chứng code khi tài liệu mâu thuẫn.
2. Ưu tiên giao diện theo `docs/DESIGN.md`. Giao tiếp và tài liệu dùng tiếng Việt; giữ nguyên identifier kỹ thuật.
3. Chỉ sửa phạm vi yêu cầu. Không cleanup/refactor ngoài scope, không thêm dependency hoặc layer không cần thiết.
4. Phân biệt prototype demo với app Android/API online đã triển khai; không nhận các tính năng còn thiếu (nhạc, push, recovery) là đã có. Chỉ báo gửi thật khi API đã lưu thành công.
5. Sau mỗi thay đổi, luôn tự kiểm thử phù hợp rồi phát hành khi đạt; không chờ người dùng nhắc test hoặc yêu cầu phát hành lại. Chọn bộ kiểm thử nhỏ nhất đủ xác minh hành vi đã sửa và rủi ro trực tiếp, gom các trường hợp vào ít lượt chạy nhất. Chỉ chạy lại/mở rộng khi có lỗi, sửa tiếp hoặc còn nghi vấn; không chạy lặp/full suite/emulator không cần thiết. Cập nhật architecture map khi thêm feature/file/symbol có vai trò kiến trúc.
6. Người dùng chọn alwaysdata cho backend. Khi phát hành thay đổi cần cập nhật backend, đọc `docs/ALWAYSDATA.md` và dùng cấu hình `.env.alwaysdata` hiện có; không hỏi lại token đã lưu, không in nguyên file hoặc token, không đưa bí mật vào Git/APK. Dùng scripts/deploy_alwaysdata.py --deploy để upload/restart với backup/rollback; chỉ báo thành công sau health check khớp release. Giữ database ngoài release và giữ nguyên APK/OTA signing keys trong .secrets; cập nhật giao diện dùng release_web.py với số version tăng.

## Lệnh `End.` và bàn giao context

- Khi người dùng gửi `End.`, dừng triển khai tính năng mới và cập nhật bản bàn giao trong `handoff.md` trước khi kết thúc lượt.
- Ghi những gì đã hoàn tất, việc đang dang dở, kiểm chứng đã chạy, giới hạn và thông tin cần để context tiếp theo tiếp tục đúng chỗ. Phân biệt rõ tính năng dự kiến với công việc đang làm dở; không tự nhận đã hoàn thành việc chưa kiểm chứng.
- Cập nhật bản bàn giao gần nhất thay vì nối thêm nhật ký dài sau mỗi phiên. Nội dung bàn giao lưu riêng ở `handoff.md`; working guide chỉ lưu quy tắc lệnh. Context tiếp theo đọc `handoff.md` cùng architecture map, kiểm chứng code liên quan và tiếp tục theo yêu cầu mới của người dùng.

## Workflow

- Xác định feature → file → symbol từ map. Thiếu thông tin thì search identifier, sau đó thư mục liên quan; dừng khám phá khi đủ. Không scan toàn repo theo thói quen; nếu thật sự cần và chưa được cho phép, giải thích phạm vi rồi hỏi.
- Bỏ qua `.git`, `node_modules`, generated, binary font, build output và lockfile lớn nếu không liên quan.
- Trước thay đổi từ 5 file hoặc nhiều module: báo ngắn phạm vi. Các quyết định lớn về framework, danh tính username, backend, database, API hoặc dependency cần trình bày trade-off trước khi chốt; tôn trọng ủy quyền sẵn có từ người dùng.
- Tự quyết chi tiết UI nhỏ theo hướng đã thống nhất. Không yêu cầu xác nhận lại các bước đã được ủy quyền.
- Đọc lại file sửa và dependency trực tiếp, rồi chạy kiểm thử tối thiểu có ý nghĩa: UI ưu tiên một lượt trình duyệt với các trạng thái liên quan; API dùng test tập trung; chỉ dùng emulator khi cần xác minh native. Không viết test chỉ lặp lại implementation. Khi các kiểm tra đạt, tự phát hành trong phạm vi thay đổi: web dùng signed OTA, backend deploy khi cần, native mới build APK cùng signing key. Kiểm tra chữ ký/checksum artifact public và health khi deploy; giữ dữ liệu/backup/rollback. Không phát hành bản còn lỗi hoặc bỏ qua kiểm tra thất bại; báo rõ nếu có trở ngại. Thay đổi chỉ tài liệu/quy tắc thì đọc lại, không phát hành app nếu không có mã app đang chờ phát hành.
- Tài liệu mô tả code thật; tính năng tương lai phải ghi là dự kiến. Không tạo log cho mọi task hoặc entry point trùng chức năng.
- Kết thúc báo kết quả, file quan trọng, kiểm chứng đã thực hiện và giới hạn còn lại. Phát hiện ngoài scope chỉ báo ngắn, không tự sửa.
