# Minh họa và chuyển động gửi thư

Ảnh: `prototype/assets/mailbox-handdrawn.png`, PNG1536×1024 RGBA, giữ nguyên alpha và ảnh gốc. Tạo bằng công cụ image_gen tích hợp, không dùng CLI/API key. Bản gốc nằm trong thư mục generated_images của Codex; bản project là file độc lập để đóng gói APK/OTA. Không vẽ lại bằng SVG/code. Phong bì đang bay clone từ phong bì người gửi đã chọn để giữ màu, font, tên và tiêu đề.

Nhịp: hạ/ép dấu0,43s rồi giữ1,5s; nhấc0,3s rồi giữ1s; xoay chính diện0,6s rồi giữ2s. LetterSendFlight thu0,65s, bay2vòng2,3s, đến khe0,7s, trượt vào0,42s, hòm nghiêng nhẹ0,3s rồi về hộp thư. Chỉ khởi chạy sau API nhận thư thành công. Gửi hẹn giờ vẫn dùng lời xác nhận hẹn giờ, không báo đã giao ngay. Reduced motion bỏ quỹ đạo bay; cancel dọn animation/layer. Người dùng tự test, không chạy kiểm thử tính năng trong lượt này.

## Prompt dùng với image_gen

```text
Use case: illustration-story. Asset type: transparent PNG illustration used in a gentle handwritten letter mobile app send animation. Draw ONE small charming standalone mailbox, front-facing with a very slight view of its right side, simple hand-drawn ink and lightly colored pencil / flat gouache on paper. The mailbox has a rounded dusty rose (#a96878) upper body and warm cream (#eee2d0) lower body, a clear dark horizontal mail slot centered on its front around 42 percent down the total illustration, a little closed front access door below, and a very short wooden post/base. Warm dark brown (#59463d) loose imperfect outlines with subtle natural variation, spare details, humble quiet cozy stationery aesthetic, not cute mascot, no eyes, no text, no letters, no logos, no envelope, no scenery, no ground or cast shadow. Center the entire mailbox on transparent background with generous transparent margins, no clipping. Mailbox occupies about 80 percent width and 80 percent height. The horizontal slot must be clean and visible because a separate animated envelope will slide into it. Flat 2D hand-drawn illustration, restrained simple shapes, matte muted colors, readable at 150px tall, no photorealism, no 3D render, no gradients, no shiny surfaces, no sparkles, no stickers outline.
```

Phát hành: web16(minNative5), APK0.1.6/code7/baseline16, release20261023T182804Z-f82e37c54d79. Build/chữ ký/health và checksum artifact đạt; các linkAPK0.1.0–0.1.6 cùng nội dung mới, alias cũ có backup riêng. PNG/JS/CSS đóng trong OTA khớp nguồn local. Không chạy test tính năng, không gửi thư thử.


## Chỉnh thân kéo dài24/10

Dùng image_gen edit từ ảnh gốc, kéo thân về phía sau và chuyển cột vào giữa thân. Bản hiện tại thay mailbox-handdrawn.png, PNG1536×1024RGBA, alpha giữ nguyên; ảnh gốc còn trong generated_images. Flight dùng tỷ lệ tự nhiên, khe ở(.244,.457) kích thước ảnh, entrywidth24% frame, rung quanh56%95%.

Prompt chỉnh hình:
```text
Edit this existing mailbox illustration. Preserve the same dusty rose upper body, cream lower body, brown pencil outlines, hand-colored texture, simple humble hand-drawn stationery style, the rounded front face with its existing dark horizontal slot, front door, and knob. Change only the mailbox DEPTH: extend the body BACKWARDS towards the upper right, adding 200 percent of its current front-to-back length so that the new depth is THREE TIMES its old depth. Make the right side panel and rounded roof visibly much longer in perspective. Do NOT stretch or widen the front face or turn it into a different mailbox. Reposition the single short wooden support post so it sits centrally beneath the complete elongated mailbox's center of mass (under the midpoint of its front-to-back body), not under the old front face. Keep the same viewing angle, increase the canvas width as needed so the extended back is fully visible. Entire object and post contained with transparent margins, genuine transparent background, no scenery, no words, no envelopes, no new ornaments, no shadows. One mailbox only, with one centered supporting wooden post. The horizontal front mail slot must remain clearly visible for an animated letter to enter.
```

Prompt làm sạch nền, dùng image_gen edit lần hai:
```text
Precise background removal edit. Keep the elongated hand-drawn pink-and-cream mailbox and its single central wooden post EXACTLY as shown: same geometry, framing, perspective, colors, front slot and door, pencil texture, exact object position. Remove ALL of the diffuse brown/gray glow, halo, fog, cast shadow, and backdrop surrounding the object. Every pixel outside the actual solid drawn outline of the mailbox and wooden post must be fully transparent alpha=0. No shadow, no ambient glow, no blurred border. Preserve the artwork inside the dark brown outlines and clean antialiased edges. Do not add, move, crop, resize, redraw, or alter the mailbox or post. Output an isolated transparent-background PNG cutout with the original canvas and object positioning.
```

