# Android và cập nhật trong app

## Cập nhật chỉ file thay đổi — APK0.1.10/code11, web31 (28/10/2026)

Đã đo OTA30 đầy đủ4.291.315byte trong khi29→30 chỉ thay index/config khoảng50.601byte nén. curl trên máy dev tải đầy đủ2,75–3,48s (manifest1,21s). Ảnh sparrow/mailbox chiếm3,36MB, font khoảng0,85MB; không phải nội dung mới nặng.

`release_web.release_artifacts` tạo fullZIP và deltaZIP từ3base gần nhất trong `.artifacts/web-updates/web-*.zip`. Manifest ký chứa full descriptor, danh sách hash từng file và deltas{from,size,sha256,url}. Giữ các archive base khi phát hành; nếu không có base phù hợp app vẫn dùng fullZIP. Chỉ phát hành manifest sau upload đầy đủ tất cảZIP, không sửa version đã publish.

`Offer.deltaFor(version)` chọn gói tương ứng nếu nhỏ hơn full. Native xác minh chữ ký metadata, checksum archive, giải nén phần đổi, copy file không đổi từ assets APK hoặc activeDirectory, rồi kiểm tra SHA256 mọi file đích theo manifest. Chỉ copy danh sách mới nên file bỏ đi không sống lại. Thư mục staging hoàn chỉnh độc lập trước activate, rollback không lệ thuộc base. Nếu base hỏng/thiếu hoặc delta lỗi, dọn staging rồi thử fullZIP; lỗi full không activate. Giữ HTTPS/host/size/path giới hạn. Buffer64KB có đệm, hex không dùng String.format trong bản production.

Giao diện chỉ tải sau nút cập nhật như bản0.1.8; tiến độ báo byte thực KB/MB và nói rõ khi chuyển full dự phòng. Discovery không tải ZIP. Thay native nên cần cài đè0.1.10một lần; APK bundledweb31, OTA31 minNative11. Những cập nhật sau cùng base có thể giảm mạnh dung lượng tùy file thực sự thay đổi; nếu đổi ảnh/font vẫn phải tải file đó.

Người dùng đã cho phép test riêng tác vụ này. Android giả lập native (không mở MainActivity, không tài khoản/thư thật) cùng đích31: full4.289.904byte/763ms; từAPKbase29:52.581byte/484ms; từactivebase30:2.214byte/234ms. Copy+verify tương ứng56/42/11ms. Corruptbase tự fallback full thành công; bad file hash, badZIPpath và chữ ký sửa đều từ chối. Không activate trong test. Các số này là một lượt đo trên giả lập, không phải cam kết tốc độ mạng điện thoại.

Bằng chứng `.artifacts/ota-performance/report.json`; helper `UpdatePerformanceCheck.java` với cờ instrumentation updatePerformanceTest. Fixture ký tạm dưới public updates/performance đã dọn sau test, manifest production không đổi trong khi test. `tests/test_ota_deltas.py`3test đạt (giảm payload thực, thêm/xóa file, signature bao gồm hash/delta, base hợp lệ); `.artifacts/check_update_dialog.py` đạt discovery-only, install rõ ràng, tiến độ, fallback, lỗi/để sau. Không chạy lại test ngoài phạm vi cập nhật.

## Luồng hiện tại — APK0.1.8/code9, web28

Bản này thay native updater, cần cài đè APK một lần với cùng signing key/package để giữ dữ liệu. OTA28 yêu cầu minNative9; các bản sau tiếp tục cập nhật giao diện trong app.

- `UpdateManager.check` chỉ tải manifest nhỏ, xác minh chữ ký và trả `Offer`; tuyệt đối không tải ZIP/giải nén trong discovery. `minNative` cao hơn trả offer để UI dẫn tới APK, không báo lỗi mạng.
- MainActivity gửi `letter-update-state` (ready/checking/available/current/check-error/downloading/verifying/installing/download-error/busy). Chỉ bridge `install-update:<version>` với offer khớp mới gọi download.
- `prototype/assets/updates.js/css` dựng dialog HTML riêng: “Đã có bản cập nhật mới.”, để sau/cập nhật. Bấm cập nhật mới hiện thanh tiến độ byte thực; xác minh gói và áp dụng có trạng thái riêng. Khi lỗi có thử lại. Back/để sau đóng lời mời; lúc tải khóa đóng để không mất tiến độ.
- Native kiểm tra lúc mở app và khi pull-refresh; các check trùng gộp lại. Pull-refresh chạy sync hộp thư và metadata-check độc lập, chờ kết quả check rồi dừng spinner; lỗi một bên không chặn lời mời cập nhật bên còn lại. Không dùng AlertDialog cho cập nhật.
- GET API tự thử lại1lần khi lỗi mạng/timeout/408/429/5xx hoặc JSON không đầy đủ. Không tự thử lại POST/PATCH/DELETE. Mailbox chỉ thay sau khi tải đủ cả hai folder; refresh chờ sync cũ xong rồi thực hiện lại để tránh kế thừa lỗi polling.
- Manifest và download đều retry mạng1lần. File tải thiếu được tải lại từ đầu; checksum/chữ ký và giới hạn ZIP vẫn bắt buộc, lỗi không activate và dọn file tạm. Gửi/kiểm tra update chỉ đúng HTTPS host đã cấu hình. Lưu nháp trước activate, giữ rollback và signing keys.
- Việc tải ở bước check đã được xác nhận từ mã cũ. Chưa xác định được nguyên nhân duy nhất của lỗi mạng chập chờn trên điện thoại; có thể vẫn cần kiểm tra kết nối/server nếu retry không giải quyết. Không coi retry là bằng chứng đã hết mọi lỗi mạng.

