# THE LAST ROOM

> **THE LAST ROOM** là dự án game giải đố thoát hiểm trong môi trường thực tế ảo (VR), phát triển bằng Unity 6 và C#. Người chơi khám phá các căn phòng, tìm kiếm manh mối, thu thập vật phẩm và giải câu đố để tìm lối thoát cuối cùng.

**Thể loại:** VR Escape Room  
**Chế độ:** Single-player  
**Engine:** Unity 6  
**Ngôn ngữ:** C#  
**Nền tảng:** VR (đang xác định)

---

## Giới thiệu

Người chơi tỉnh dậy trong một căn phòng bí ẩn và phải tìm cách thoát ra bằng cách quan sát môi trường, tương tác với đồ vật và kết nối các manh mối.

Mỗi căn phòng có chủ đề, thử thách và vật phẩm riêng. Giải được câu đố sẽ mở ra khu vực tiếp theo, từng bước hé lộ bí mật của **THE LAST ROOM**.

## Tính năng dự kiến

- [ ] Khám phá môi trường 3D trong VR.
- [ ] Tương tác với đồ vật bằng bộ điều khiển VR.
- [ ] Nhặt, giữ và sử dụng vật phẩm.
- [ ] Hệ thống câu đố.
- [ ] Cơ chế khóa, chìa khóa và cửa.
- [ ] Hệ thống gợi ý.
- [ ] Giao diện VR.
- [ ] Âm thanh môi trường và hiệu ứng tương tác.
- [ ] Lưu và tải tiến trình.

> Đây là các mục tiêu thiết kế, chưa phải danh sách tính năng đã hoàn thành.

## Các khu vực

| Khu vực | Nội dung |
|---|---|
| Starting Room | Giới thiệu di chuyển và tương tác |
| Laboratory | Câu đố liên quan đến thiết bị và thí nghiệm |
| Security Room | Tìm manh mối, giải mã và mở khóa hệ thống an ninh |
| Secret Vault / Final Exit | Thử thách cuối và lối thoát |

## Công nghệ

| Công nghệ | Mục đích |
|---|---|
| Unity 6 | Game engine |
| C# | Lập trình gameplay |
| OpenXR | Hỗ trợ VR dự kiến |
| XR Interaction Toolkit | Tương tác VR dự kiến |
| Input System | Quản lý đầu vào dự kiến |

Các package và cấu hình sẽ được xác minh trong Unity project trước khi triển khai. Thiết bị VR mục tiêu hiện chưa được xác định.

## Cấu trúc dự án

```text
THE-LAST-ROOM/
├── README.md
├── Instructions.md
├── Memory.md
├── Docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── GAME_DESIGN.md
│   ├── ARCHITECTURE.md
│   ├── MODULE_ROADMAP.md
│   ├── TESTING.md
│   └── BUILD_GUIDE.md
├── Assets/
├── Packages/
└── ProjectSettings/
```

## Cài đặt

### Yêu cầu

- Unity Hub.
- Unity Editor 6.
- Git.
- Thiết bị VR và runtime tương thích nếu muốn chạy thử VR.

### Các bước

1. Clone repository:

   ```bash
   git clone <REPOSITORY_URL>
   ```

2. Mở Unity Hub.
3. Chọn **Add** và trỏ đến thư mục `THE-LAST-ROOM`.
4. Mở project bằng phiên bản Unity phù hợp.
5. Chờ Unity import assets.
6. Kiểm tra package trong Package Manager.
7. Cấu hình OpenXR và thiết bị VR sau khi xác định nền tảng mục tiêu.

## Lộ trình phát triển

1. Khảo sát project và xác minh cấu hình Unity.
2. Thiết lập nền tảng VR và scene cơ bản.
3. Xây dựng hệ thống di chuyển và tương tác.
4. Xây dựng hệ thống vật phẩm và câu đố.
5. Xây dựng cửa, khóa và tiến trình màn chơi.
6. Bổ sung UI, âm thanh và hệ thống gợi ý.
7. Kiểm thử, tối ưu và chuẩn bị bản build.


## Giấy phép

Giấy phép sử dụng và phân phối dự án chưa được lựa chọn. Cần xác nhận giấy phép trước khi công khai cho phép người khác sử dụng hoặc phân phối mã nguồn.

---

<p align="center">
  <strong>THE LAST ROOM</strong><br/>
  <em>Explore. Solve. Escape.</em>
</p>
