# STLab03 — Kiểm thử đơn vị (Unit Testing) hệ thống EduParking

Dự án thực hành kiểm thử phần mềm tự động bằng **`pytest`** cho bài toán quản lý bãi giữ xe **EduParking** (`parking_app.py`), bao gồm:
* Thiết kế & thực thi **72 unit test cases** (`REQ-01` đến `REQ-12`).
* Kiểm tra **test isolation** thông qua `setup_method` / `teardown_method`.
* Áp dụng `@pytest.mark.parametrize` và 4 nhóm assertion (`==`, boolean, `pytest.approx`, `pytest.raises`).
* Phát hiện và sửa **4 lỗi cốt lõi** từ phiên bản `v1` lên `v2`.
* Đánh giá chất lượng bộ test bằng **Code Coverage** (`pytest-cov`) và **Mutation Testing**.

---

## 1. Cấu trúc thư mục

```text
.
├── parking_app.py              # Mã nguồn chính (phiên bản v2 đã sửa lỗi)
├── parking_app_v1.py           # Mã nguồn gốc chứa 4 lỗi (dùng để tái hiện defect)
├── test_function.py            # Unit test Phần A: REQ-01 -> REQ-05 (hàm thuần)
├── test_parking.py             # Unit test Phần B: REQ-06 -> REQ-12 (lớp ParkingLot có state)
├── demo_coverage.py            # Minh họa hiện tượng "coverage ảo"
├── mutation_test.py            # Script mutation testing đơn giản (đổi hằng số giá/hạn mức)
├── STLab03_Test_Data_EduParking.xlsx  # Bảng Test Data đầy đủ (TC-01 -> TC-72)
└── README.md
```

---

## 2. Yêu cầu môi trường & Cài đặt

* **Python:** `3.10+` (môi trường lab chạy trên `Python 3.13.18`)
* **Thư viện:** `pytest`, `pytest-cov`, `pandas` (chỉ cần khi xuất bảng kết quả mutation testing)

Cài đặt nhanh:
```bash
pip install pytest pytest-cov pandas
```

---

## 3. Hướng dẫn chạy kiểm thử

### 3.1. Chạy toàn bộ bộ test
```bash
pytest -v
```

### 3.2. Chạy riêng từng file hoặc từng class / requirement
```bash
# Chạy Phần A (REQ-01 -> REQ-05)
pytest -v test_function.py

# Chạy Phần B (REQ-06 -> REQ-12)
pytest -v test_parking.py

# Chạy một class cụ thể (ví dụ REQ-04)
pytest -v test_function.py::TestReq04CarFee

# Lọc test theo từ khóa (-k)
pytest -v -k "TestReq02ParkedHours and 60"
```

### 3.3. Đo độ bao phủ mã nguồn (Code Coverage)
```bash
pytest --cov=parking_app --cov-report=term-missing
```

### 3.4. Chạy Mutation Testing
Chạy script thay đổi các hằng số giá tiền / phụ thu / hạn mức nợ để kiểm tra khả năng phát hiện lỗi (kill mutant) của bộ test:
```bash
python mutation_test.py
```

---

## 4. Tóm tắt các lỗi phát hiện ở phiên bản v1

| Defect ID | Requirement | Module / Hàm | Mức độ | Tóm tắt lỗi | Trạng thái |
|---|---|---|---|---|---|
| **DEF-01** | REQ-02 | `parked_hours` | Medium | Mốc đúng 60 phút bị tính thành 2 giờ thay vì 1 giờ | Fixed (v2) |
| **DEF-02** | REQ-06 | `ParkingLot.can_enter` | High | Sai toán tử biên `<=` thay vì `<`, cho xe nợ đúng 100.000đ vào bãi | Fixed (v2) |
| **DEF-03** | REQ-09 | `ParkingLot.check_in` | High | Tăng `occupied` trước khi chặn lỗi `ALREADY_INSIDE` | Fixed (v2) |
| **DEF-04** | REQ-12 | `ParkingLot.check_out` | Critical | Cộng `revenue` trước khi tính phụ thu `LOST_TICKET` (50.000đ) | Fixed (v2) |

---

## 5. Các kỹ thuật chính áp dụng trong bài lab

* **Mô hình AAA (Arrange – Act – Assert):** Tách bạch rõ phần chuẩn bị dữ liệu, gọi hàm cần test và kiểm tra kết quả.
* **Test Isolation (`setup_method`):** `ParkingLotCase.setup_method()` được `pytest` tự động gọi trước **mỗi** test method để khởi tạo `self.lot = ParkingLot(capacity=3)` mới, ngăn state (xe trong bãi, nợ, doanh thu) rò rỉ giữa các test.
* **4 loại Assertion chuẩn:**
  * Equality (`==`): so sánh giá trị chính xác (phí gửi xe, số giờ).
  * Boolean (`is True` / `is False`): kiểm tra biển số hợp lệ, quyền vào bãi.
  * Approximate (`pytest.approx`): so sánh số thực tỷ lệ lấp đầy (`occupancy_rate`).
  * Exception (`pytest.raises(..., match=...)`): kiểm tra ngoại lệ và mã lỗi nghiệp vụ.
* **Parametrized Testing (`@pytest.mark.parametrize`):** Gom nhiều bộ dữ liệu positive / negative / edge vào cùng một method test để log `pytest -v` tách biệt rõ từng case.
