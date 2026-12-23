# Kết nối alwaysdata

Người dùng đã chọn alwaysdata và đã tạo tài khoản (23/10/2026). Dùng FastAPI + SQLite cho hướng backend này; không tự chuyển sang Cloudflare. Backend đã triển khai và health check online thành công; APK release đã build/ký. Xem docs/ANDROID.md cho build và OTA.

## Bước 1: Hosting

Đăng nhập https://admin.alwaysdata.com. Kiểm tra đã có hosting Free trong danh sách account; hồ sơ đăng nhập và hosting account là hai thứ khác nhau. Tên hosting xuất hiện trong địa chỉ `https://TEN_HOSTING.alwaysdata.net`. Nếu mới có hồ sơ, tạo hosting Free trước; không cần mua domain.

## Bước 2: API token

Vào **Profile**, bật xác thực hai bước (2FA) trước: alwaysdata yêu cầu 2FA để tạo/sửa token. Sau đó vào **Access tokens**, tạo token riêng cho dự án với tên dễ nhận biết, ví dụ `letter-together-deploy`. Token có cùng quyền với profile đã tạo nó; không giả định có checkbox giới hạn quyền riêng theo token. Token không phải mật khẩu đăng nhập hoặc URL backend.

Dán token vào `ALWAYSDATA_API_TOKEN` và tên hosting vào `ALWAYSDATA_ACCOUNT` trong file `.env.alwaysdata` ở thư mục gốc. Không thêm dấu hai chấm sau token; script tự tạo HTTP Basic Auth đúng định dạng. Các trường khác chưa cần điền.

File riêng này bị Git bỏ qua; chỉ `.env.alwaysdata.example` là bản mẫu được theo dõi. Token quản trị không được đưa vào prototype, assets, APK, bundle cập nhật, log hoặc tin nhắn. Không đọc/in nguyên file khi đã có token. Đường dẫn SSH key về sau lưu tại `ALWAYSDATA_SSH_KEY_PATH`, không lưu nội dung private key trong code.

## Bước 3: Kiểm tra

Tại thư mục dự án:

```powershell
python scripts/alwaysdata.py --check
```

Chỉ gọi GET tới `https://api.alwaysdata.com/v1/`. Nếu chưa biết account, để trống `ALWAYSDATA_ACCOUNT`: lệnh sẽ đọc danh sách tên hosting có thể truy cập. Lệnh không in token hoặc response thô, không upload/restart/xóa gì. Kết nối thành công chưa chứng minh có quyền chỉnh sửa và không có nghĩa backend đã được deploy.

## Bước 4: Khóa SSH — đã kết nối

Đã kiểm tra API thật: hosting `lettertogether`, một site ID `1089998`. Người dùng cung cấp ảnh xác nhận SSH user `lettertogether`, home `/home/lettertogether/`. Đã tạo cặp Ed25519 riêng cho dự án, lưu trong `.secrets/` (Git ignored, quyền NTFS thư mục giới hạn người dùng Windows hiện tại):

- Private key `.secrets/alwaysdata_ed25519.pem`: không hiển thị/commit/upload.
- Public key `.secrets/alwaysdata_ed25519.pub`: nội dung để dán vào alwaysdata.
- Fingerprint public key: `SHA256:WV/zG7ZwCcHw2TggQ6yj4rbeI+ymvHXcBAIh1fATrks`.

Đã điền trường SSH host/user/key path và site ID/base URL còn trống trong `.env.alwaysdata`, giữ nguyên token và cấu hình có sẵn. Host `ssh-lettertogether.alwaysdata.net`, user `lettertogether`. Kiểm tra cặp key khớp và OpenSSH đọc được public key; đã đăng nhập SSH thành công, hosting chạy Python3.13.16. Host key được ghim lần kết nối đầu trong .secrets/alwaysdata_known_hosts; những lần sau StrictHostKeyChecking=yes.

Trong trang Remote access → SSH, bấm icon chìa khóa ở user `lettertogether`, **Add a SSH Key**, rồi dán toàn bộ dòng từ file `.pub`. Người dùng đã báo thêm khóa và đăng nhập đã thành công. Không yêu cầu thêm lại key hoặc gửi mật khẩu. Không tạo cặp key mới nếu cặp hiện tại đã tồn tại.

## Bước 5: Upload và vận hành — đã có lệnh deploy

API quản lý cấu hình site và có action restart. Việc đưa code lên/cài dependency cần thêm SSH/SFTP; API token không tự thay thế kết nối SSH. Sau khi kiểm tra token/account, thiết lập SSH bằng key, xác minh host key, rồi mới thêm quy trình upload, migration, health check và restart. Không yêu cầu mật khẩu quản trị trong file này.

Với FastAPI/ASGI, alwaysdata hướng dẫn dùng site loại **User program**, chạy Uvicorn bind `$IP`/`$PORT`; không chọn Python WSGI. Database phải nằm ngoài thư mục release để các lần cập nhật không ghi đè thư.

