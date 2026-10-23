# Working Guidelines

## Core rules

1. Đọc file này và tra `PROJECT_ARCHITECTURE.md` trước khi sửa. Mở trực tiếp file liên quan, kiểm chứng code khi tài liệu mâu thuẫn.
2. Ưu tiên giao diện theo `docs/DESIGN.md`. Giao tiếp và tài liệu dùng tiếng Việt; giữ nguyên identifier kỹ thuật.
3. Chỉ sửa phạm vi yêu cầu. Không cleanup/refactor ngoài scope, không thêm dependency hoặc layer không cần thiết.
4. Phân biệt prototype demo với app Android/API online đã triển khai; không nhận các tính năng còn thiếu (nhạc, push, recovery) là đã có. Chỉ báo gửi thật khi API đã lưu thành công.
5. Test theo impact; cập nhật architecture map khi thêm feature/file/symbol có vai trò kiến trúc.
6. Người dùng chọn alwaysdata cho backend. Khi được yêu cầu cập nhật backend, đọc `docs/ALWAYSDATA.md` và dùng cấu hình `.env.alwaysdata` hiện có; không hỏi lại token đã lưu, không in nguyên file hoặc token, không đưa bí mật vào Git/APK. Dùng scripts/deploy_alwaysdata.py --deploy để upload/restart với backup/rollback; chỉ báo thành công sau health check khớp release. Giữ database ngoài release và giữ nguyên APK/OTA signing keys trong .secrets; cập nhật giao diện dùng release_web.py với số version tăng.

## Lệnh `End.` và bàn giao context

- Khi người dùng gửi `End.`, dừng triển khai tính năng mới và cập nhật bản bàn giao trong `handoff.md` trước khi kết thúc lượt.
- Ghi những gì đã hoàn tất, việc đang dang dở, kiểm chứng đã chạy, giới hạn và thông tin cần để context tiếp theo tiếp tục đúng chỗ. Phân biệt rõ tính năng dự kiến với công việc đang làm dở; không tự nhận đã hoàn thành việc chưa kiểm chứng.
- Cập nhật bản bàn giao gần nhất thay vì nối thêm nhật ký dài sau mỗi phiên. Nội dung bàn giao lưu riêng ở `handoff.md`; working guide chỉ lưu quy tắc lệnh. Context tiếp theo đọc `handoff.md` cùng architecture map, kiểm chứng code liên quan và tiếp tục theo yêu cầu mới của người dùng.

## Workflow

- Xác định feature → file → symbol từ map. Thiếu thông tin thì search identifier, sau đó thư mục liên quan; dừng khám phá khi đủ. Không scan toàn repo theo thói quen; nếu thật sự cần và chưa được cho phép, giải thích phạm vi rồi hỏi.
- Bỏ qua `.git`, `node_modules`, generated, binary font, build output và lockfile lớn nếu không liên quan.
- Trước thay đổi từ 5 file hoặc nhiều module: báo ngắn phạm vi. Các quyết định lớn về framework, danh tính username, backend, database, API hoặc dependency cần trình bày trade-off trước khi chốt; tôn trọng ủy quyền sẵn có từ người dùng.
- Tự quyết chi tiết UI nhỏ theo hướng đã thống nhất. Không yêu cầu xác nhận lại các bước đã được ủy quyền.
- Kiểm tra file sửa và dependency trực tiếp; chạy kiểm tra cần thiết. UI phải xem ở màn hình nhỏ và kiểm tra thao tác, không chỉ syntax.
- Tài liệu mô tả code thật; tính năng tương lai phải ghi là dự kiến. Không tạo log cho mọi task hoặc entry point trùng chức năng.
- Kết thúc báo kết quả, file quan trọng, kiểm chứng đã thực hiện và giới hạn còn lại. Phát hiện ngoài scope chỉ báo ngắn, không tự sửa.
