# Thông báo thư mới qua Firebase

Bản0.1.9/code10: thông báo có tiêu đề `bạn có thư mới từ X`, nội dung `một lá thư mới đang chờ được mở từ hộp thư của bạn.`. X lấy từ users.name qua letters.sender khi firebase_sender phát thông báo; gửi thêm data.senderName cho foreground, background dùng notification title/body. Không gửi nội dung/tiêu đề thư vào FCM. App cũ ở nền nhận câu chữ server mới; foreground cần APK0.1.9. Không gửi thư test trong lượt này.

Đã cấu hình và phát hành APK0.1.2 ngày23/10/2026. Server→Firebase→emulator release đã nhận thông báo nền thật. Hai file riêng đã khớp project/package; server giữ khóa cạnh DB với quyền600, không đưa vào APK/public. Các bước dưới là hướng dẫn cấu hình cho máy phát hành.

## Phần người dùng cần thiết lập

1. Mở [Firebase Console](https://console.firebase.google.com/), tạo dự án cho Letter Together. Không cần bật Google Analytics, Firestore hoặc Authentication cho tính năng này.
2. Trong Project settings → General → Your apps, thêm ứng dụng Android với package chính xác `com.lettertogether.app`. Tải `google-services.json`, đặt thành `.secrets\firebase-google-services.json`. Không cần SHA certificate cho FCM. Có thể đăng ký thêm `com.lettertogether.app.debug` cùng project nếu muốn thử push thật trên emulator; bản release không yêu cầu cấu hình debug.
3. Project settings → Cloud Messaging: kiểm tra Firebase Cloud Messaging API (HTTP v1) đã bật; nếu chưa, mở liên kết quản lý API và bật Firebase Cloud Messaging API.
4. Project settings → Service accounts → Firebase Admin SDK → Generate new private key. Đặt file tải xuống thành `.secrets\firebase-service-account.json`. Hai file phải thuộc cùng một project. Đây là khóa riêng của server, không dán nội dung vào chat/Git/APK.
5. Báo đã đặt hai file. Agent sẽ kiểm tra project/package, chuyển khóa server bằng SSH vào `/home/lettertogether/letter-together-data/firebase-service-account.json` với quyền600, restart và kiểm tra health; build/ký/phát hành APK0.1.2 có cấu hình public. Cài đè cùng chữ ký để giữ mã thiết bị/thư/nháp. Quyền native mới cần APK mới, OTA không thêm quyền được.

## Mã và hành vi hiện tại

- `android/app/build.gradle` đọc duy nhất các trường public của google-services để tạo resources Firebase cho đúng package; không dùng plugin Google Services hoặc đưa nguyên thư mục .secrets vào build. Firebase Messaging26.0.0; không tích hợp Analytics.
- Manifest khai báo POST_NOTIFICATIONS, channel incoming_letters, small icon phong bì và service nhận FCM không exported. Auto-init token mặc định tắt. Sau phiên API đã xác thực/sync, web gửi mã thiết bị qua cầu nối chỉ đúng origin/main frame. Native hiện lời giải thích; bấm cho phép mới gọi hộp thoại quyền Android13+. Android8–12 dùng xác nhận trong app vì không có quyền runtime tương ứng. Để sau/từ chối không đăng ký nhận push. Từ APK0.1.4 không còn nút trong hồ sơ; nếu chưa có quyền/consent thì tự hỏi một lần mỗi phiên bản native.
- Token/mã thiết bị giữ trong SharedPreferences riêng không backup; token mới và resume/session thử đăng ký lại qua HTTPS X-Device-Key. Khi mất quyền, native thử hủy đăng ký; không hỏi lặp trong cùng phiên bản sau khi đã từ chối; phiên bản mới tự thử lại. Mất mạng lúc đăng ký có thể cần mở lại app/kéo làm mới sau khi có mạng.
- `/api/push/devices` POST/DELETE có owner authentication; mỗi danh tính thiết bị có một token mới nhất. Rotation xóa token cũ; transfer xóa hàng đợi cũ. Token không xuất hiện trong API profile/search/mail.
- SQLite schema3: push_devices và push_outbox; gửi thư INSERT outbox trong cùng transaction với letters/mailbox, retry clientId không tạo lại thông báo. Dispatcher chạy mỗi2s khi server có khóa Firebase; claim với lease và gửi ngoài transaction. Lỗi retry tối đa8 lần, hạn24h; token unregistered được dọn. Lọc thư đã đọc/xóa trước khi claim. Hàng đợi xóa theo FK khi thư gốc/token bị xóa.
- `backend/push.py` dùng Admin SDK7.7.0, notification+data letterId, Android high priority/channel/tag, nội dung thông báo chung không có body/subject thư. Background do Firebase/Android hiển thị, foreground do LetterMessagingService/PushNotifications hiển thị. Tag letterId hạn chế thông báo trùng khi retry. Không đảm bảo exactly-once ở nhà cung cấp.
- Bấm thông báo mở hộp thư đến và thư tương ứng sau sync; nếu thư đã xóa thì về hộp thư. Lưu nháp nếu đang soạn. Không lấy việc gửi push thất bại làm thất bại gửi thư.
- Firebase nhắm giao nhanh nhưng phụ thuộc mạng/Google Play services/Android; Android force-stop có thể chặn nhận cho đến khi mở app lại. Đã kiểm chứng thông báo nền thật trên emulator có Google Play services; chưa thử điện thoại vật lý.

## Nguồn chính thức

- [Thiết lập FCM Android và xin quyền](https://firebase.google.com/docs/cloud-messaging/android/get-started)
- [Quyền thông báo Android13+](https://developer.android.com/develop/ui/compose/notifications/notification-permission)
- [Xác thực server và HTTP v1](https://firebase.google.com/docs/cloud-messaging/send/v1-api)
- [Nhận thông báo foreground/background](https://firebase.google.com/docs/cloud-messaging/android/receive-messages)