Không chạy feature test/emulator/Playwright cho thay đổi này theo quy tắc người dùng. Chỉ build, kiểm tra artifact/chữ ký và vận hành khi phát hành.

## Build

Package `com.lettertogether.app`, minSdk26/targetSdk36, versionCode2/versionName0.1.1. Java17, Android Gradle plugin8.13.0, Gradle wrapper8.14.3 có checksum. Không dùng Capacitor hoặc chuyển giao diện sang framework khác; WebViewAssetLoader phục vụ tài nguyên tại origin HTTPS cố định `https://appassets.androidplatform.net/app/`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/build_android.py --web-version 1
```

Máy hiện tại đã có JDK17 và SDK36. Máy khác đặt `LETTER_JAVA_HOME`/`ANDROID_HOME`. Script tạo public assets có allowlist trong android/app/build/generated/letter-assets, ghi runtime API URL công khai, ký APK bằng key riêng; kết quả dist/letter-together-0.1.1.apk và checksum.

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


## Toàn màn hình — APK 0.1.1

Ẩn thanh trạng thái và thanh điều hướng hệ thống theo immersive mode; vuốt mép để hiện tạm rồi Android tự ẩn. App áp dụng lại khi lấy lại focus sau dialog/chọn ảnh/quay về app. Giữ vùng an toàn camera/notch và chừa bàn phím khi soạn thư; thanh điều hướng của chính app vẫn giữ nguyên. Khai báo AndroidX Core 1.13.0 để nâng bản transitive cũ từ WebKit, cung cấp API immersive và IME tương thích Android 8+. Cần cài APK 0.1.1/versionCode 2 cùng chữ ký để nâng từ 0.1.0 và giữ dữ liệu; cập nhật OTA không thay được native.

Tham khảo API: https://developer.android.com/develop/ui/views/layout/immersive

Insets áp dụng vào FrameLayout chứa WebView để chiều cao viewport thực sự giảm khi bàn phím mở; không dùng padding trực tiếp trên WebView. Bundle baseline của APK mới là web3. APK 0.1.1 đã publish lên `/updates/letter-together-0.1.1.apk`; theo yêu cầu người dùng, link cũ `/updates/letter-together-0.1.0.apk` cũng được thay bằng cùng APK 0.1.1. File cũ đã sao lưu ngoài thư mục public updates; tên URL cũ không còn phản ánh phiên bản bên trong. Đã tải kiểm tra cả hai link khớp SHA256 bản local. Script publish vẫn bảo vệ file theo phiên bản; việc thay link cũ là thao tác riêng đã được người dùng yêu cầu.

Kiểm chứng 0.1.1: assembleRelease/lintVital và assembleDebug thành công; apksigner verify đạt, chứng chỉ khớp 0.1.0. Emulator API36.1 với điều hướng ba nút: hai system bars ẩn; vuốt mép hiện tạm rồi tự ẩn; Home/quay lại app áp dụng lại. Mở bàn phím trong composer làm viewport giảm từ 914 xuống 578 CSS px, vùng nhập co từ đáy 818 xuống 482px. Nháp cũ vẫn được khôi phục qua cài đè debug; không đăng ký/gửi thư test lên production. Hai test web bundle đạt. Chưa xác nhận trên điện thoại vật lý hoặc emulator Android 8–10.


Web4 đã phát hành: dropdown HTML font/cỡ/giấy và số liệu không có vạch giữa hai người gửi/nhận nhiều nhất. Emulator debug đã áp dụng OTA3→4 không cài lại APK, trial=false và nháp cũ còn; ảnh native `.artifacts/dropdown-actual.png`. Chính sách tự gửi chỉ cho admin do backend trả `canSelfSend`; cần mở lại app sau cập nhật để tải quyền hiện tại. APK0.1.1 đã phát hành vẫn baseline web3 và tự kiểm tra gói4.


Web5 đã phát hành: bỏ nút cập nhật trong hồ sơ; giữ kiểm tra tự động và dialog native. Màn viết và thống kê đóng bằng chuyển động giấy thẳng xuống720ms (×/Back), lưu nháp trước khi đóng. Emulator đã tự hiện dialog, cập nhật4→5 và trial=false; không cần APK mới. Thông tin về nút cập nhật ở các phần lịch sử phía trên mô tả bản cũ.


## Firebase — candidate APK0.1.2, code3

Đã chuẩn bị mã push, xin quyền, channel/icon, token và mở thư từ thông báo; xem [FIREBASE.md](FIREBASE.md) để lấy/đặt hai file cấu hình. Chưa có cấu hình nên candidate APK0.1.2 chỉ build nội bộ, chưa phát hành công khai; app đang dùng vẫn0.1.1. Sau khi cấu hình phải build/cài APK mới; OTA chỉ sửa icon/giao diện. Không bỏ native signing key/mã thiết bị hiện có. assembleRelease/lintVital, apksigner và assembleDebug đạt. Test instrumentation kiểm tra quyền và notification local trên emulator36.1 đạt, chưa test nhận FCM thật.

Test Android local (không tạo user/thư production): build assembleDebug và assembleDebugAndroidTest, cài cả hai; revoke POST_NOTIFICATIONS và clear-permission-flags user-set/user-fixed trước mỗi lần chạy; `adb shell am instrument -w com.lettertogether.app.debug.test/com.lettertogether.app.NotificationInstrumentation`. Runner chỉ có trong APK test, không đóng vào release. Full lintDebug hiện còn hai lỗi cũ về fallback Back và PropertyEscape local.properties; release lintVital đạt.


Ngày23/10/2026: candidate0.1.2 đã được thay bằng bản có cấu hình Firebase thật và phát hành; server→FCM→emulator release nhận notification nền đạt. Cả ba link APK0.1.0/0.1.1/0.1.2 phục vụ bản0.1.2 cùng chữ ký, kiểm tra hash đạt. Cần cài đè, giữ dữ liệu/mở app/cho phép thông báo. Không cần thêm cấu hình Firebase debug để phát hành release. Chưa kiểm tra điện thoại vật lý.


## Nhạc YouTube — APK0.1.3/code4

Đã phát hành baseline web11, OTA11 minNative4. Thêm frame/script/img host chính thức YouTube vào CSP, chỉ cho subframeHTTPS hai host YouTube, Referrer strict-origin-when-cross-origin. MediaPlaybackRequiresUserGesture=false để user bấm nghe thử qua iframeAPI; code không autoplay khi mở. onPause/visibilitychange pause, không chạy nền. Native bridge giữ origin/mainframe. Xem docs/YOUTUBE_MUSIC.md. Player native thực sự phát và dừng đúng6giây, kéo tay sheet đóng đạt; APK/alias0.1.0–0.1.2 tải cùng0.1.3/hash/chữ ký gốc. Chưa test máy vật lý.


APK0.1.4/code5/baseline12: không còn nút thông báo trong hồ sơ. PushNotifications.session hỏi một lần mỗi version khi quyền/consent chưa có, tiếp tục lấy token nếu đã cấp. Instrumentation -e autoPermissionTest true chứng minh nâng cấp tự hỏi kể cả asked cũ và không hỏi lặp khi từ chối. User đã nhận thông báo thật trên điện thoại qua một thư test được yêu cầu; cần phân biệt với việc UI/music mới chỉ thử trên emulator.

APK0.1.5/code6/baseline15 gỡ tích hợp YouTube khỏi native, thay icon nhạc bằng hẹn giờ trên web. OTA15 chạy từ native5; không có thay đổi native bắt buộc để dùng hẹn giờ. Lượt phát hành này chỉ build và xác nhận artifact/health; người dùng tự test theo quy tắc mới.

Đã phát hành APK0.1.8/code9/bundled web28, signed OTA28/minNative9; backend/web20261023T203815Z-649dd160b3aa health đúng release. Build assembleRelease đạt; apksigner cert SHA256 giữ0ce98d45954967094f9fb742671dbd3c9e52b7117c716b7ad271cfa79d8b3a2d. Chữ ký/checksum OTA, source HTML/online.js/updates.js/css trong OTA+APK khớp local; tải public link0.1.0 khớp APK mới. Alias0.1.0–0.1.8 đều bản mới; nội dung trước khi đổi alias được backup theo hash trong data/backups/apk-aliases/objects và manifest riêng. Dọn riêng venv generated194904/195423 để đủ quota, giữ source/current/dữ liệu. Không chạy feature test. APK cũ phải cài đè1lần vì native updater đã thay, các bảnweb sau dùng OTAminNative9.

Bản0.1.9/code10/bundled web29: đồng bộ tên người gửi và câu chữ thông báo foreground với FCM background. OTA29 yêu cầu minNative10; installer link cũ tiếp tục được cập nhật. Giữ luồng discovery-only/progress của0.1.8 và signing identity. Không test tính năng, người dùng tự test.

Đã phát hành APK0.1.9/code10/bundled web29, signed OTA29/minNative10; backend/web20261023T204634Z-2670c3626e1b health đúng release. Build/signature giữ certificate gốc, manifest/size/SHA256 và HTML/flight trong OTA+APK khớp local; public link0.1.0 khớpAPK mới. Alias0.1.0–0.1.9 đều0.1.9, alias cũ backup theo hash/manifest trong data/backups/apk-aliases. Không chạy feature test hoặc gửi thư test; người dùng tự test animation/notification.

Đã phát hành APK0.1.10/code11/bundled web31, OTA31/minNative11; backend/web20261028T055414Z-cdf8285403db health đúng release. Chữ ký APK giữcertificate gốc. Đã tải lại public manifest/full/cả3delta, xác minh chữ ký/checksum và ghép từngbase đều khớpfull+hash từngfile; APK/OTA sources khớp local, link0.1.0khớpAPK mới. Full4.289.904byte; delta từ30=2.214byte,29=52.581byte,28=54.862byte. Alias0.1.0–0.1.10 đềuAPK mới, nội dung cũ backup theohash/manifest như trước. Dọn riêng generatedvenv203815 để đủquota; source/current/dữ liệu giữ nguyên. Test updater được người dùng cho phép trong lượt này, không đổi quy tắc tựtest cho việc sau.


Phát hành web32 ngày 02/11/2026: thêm phong bì `rough` tên **trắng sần**, texture raster phủ toàn mặt trước/sau/nắp và ngòi bút ghim riêng; giấy viết `grid` tên **kẻ ô**, nền trắng, lưới đen 24px, giữ định dạng qua nháp/gửi/đọc/lật trang. API chấp nhận hai giá trị mới. Hộp thư chỉ hiện tối đa 7 chấm, không số X/Y; vuốt mạnh có quán tính và thời gian trượt theo vận tốc.

Đã triển khai backend/web `20261101T192048Z-e3696e47aaf8`, health khớp release và database được backup/giữ nguyên qua deploy. Đã publish signed OTA32/minNative11, APK giữ0.1.10/code11. Tải lại manifest/fullZIP/cả3delta từ31/30/29, xác minh chữ ký P-256, size/SHA256, hash từng file và ghép delta khớp toàn bộ fullZIP; HTML/online.js/texture và nguồn web online khớp local. Full6.816.604byte, delta từ31=2.578.695byte. Không chạy feature test/pytest/emulator/Playwright ở lượt phát hành; không tạo user hay gửi thư thử. Máy đang dùng0.1.10 cập nhật trong app, không cần APK mới.


Web33 ngày 02/11/2026: kẻ ô dùng bước bằng line-height và căn đường ngang theo baseline thực của font, không còn lưới24px cố định. Ô vuông đồng đều; greeting cùng nhịp với nội dung. ResizeObserver/font-loading/scroll/trang cập nhật pha nền, clone animation giữ biến CSS. Đã kiểm tra trình duyệt local theo quy tắc mới: Mali20/Patrick30, đọc thư, đổi giấy, viewport320px, chuyển trang thật với60dòng và bảo toàn nội dung; baseline greeting sai lệch0px, không lỗi JS. Lượt đầu thấy greeting lệch nên sửa nút tên, chạy lại nhóm liên quan; không chạy full suite/emulator. Ảnh/kết quả tại `.artifacts/grid-alignment/`.

Đã phát hành signed OTA33/minNative11, APK giữ0.1.10. Backend/web `20261102T073148Z-75ce0bf72955` health đúng release; tải lại manifest/full/cả3delta, xác minh chữ ký/checksum/hash từngfile và ghép delta khớp full, nguồn web khớp local. Delta32→33=52.705byte. Lần deploy đầu `20261102T072744Z-75ce0bf72955` hết quota trước switch, app cũ không ảnh hưởng; đã dọn riêng generatedvenv204634/042446 và venv cài dở072744, giữ source/current/data và môi trường rollback055414; deploy lại thành công có backupDB. Working guide đã đổi theo yêu cầu: luôn tự kiểm thử tối thiểu và tự phát hành sau khi đạt, không cần nhắc riêng.