Phát hành chỉnh hòm/tap: web17(minNative5), APK0.1.7/code8/baseline17, backend/web release20261023T183654Z-90dfe6fc4750 health đạt. Build/chữ ký/checksum artifact được xác nhận; linkAPK0.1.0–0.1.7 cùng bản0.1.7, alias có backup riêng. Không chạy kiểm thử tính năng theo yêu cầu người dùng.


## Thu ngắn phần sau theo yêu cầu24/10

Người dùng thấy bản kéo dài quá lớn và muốn giảm một nửa. Dùng image_gen edit từ bản17, giữ mặt trước/cửa/khe, rút phần chiều sâu về sau và đặt cột ở giữa thân mới. Thay ảnh project cùng đường dẫn; khe hiện tại(.409,.374), tâm rung50%95%. Không đổi kích thước hiển thị mặt trước hay các nhịp chuyển động. Chỉ phát hành OTA18/web, APK0.1.7 vẫn nhận cập nhật trong app; không cần build APK mới cho chỉnh ảnh này.

Prompt image_gen tích hợp:
```text
Edit this mailbox illustration: shorten ONLY its very long backward depth by HALF (50%). The long right-side panel and long rounded roof extension must now be half their current front-to-back length, making a compact, well-proportioned mailbox. Preserve the front face shape and dimensions, dark front mail slot, cream front door and knob, dusty rose and cream colors, brown hand-drawn pencil outlines and colored-pencil texture. Move the single short wooden post so it is centered under the newly shortened whole body (under the midpoint from front to back). Keep the same slight three-quarter viewing angle. Reframe to contain the whole shorter mailbox and its post with modest transparent margins. The front face must not be compressed or stretched. Isolated object on genuinely transparent background, no surrounding glow, backdrop, shadows, words or extra objects. One mailbox, one central post.
```

Đã phát hành bản thu ngắn: signed OTA18 minNative5; web/backend20261023T184927Z-657cf0d8144b health đúng release, PNG/JS/CSS trong gói khớp nguồn. APK giữ0.1.7 và tự nhận OTA18. Không chạy test tính năng.


## Snapshot reverse và đường bay cong — bản19

returnToEnvelopeGallery dùng freezeEnvelopeSnapshot: copy computed styles của phong bì/các con trước đổi bước, khóa size/layout, ẩn input+label, chỉ transform wrapper. Không di chuyển riêng chữ; subject editor tách khỏi flow để bố cục mặt phong bì không lệch do ô nhập. Không dùng screenshot thư viện hay chụp màn hình thiết bị.

Theo ảnh phác người dùng:3đường Bézier gồm cung xuống phải, ngoặt đầu phải và cung vòng xuống trái, sau đó tiếp cận khe. Mẫu điểm có offset theo độ dài; thư nghiêng nhẹ,3vệt SVG nâu mảnh theo hướng bay và biến mất khi vào hòm. Khung cảnh giữ750ms sau khi thư trượt vào, rung hòm300ms nằm trong khoảng giữ này. Dấu giữ1,5s và nhấc0,3s như cũ, ẩn ngay khi nhấc xong;1s chờ mặt sau vẫn nguyên trước khi xoay. Không tạo ảnhAI mới trong lượt này, giữ hòm bản18.

Phát hành snapshot/đường cong: signed OTA19 minNative5; backend/web20261023T190506Z-481ad5110011 health đúng release, manifest/ZIP hash/chữ ký và source HTML/JS/CSS khớp. APK vẫn0.1.7, không cần cài lại. Không chạy kiểm thử tính năng, người dùng tự test.


## Nhịp gọn và cung bay đơn — bản20

Giảm thời gian chờ mặt sau sau nhấc dấu từ1000ms còn500ms (tổng đóng/nhấc/chờ2730ms, giữ dấu1500ms không đổi); chính diện sau xoay giữ1500ms thay2000ms. Phụ thuộc API vẫn có thể thêm thời gian chờ mạng.

Bỏ hoàn toàn3vệt gió SVG và đường bay nhiều khúc. Thư thu nhỏ/nhấc650ms, bay theo một cung Bézier mềm1800ms với độ nghiêng nhẹ và về ngang ở khe, rồi trượt vào480ms. Hòm xuất hiện nhẹ từ dưới và rung nhỏ1độ khi nhận thư; giữ750ms sau khi vào như trước. Giữ ảnh hòm đã rút ngắn ở bản18. Không chạy test tính năng; người dùng tự test.