Khi người dùng yêu cầu **refresh/cập nhật backend**, đọc cấu hình riêng hiện có và dùng kết nối đã thiết lập, không hỏi lại token, không in bí mật và không yêu cầu lặp lại quyền đã được cấp. Thực hiện kiểm tra, giữ database và sao lưu trước migration, chỉ báo deploy thành công sau health check. Lệnh deploy đã hoạt động và đã dùng để đưa backend lên hosting. Không tạo tác vụ nền tự deploy khi không có yêu cầu.

## Vận hành hiện tại

- Site `1089998`, public URL https://lettertogether.alwaysdata.net, loại `user_program`, ép HTTPS, cache API tắt.
- Code: `/home/lettertogether/apps/letter-together/releases/<release>`; symlink `current` trỏ bản đang chạy, venv theo từng release.
- Dữ liệu: `/home/lettertogether/letter-together-data/letters.sqlite3` (WAL), không nằm trong ZIP/release. Backup SQLite nhất quán tại thư mục `backups` bên cạnh mỗi lần deploy.
- Gói web cập nhật/APK công khai: `/home/lettertogether/letter-together-data/updates`; chỉ thư mục này được serve ở `/updates`, không serve database hoặc backup.

```powershell
python scripts/alwaysdata.py --check
python scripts/deploy_alwaysdata.py --deploy
.\.venv\Scripts\python.exe scripts/release_web.py --version 4 --publish
python scripts/publish_apk.py
```

Chọn web version lớn hơn manifest hiện tại. Script deploy tạo ZIP từ allowlist backend/prototype (không .env/key/preview), SCP qua key đã lưu và host key strict; cài Python venv với `--no-user` (alwaysdata có pip mặc định user install), kiểm tra schema, backup database, đổi symlink và PATCH site/restart qua API. Sau đó poll health check phải có release ID mới; nếu lỗi sau switch thì phục hồi symlink và cấu hình site cũ/restart, không giả báo thành công. Cấu hình site trước deploy lưu riêng trong .secrets. Health check production `/api/health`, không tạo thư/user giả để kiểm tra.

Các release/backup hiện được giữ lại, chưa có retention xóa tự động. Theo dõi dung lượng gói Free trước nhiều lần deploy. Không xóa database khi refresh backend. Chưa có push, nhạc hoặc cơ chế khôi phục mã thiết bị.

Quyền tự gửi thư chỉ áp dụng cho UUID nội bộ trong `ALWAYSDATA_SELF_SEND_ADMIN_IDS`. Để trống để tắt.

## Nguồn chính thức

- API authentication: https://help.alwaysdata.com/en/docs/development/api/usage/
- Token/2FA: https://help.alwaysdata.com/en/docs/admin-billing/profile/tokens/
- Site API/restart: https://api.alwaysdata.com/v1/site/doc/
- SSH key UI: https://help.alwaysdata.com/en/docs/web-hosting/remote-access/ssh/use-keys/
- SSH/address: https://help.alwaysdata.com/en/docs/technical-specifications/login-details/
- ASGI: https://help.alwaysdata.com/en/docs/web-hosting/languages/python/configuration/

Dọn dung lượng24/10: ba build cũ081226/082146/083407 đã sao lưu đầy đủ về .secrets/hosting-release-backups/early-builds-20261024.tar.gz, kiểm tra6123entry/SHA256 trước xóa bản remote. Hai build chưa hoàn chỉnh081150/173743 cũng đã dọn. Các release gần đây, current, database, backups và updates giữ nguyên. Lần deploy173743 thất bại khi pip báo disk quota, chưa switch current; OTA14 đã publish thành công riêng.

Chuẩn bị phát hành hẹn giờ24/10: đã lưu hai build135722/135930 đầy đủ về .secrets/hosting-release-backups/retired-builds-20261024.tar.gz (9834entry, SHA256 cba96eb516b578d7004d6b24938a22407e5d5b5884f178512f7176942813eb6e) rồi dọn bản remote để đủ quota. Giữ current và các release gần nhất, database/backups/updates. Migration5 thêm scheduled_at và index, xóa metadata nhạc khỏi cột legacy nhưng giữ cột nullable để rollback tương thích. ScheduledDelivery chạy cùng lifespan2giây/lượt, không phụ thuộc Firebase.

Hẹn giờ đã phát hành: backend20261023T175949Z-1bc0a507fa6e, health đúng release; backupSQLite do deployscript tạo trước switch. OTA15(minNative5), APK0.1.5 cùng khóa, alias0.1.0–0.1.4 đã thay có backup contents theo hash/manifest. Chỉ xác nhận artifact và health; chưa kiểm thử giao thư hẹn giờ theo quy tắc người dùng tự test.

Lượt cảnh gửiAI24/10: staging182207 thiếu quota khi pip install, chưa switch. Dọn venv sinh tự động của các build110453/111528/115158/121628/123821/125103/133459 (giữ nguyên source/assets), dọn staging thất bại182207. Các môi trường gần đây/current và DB/backups/updates giữ nguyên.

Đợt chỉnh hòm/tap: dọn riêng venv sinh tự động của144310/165813, giữ source và các môi trường gần nhất/current. Release183654 đã lên, health đúng ID; web17/APK0.1.7 phát hành, alias cũ backup theo hash. Không chạy test tính năng.
