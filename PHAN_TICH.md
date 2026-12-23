# Phân tích và thiết kế: lịch giao đơn Long Châu

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem đơn của hai kho** | Lựa chọn menu `'1'` (`str`) | In `Kho A (Quận 1):` kèm danh sách đơn và `Kho B (Thủ Đức):` kèm danh sách đơn dạng `<stt>. <giờ> \| <mã>`. | Danh sách hai kho giữ nguyên thứ tự gốc. |
| **2. Thêm đơn vào một kho** (`add_order`, `check_code`, `check_time`) | `Kho (A/B): str`, `code: str` (`LC` + 4 chữ số), `time_text: str` (`HH:MM` từ `06:00`–`22:00`) | Chuẩn hóa mã in hoa, nối vào cuối kho đã chọn, in `Đã thêm <MÃ> vào kho <A/B>`. | **Bẫy 4 (giữ kho đã xếp & chống trùng):**<br>- Kho khác `A`/`B`: `Lỗi: Kho phải là A hoặc B`<br>- Mã sai dạng (`LC101`, `LX1010`, `LC10a0`): `Lỗi: Mã đơn phải có dạng LC và 4 chữ số`<br>- Mã đã tồn tại ở **bất kỳ kho nào** (`lc1002`, `LC1004`): `Lỗi: Mã đơn đã có: <MÃ>`<br>- Giờ ngoài `[06:00, 22:00]`: `Lỗi: Giờ giao phải có dạng HH:MM từ 06:00 đến 22:00`<br>- Giờ mới sớm hơn đơn cuối của kho đó: `Lỗi: Giờ giao không được sớm hơn đơn cuối của kho (<giờ>)` |
| **3. Xem lịch giao chung** (`merge_orders`) | Lựa chọn menu `'3'` (`str`) | In danh sách đã trộn `<stt>. <giờ> \| <mã>`, cuối cùng in `Tổng <n> đơn, <c> phép so sánh`. | **Bẫy 1 (cùng giờ):** `LC1003` (kho A) luôn đứng trước `LC1004` (kho B) cùng `09:30`.<br>**Bẫy 2 (một kho rỗng):** Trả list mới đúng bằng kho kia, `0` phép so sánh; cả hai rỗng trả `([], 0)`.<br>**Bẫy 3 (không sửa kho):** `store_a`, `store_b` giữ nguyên; kết quả là list mới (`out is not store_b`).<br>**Bẫy 5 (ngày cao điểm):** Trộn 200.000 đơn (100.000/kho) < 2 giây; không dùng `sort()`, `sorted()`. |
| **4. Xem k đơn sớm nhất** (`earliest`) | `k_text: str` (số nguyên `1..n`, với `n = len(store_a) + len(store_b)`) | In `k` dòng đầu tiên của lịch giao chung. | `k` ngoài `1..n` (`0`, `8`, `-1`, `x`, `""`): `Lỗi: Số đơn phải từ 1 đến <n>`. |
| **5. Thoát / Menu sai** | `'5'` hoặc ký tự ngoài `'1'..'5'` (`str`) | Nhập `'5'` in `Đang có <n> đơn. Tạm biệt!` và thoát vòng lặp. | Nhập sai menu (ví dụ `'7'`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
B1. Khởi tạo hai kho mẫu: store_a, store_b = make_sources().
B2. Lặp vô hạn (while True):
    B2.1. In menu chính (show_menu): 1..5.
    B2.2. Đọc lựa chọn choice = input("Chọn chức năng (1-5): ").strip().
    B2.3. Rẽ nhánh theo choice:
          - "1": In "Kho A (Quận 1):", show_rows(store_a), "Kho B (Thủ Đức):", show_rows(store_b).
          - "2": Đọc store_key = input("Kho (A/B): ").strip().upper().
                 Nếu store_key không thuộc {"A", "B"} -> in "Lỗi: Kho phải là A hoặc B" và quay lại B2.
                 Đọc Mã đơn, Giờ giao (HH:MM), gọi add_order(...) trong try/except ValueError:
                 + Hợp lệ -> in "Đã thêm <mã> vào kho <A/B>".
                 + Lỗi -> in "Lỗi: <thông báo>".
          - "3": Gọi merged_rows, comparisons = merge_orders(store_a, store_b).
                 Gọi show_rows(merged_rows) và in "Tổng <len> đơn, <comparisons> phép so sánh".
          - "4": Đọc k_in = input("Số đơn cần xem: ").
                 Gọi top_rows = earliest(store_a, store_b, k_in) trong try/except ValueError:
                 + Hợp lệ -> show_rows(top_rows).
                 + Lỗi -> in "Lỗi: <thông báo>".
          - "5": In "Đang có <len(store_a)+len(store_b)> đơn. Tạm biệt!" và break.
          - Khác: In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
```

## 3. Phép trộn: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_orders(store_a, store_b)` từng bước
- **B1.** Khởi tạo `merged = []`, hai chỉ số `idx_a = 0`, `idx_b = 0`, bộ đếm `comparisons = 0`, cùng `len_a = len(store_a)`, `len_b = len(store_b)`.
- **B2.** Trong khi `idx_a < len_a` và `idx_b < len_b`:
  - **B2.1.** Tăng `comparisons += 1`.
  - **B2.2.** Nếu `store_a[idx_a][0] <= store_b[idx_b][0]`: thêm `store_a[idx_a]` vào `merged`, tăng `idx_a += 1`.
  - **B2.3.** Ngược lại: thêm `store_b[idx_b]` vào `merged`, tăng `idx_b += 1`.
- **B3.** Nếu `idx_a < len_a`: nối phần còn lại `store_a[idx_a:]` vào `merged` (không tính thêm phép so sánh).
- **B4.** Nếu `idx_b < len_b`: nối phần còn lại `store_b[idx_b:]` vào `merged` (không tính thêm phép so sánh).
- **B5.** Trả về `(merged, comparisons)`.

### Lưu đồ (Flowchart)
```text
[Bắt đầu: merge_orders(store_a, store_b)]
                   |
                   v
[merged = [], idx_a = 0, idx_b = 0, comparisons = 0]
                   |
                   v
+---> <idx_a < len_a AND idx_b < len_b ?> --(Không)--+
|                  |                                 |
|                (Có)                                |
|                  v                                 |
|        [comparisons += 1]                          |
|                  |                                 |
|  <store_a[idx_a][0] <= store_b[idx_b][0] ?>        |
|        |                   |                       |
|      (Đúng)              (Sai)                     |
|        v                   v                       |
| [merged.append(A[idx_a]); [merged.append(B[idx_b]);|
|  idx_a += 1]               idx_b += 1]             |
|        |                   |                       |
|        +-------->+---------+                       |
+------------------+                                 |
                                                     v
                     [Nối phần dư của store_a hoặc store_b vào merged]
                                                     |
                                                     v
                                  [Trả về (merged, comparisons)]
                                                     |
                                                     v
                                                [Kết thúc]
```

### Chạy tay trên dữ liệu mẫu `make_sources()`
- `store_a`: `[("08:00", "LC1001"), ("09:30", "LC1003"), ("11:15", "LC1006")]`
- `store_b`: `[("07:45", "LC1002"), ("09:30", "LC1004"), ("10:00", "LC1005"), ("13:20", "LC1007")]`

| Bước | `idx_a` | `idx_b` | Phép so sánh | Đơn được lấy vào `merged` | Số phép so sánh |
|---|---|---|---|---|---|
| 1 | `0` | `0` | `"08:00" <= "07:45"` (Sai) | `("07:45", "LC1002")` (kho B) | `1` |
| 2 | `0` | `1` | `"08:00" <= "09:30"` (Đúng) | `("08:00", "LC1001")` (kho A) | `2` |
| 3 | `1` | `1` | `"09:30" <= "09:30"` (Đúng) | `("09:30", "LC1003")` (kho A) | `3` |
| 4 | `2` | `1` | `"11:15" <= "09:30"` (Sai) | `("09:30", "LC1004")` (kho B) | `4` |
| 5 | `2` | `2` | `"11:15" <= "10:00"` (Sai) | `("10:00", "LC1005")` (kho B) | `5` |
| 6 | `2` | `3` | `"11:15" <= "13:20"` (Đúng) | `("11:15", "LC1006")` (kho A) | `6` |
| Nối đuôi | `3` | `3` | Vòng `while` dừng (`idx_a == 3`) | Nối `("13:20", "LC1007")` (kho B) | `6` *(không cộng thêm)* |

**Kết quả:** `7` đơn theo thứ tự `LC1002, LC1001, LC1003, LC1004, LC1005, LC1006, LC1007`, tổng cộng **6 phép so sánh**.

## 4. Số phép so sánh và Big-O

Với kho A có $n$ đơn và kho B có $m$ đơn (cả hai đều khác rỗng):
- **Số phép so sánh ít nhất:** **$\min(n, m)$**
  - Xảy ra khi toàn bộ đơn của kho ngắn hơn đều sớm hơn đơn đầu tiên của kho kia (ví dụ kho A từ `06:00`–`08:00`, kho B từ `09:00`–`12:00`). Khi đó chỉ cần so với phần tử đầu kho kia đúng $\min(n, m)$ lần là một kho hết sạch, phần còn lại được nối thẳng vào đuôi.
  - *(Nếu một trong hai kho rỗng: $0$ phép so sánh.)*
- **Số phép so sánh nhiều nhất:** **$n + m - 1$**
  - Xảy ra khi hai danh sách đan xen nhau đến tận phần tử cuối cùng (hai đơn cuối cùng của hai kho vẫn phải so sánh với nhau rồi chỉ còn đúng 1 đơn nối đuôi).
- **Big-O của phép trộn `merge_orders`:**
  - Thời gian: **$O(n + m)$** (mỗi phần tử chỉ được xét và đưa vào `merged` đúng 1 lần).
  - Bộ nhớ phụ: **$O(n + m)$** để tạo list `merged` mới, giữ nguyên `store_a` và `store_b`.

## 5. Vì sao dùng <=

- Ở bước 3 khi `idx_a = 1` (`"09:30"`, `LC1003` ở kho A) và `idx_b = 1` (`"09:30"`, `LC1004` ở kho B), hai đơn có **cùng giờ giao**.
- Dùng toán tử **`<=`** (`"09:30" <= "09:30"` → `True`) khiến nhánh `store_a` được chọn trước, bảo đảm `LC1003` (kho A) luôn đứng trước `LC1004` (kho B) theo đúng quy định nghiệp vụ (tính ổn định).
- Nếu dùng **`<`** (`"09:30" < "09:30"` → `False`), thuật toán sẽ rẽ sang nhánh `store_b` và đẩy `LC1004` (kho B) lên trước `LC1003` (kho A), làm sai yêu cầu.
