# FilmKeys

An offline Python tool for short-film teams who upload ordered reference images to video generators. Catch a swapped wrist, missing prop or mismatched prompt reference before a render. No account, API keys or third-party packages required.

## Quick start

Use Python 3.10 or later. Place two PNG images named portrait.png and room.png beside example.json, then run from this directory:

    python filmkeys.py example.json scene.zip

Upload the numbered images in order. MAPPING.txt lists the exact prompt tokens and filenames. Existing output files are never overwritten. Image bytes are preserved, including metadata. Review metadata before sharing.

## Adapt the example

- keys lists 1–10 distinct PNG, JPEG or WebP filenames in upload order. Use files beside the JSON. The tool checks common file signatures, not full image decoding.
- prompt must mention every token from @IMAGE_1 to the last image. Repeated references are fine.
- locks records the initial expected state. Each shot must list every tracked attribute in observed. Record these observations manually. The tool does not analyze pixels or interpret script text.
- changes updates expectations before checking that shot and persists until changed again. In the example the coat is removed in shot 02. Change the watch to left in observed to trigger a continuity error.

## Tiếng Việt

Đặt ảnh cùng thư mục với tệp JSON. Sửa danh sách keys theo thứ tự tải lên và nhập trạng thái thực tế vào observed. Chỉ dùng changes khi kịch bản cho phép thay đổi. Chạy lệnh trên để xuất ZIP. Nếu báo lỗi, kiểm tra mã cảnh và thuộc tính được nêu trong thông báo.

## Tests and contributions

Run the five tests with no external assets:

    python -B -m unittest -v

Bug reports and pull requests welcome. Include a minimal fictional manifest and expected behavior. Keep private footage, prompts and credentials out of reports. Suggested improvements include localized diagnostics and a visual manifest editor.

MIT license. Initial implementation developed with AI assistance.
