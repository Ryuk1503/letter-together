# Letter Together

App viết thư Android, giữ giao diện giấy thư và animation của prototype. Backend đã chạy trên alwaysdata, nhận diện theo mã thiết bị để không cần màn đăng nhập.

- App/web online: https://lettertogether.alwaysdata.net
- Health check: https://lettertogether.alwaysdata.net/api/health
- [Tải APK đã ký](https://lettertogether.alwaysdata.net/updates/letter-together-0.1.0.apk) — Android 8.0 trở lên. Link cũ được giữ theo yêu cầu, hiện tải APK **0.1.7** (toàn màn hình, thông báo Firebase và hẹn giờ gửi thư). Link đúng phiên bản: https://lettertogether.alwaysdata.net/updates/letter-together-0.1.7.apk. Bản local: `dist/letter-together-0.1.7.apk`.
- Mã Android: `android/`; API FastAPI + SQLite: `backend/`; giao diện: `prototype/`.
- Sơ đồ source: [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md).
- Vận hành hosting: [docs/ALWAYSDATA.md](docs/ALWAYSDATA.md).
- Build và cập nhật Android: [docs/ANDROID.md](docs/ANDROID.md).

## Chạy thử

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8080
```

Mở `http://127.0.0.1:8080` để dùng API thật với database local trong `.local-data/`. Mở trực tiếp `prototype/index.html` hoặc serve tĩnh thư mục prototype để xem chế độ demo độc lập. Demo và app online dùng dữ liệu riêng; thư mẫu không được tự nhập thành thư đã gửi thật.

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe scripts/build_android.py --web-version 1
python scripts/deploy_alwaysdata.py --deploy
.\.venv\Scripts\python.exe scripts/release_web.py --version 4 --publish
```

Phiên bản web phải tăng so với bản đã publish; kiểm tra manifest hiện tại trước khi chọn số mới. Lệnh deploy dùng cấu hình riêng `.env.alwaysdata` và SSH key đã thiết lập, không cần nhập lại API token. Không đưa file bí mật hoặc APK keystore lên Git.

## Đã có

- Tên hiển thị, ID duy nhất, ảnh đại diện, tìm người nhận, gửi/nhận thư qua server. Tự gửi chỉ dành cho tài khoản admin được cấu hình; tài khoản thường chỉ gửi cho người khác.
- Hộp thư cố định, phong bì/danh sách, ghim, trạng thái đọc và xóa riêng bản gửi/nhận, lưu trên server.
- Editor phân trang với 7 font tiếng Việt offline, giấy/phong bì/sáp; lưu nháp trên thiết bị.
- Thống kê dạng lịch và số liệu tháng/toàn bộ dữ liệu còn lưu; sáng/tối.
- APK WebView giữ origin cố định và tài nguyên offline, chọn ảnh hệ thống, nút Back Android.
- Cập nhật giao diện/JavaScript ngay trong app bằng bundle P-256 có chữ ký số, kiểm tra hash và rollback nếu bản mới không khởi động. Không xóa localStorage/nháp khi cập nhật.

## Giới hạn hiện tại

Mã native/quyền Android mới vẫn cần APK mới cùng chữ ký; OTA chỉ cập nhật web bundle. Thông báo Firebase đã bật cho APK0.1.2 sau khi người dùng cho phép quyền; xem docs/FIREBASE.md. Đồng hồ ở chân giấy chọn gửi ngay (mặc định) hoặc hẹn giờ; server giao thư khi tới thời điểm đã chọn. Chức năng nhạc đã gỡ. Chưa có mã khôi phục tài khoản khi mất dữ liệu thiết bị. Thư mới được đồng bộ khi mở app và khoảng 30 giây một lần khi app đang hoạt động. Chưa có mã hóa đầu cuối; mã thiết bị là quyền truy cập hộp thư, không phải đăng nhập bằng tên.

APK release không bật WebView debugging; bản debug dùng riêng cho kiểm thử. Font kèm giấy phép OFL; ảnh chim sẻ có nguồn/prompt trong `prototype/assets/README.md`.