Phát hành bản20: signed OTA20/minNative5, backend/web20261023T191638Z-7366bba7b593 health đúng release; signature/size/SHA256 và HTML/flight JS/CSS trong gói khớp local. APK giữ0.1.7, cập nhật trong app; không chạy test tính năng.


Bản21: con dấu và bóng mờ dần trong300ms nhấc lên (1930–2230ms), bỏ keyframe trùng offset gây biến mất đột ngột. Thêm đúng2nét SVG mảnh theo tiếp tuyến phía sau thư, xuất hiện/ẩn mềm trong cung bay1800ms, tắt trước trượt vào khe. Giữ toàn bộ nhịp bản20. Người dùng tự test, không chạy test tính năng.

Đã phát hành OTA21/minNative5, backend/web20261023T192401Z-f036b0c44609; health/chữ ký/checksum/source gói khớp. APK giữ0.1.7. Không chạy test tính năng. Staging192302 thất bại khi tạo venv do thiếu quota, chưa switch; đã dọn riêng venv generated của174101/175949 và staging192302, giữ source, current và dữ liệu.


Bản27 — sửa hiểu nhầm yêu cầu chuyển động: bỏ hoàn toàn SVG/CSS/nét gió phía sau thư. Người dùng muốn thêm các nhịp di chuyển của chính bức thư. Sau nhấc/thu nhỏ650ms, thư bay3cung nối tiếp trong2900ms: lượn sang phải, vòng trở lại trái, rồi cong xuống khe hòm. Tiếp tuyến đứng tại các điểm nối để không gãy hướng; nghiêng theo hướng bay tối đa14độ và về ngang ở khe. Trượt vào480ms, giữ750ms, nhịp con dấu và giữ hai mặt không đổi. Không tạo ảnhAI hay chạy test tính năng; người dùng tự test animation.

Đã phát hành OTA27/minNative5; backend/web20261023T202334Z-ba7cbd38064d health đúng release, chữ ký/size/SHA256/HTML+flightJS/CSS trong gói khớp local. APK giữ0.1.7. Không chạy test tính năng. Dọn riêng venv generated192807/194112 để đủ quota, giữ source/current/dữ liệu.


Bản29 — lá rơi, lề tiêu đề, tên người gửi trong thông báo:

- LetterSendFlight thay3cung bay bằng5lượt chao trái/phải theo ảnh người dùng. Cosine điều khiển dịch ngang, smoothstep + nhịp võng điều khiển độ rơi, nghiêng và scaleY nhẹ theo nhịp; chậm ở mép đổi hướng, không dùng tốc độ theo khoảng cách nên tránh cảm giác bay đều. Drift3800ms sau thu nhỏ650ms; cuối tăng tốc theo cung Bézier rồi trượt vào khe liên tục trong650ms, vẫn giữ750ms khi đã vào. Không có vệt gió, không thêm ảnhAI. Đây là chuyển động thiết kế theo flutter, không nhận là mô phỏng khí động học đầy đủ.
- Tham khảo nhóm nghiên cứu Cornell về falling paper/seeds và flutter ngang đi kèm quay/nghiêng: https://dragonfly.tam.cornell.edu/falling_paper.html . Theo phác người dùng, giữ nhịp chao và không tumble/lộn toàn vòng.
- subject-editor absolute ở bước title đổi left0→8px để khớp padding-left8px của env-to, cùng lề với Gửi. Bước khác/snapshot reverse giữ nguyên.
- firebase_sender nhận optional db factory, truy vấn tên người gửi qua letters.sender khi phát push. FCM title: bạn có thư mới từ X; body: một lá thư mới đang chờ được mở từ hộp thư của bạn. Data thêm senderName, không đưa subject/body thư vào FCM. PushDispatcher/outbox giữ nguyên contract2args; fallback tên khi không có lookup là một người bạn.
- LetterMessagingService chuyển senderName cho PushNotifications.show mới; giữ overload2args. Foreground cùng câu chữ với backgroundFCM. Cần native0.1.9/code10 cho foreground mới; bundled web29 và OTA29 minNative10. Native updater0.1.8 sẽ đề nghị tải APK nếu cần nâng native.
- Không chạy feature test/pytest/emulator/Playwright, không gửi thư thử. Chỉ đọc code, build/ký và xác minh artifact/health khi phát hành.

Đã phát hành APK0.1.9/code10/bundled web29, signed OTA29/minNative10; backend/web20261023T204634Z-2670c3626e1b health đúng release. Build/signature giữ certificate gốc, manifest/size/SHA256 và HTML/flight trong OTA+APK khớp local; public link0.1.0 khớpAPK mới. Alias0.1.0–0.1.9 đều0.1.9, alias cũ backup theo hash/manifest trong data/backups/apk-aliases. Không chạy feature test hoặc gửi thư test; người dùng tự test animation/notification.
