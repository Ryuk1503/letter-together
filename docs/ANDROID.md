# Android và cập nhật trong app

## Build

Package `com.lettertogether.app`, minSdk26/targetSdk36, versionCode1/versionName0.1.0. Java17, Android Gradle plugin8.13.0, Gradle wrapper8.14.3 có checksum. Không dùng Capacitor hoặc chuyển giao diện sang framework khác; WebViewAssetLoader phục vụ tài nguyên tại origin HTTPS cố định `https://appassets.androidplatform.net/app/`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/build_android.py --web-version 1
```

Máy hiện tại đã có JDK17 và SDK36. Máy khác đặt `LETTER_JAVA_HOME`/`ANDROID_HOME`. Script tạo public assets có allowlist trong android/app/build/generated/letter-assets, ghi runtime API URL công khai, ký APK bằng key riêng; kết quả dist/letter-together-0.1.0.apk và checksum.

Private APK key `.secrets/letter-together.jks`, password `.secrets/android-signing.json`; private OTA key `.secrets/update-signing.pem`. Giữ lại các file này để ký những bản sau; không tự tạo key thay thế, không commit/đưa vào APK/bundle. Build chỉ đóng public verification key vào APK. Cả thư mục .secrets đã Git ignored và giới hạn quyền NTFS cho user hiện tại.

## Phát hành web bundle

```powershell
.\.venv\Scripts\python.exe scripts/release_web.py --version 4 --publish
```

Chọn số lớn hơn manifest đang online (đọc payload của /updates/manifest.json). Không overwrite số phiên bản đã publish. Script zip đúng HTML/JS/fonts/assets, config mode online và webVersion, ký payload JSON bằng ECDSA P-256/SHA256, upload ZIP rồi atomic replace manifest bằng SSH. Không restart API hoặc thay database. Manifest và ZIP ở ~/letter-together-data/updates, FastAPI phục vụ /updates/.

Native kiểm tra HTTPS cùng host, chữ ký public key đã đóng trong APK, version tăng/minNative, hash/kích thước archive và đường dẫn khi giải nén. Tải gói ở background, đề nghị người dùng áp dụng; lưu nháp trước khi đổi gói. Origin không đổi nên localStorage và mã thiết bị giữ nguyên. Có nút cập nhật trong hồ sơ Android và tự kiểm tra sau khi mở app.

Gói mới là trial cho tới khi JS báo ready qua origin-restricted WebMessageListener. Nếu không ready trong15s hoặc app tắt giữa trial, khởi động lại quay về bản trước; bản lỗi được đánh dấu không tự cài lại. Gói baseline của APK luôn còn để dự phòng. Cần version mới để sửa bản bị từ chối. Thay mã native hoặc thêm quyền vẫn phải tăng versionCode/build APK mới cùng key; không hứa OTA thay thế được native update.

## Kiểm chứng đã chạy

- Build release APK ký RSA3072, apksigner verify thành công; Android8.0+.
- Emulator API36.1: mở app, native bridge và assets HTTPS hoạt động; tải/verify/giải nén gói web2, bấm dialog native chuyển từ web1 sang web2 không cài lại APK. Nháp tiếng Việt và marker localStorage giữ nguyên; trial được đánh dấu healthy.
- API có kiểm thử ownership, retry đồng thời không trùng thư, tự gửi/xóa độc lập, reload và validation. Browser kiểm tra hai device context gửi qua đầy đủ editor/phong bì/tiêu đề/đóng sáp, nhận và ghim qua server.
- Unit test update: chữ ký bị sửa không verify, hash/size khớp và bundle/deploy archive không chứa file admin/private key/backend secrets.

Emulator dùng APK debug riêng com.lettertogether.app.debug để kiểm tra CDP; APK phát cho người dùng là release, không debug. Chưa xác nhận trải nghiệm trên điện thoại vật lý.


Kiểm chứng phát hành cuối 23/10/2026: web bundle3 đã publish có chữ ký, APK baseline web1; Android debug đã cập nhật1→2→3 không cài lại và giữ nháp/marker. Đã mô phỏng lần boot trial chưa healthy (version999999, previous2), khởi động lại tự quay về2 và đánh dấu bản lỗi, sau đó áp dụng3 thành công. APK release cuối đã verify chữ ký, download HTTPS khớp SHA256 với bản local; kiểm tra archive không có token hosting và các đường dẫn private/database trên web trả404. Link APK https://lettertogether.alwaysdata.net/updates/letter-together-0.1.0.apk. Android vật lý vẫn chưa thử.
