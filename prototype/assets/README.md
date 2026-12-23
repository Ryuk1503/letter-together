# Ảnh trang trí phong bì

`./sparrow.png`: ảnh raster RGBA nền trong suốt, 1536×1024, do built-in `image_gen` tạo, sau đó chỉnh giản lược bằng cùng công cụ; không dùng CLI/API hay vẽ chim bằng SVG/CSS/canvas. Giữ nguyên alpha của ảnh được tạo. Dùng ở góc phong bì `cream` (mẫu thứ hai), CSS chỉ đặt vị trí/kích thước ảnh. Các bản gốc do công cụ lưu trong thư mục generated_images của Codex; asset ứng dụng nằm trực tiếp trong thư mục này và dùng offline.

## Prompt tạo ban đầu

Use case: illustration-story. Asset type: one small raster illustration for the lower corner of a cream stationery envelope in a gentle letter-writing app. Primary request: a simple little Eurasian tree sparrow, full body in side profile facing left, perched on its own two tiny feet, folded wing and short pointed tail. Style: restrained hand-painted stationery illustration, a few clean warm sepia pencil contours and flat muted tan/brown/cream washes, delicate but readable when displayed at 75 pixels, soft matte print texture. Composition: one isolated bird, centered with a small transparent margin, nothing else. No branch, no flowers, no leaves, no props, no scenery, no text, no labels, no watermark, no badge or enclosing border, no shadow or background. Genuinely transparent alpha background; this must be an image asset, not a UI mockup.

## Prompt chỉnh thành ảnh cuối

Edit this sparrow into a MUCH SIMPLER tiny stationery illustration. Preserve the bird species, the left-facing side profile, full body with feet and tail, and warm brown/cream palette. Replace the many detailed feathers, realistic shading, fine hatching and photographic eye with about 6 flat muted color areas and just a few soft pencil contours. Tiny simple black dot eye, one plain wing shape, minimal feather detail, gentle flat storybook clipart at 70px. Remove ALL the blurry tan/brown glow, background haze and every shadow outside the actual bird silhouette. The alpha must be fully transparent outside the silhouette, with clean antialiased edges, no ground shadow, no colored glow. No branch, no leaves, no scenery, no text, no mockup. Center one single simple sparrow with modest transparent margins.

## Texture trắng sần

`rough-white-paper.png`: ảnh texture cotton trắng sần do built-in `image_gen` tạo ngày 02/11/2026, tham chiếu concept người dùng đã chọn. Không chứa chữ/viền/tem; CSS lặp ảnh phủ toàn bộ mặt trước, mặt sau và nắp mẫu `rough`, kể cả ngoài viền chữ nhật. Bản gốc giữ trong generated_images; bản dùng offline nằm tại đây. Ký hiệu ghim của mẫu là ngòi bút nét mảnh, đậm khi ghim.
