# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled` | `orders`: `list[tuple[str, str]]` — danh sách các cặp `(mã, trạng thái)` | `int` — số đơn đã hủy bị xóa; `orders` được sửa tại chỗ chỉ còn đơn chưa hủy theo đúng thứ tự | - Đơn hủy đứng liền nhau: xóa đủ không bỏ sót.<br>- Không có đơn hủy hoặc list rỗng: trả `0`, `orders` giữ nguyên.<br>- Toàn bộ đều hủy: trả `len(orders)`, `orders` thành `[]`.<br>- Tham chiếu list ban đầu (`is`) vẫn giữ nguyên. |
| `keep_last` | `orders`: `list` — danh sách đơn; `k`: `int` — số đơn mới nhất cần giữ | `int` — số đơn cũ đã bỏ; `orders` được sửa tại chỗ chỉ giữ `k` đơn cuối theo đúng thứ tự | - `k >= len(orders)`: trả `0`, `orders` giữ nguyên.<br>- `k <= 0` (bằng 0 hoặc âm): trả `len(orders)`, `orders` thành `[]`.<br>- Tham chiếu list ban đầu (`is`) vẫn giữ nguyên. |
| `cleanup_message` | `orders`: `list[tuple[str, str]]`, `k`: `int` | `str` — chuỗi `"Đã xóa <x> đơn hủy, bỏ <y> đơn cũ, còn <z> đơn."` sau khi sửa `orders` tại chỗ | - Phủ toàn bộ các bẫy của `remove_cancelled` và `keep_last`; với 200.000 đơn chạy trong dưới 1 giây. |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

Xét ví dụ 7 đơn:
`orders = [GF1(DONE), GF2(CANCELLED), GF3(cancelled), GF4(DONE), GF5(PENDING), GF6(Cancelled), GF7(DONE)]`

- **Vì sao bỏ sót đơn hủy đứng liền nhau:**
  - Khi duyệt bằng `for order in orders:` (iterator tăng chỉ số ẩn `i = 0, 1, 2, ...`):
    - `i = 0`: gặp `GF1` (DONE) → giữ.
    - `i = 1`: gặp `GF2` (CANCELLED) → gọi `orders.remove(...)` xóa phần tử ở vị trí 1. Toàn bộ phần sau bị dồn sang trái 1 ô: `GF3` tụt xuống vị trí `1`, `GF4` tụt xuống vị trí `2`, ...
    - Lượt lặp tiếp theo, iterator tăng lên `i = 2` → đọc `GF4`, **nhảy qua hẳn `GF3` đang nằm ở vị trí `1`**, khiến `GF3` bị bỏ sót!
- **Số tham chiếu phải dịch trên ví dụ (nếu dùng `remove`):**
  - Khi xóa `GF2` (vị trí 1 trong list dài 7): phải dịch **5** phần tử (`GF3..GF7`) sang trái.
  - Khi xóa `GF6` (sau khi dồn đang ở vị trí 4 trong list dài 6): phải dịch **1** phần tử (`GF7`).
  - Tổng cộng trên ví dụ nhỏ đã phải dịch **6** tham chiếu (và nếu không bỏ sót `GF3` thì phải dịch thêm **4** tham chiếu nữa, thành **10**).
  - Tổng quát với $n = 200.000$ đơn (trong đó $\approx n/3 \approx 66.667$ đơn hủy): mỗi lần `remove` vừa phải tìm tuyến tính từ đầu vừa dịch trung bình $O(n)$ phần tử → tổng số phép dịch cỡ $O(n^2)$ (hàng tỉ phép dịch), chắc chắn vượt xa giới hạn 1 giây.

## 3. Cách dọn một lượt; chạy tay ví dụ

- **Ý tưởng hai con trỏ tại chỗ (in-place compaction):**
  - Dùng hai chỉ số: `read_idx` (duyệt qua từng phần tử từ `0` đến `n - 1`) và `write_idx` (vị trí ghi đơn hợp lệ tiếp theo, khởi tạo `0`).
  - Ở mỗi bước: nếu `orders[read_idx]` **không** bị hủy thì ghi `orders[write_idx] = orders[read_idx]` và tăng `write_idx += 1`; nếu bị hủy thì bỏ qua (không tăng `write_idx`).
  - Sau vòng lặp: từ `0` đến `write_idx - 1` là toàn bộ đơn hợp lệ theo đúng thứ tự ban đầu. Phần thừa ở đuôi từ `write_idx` trở đi được cắt bỏ tại chỗ bằng `del orders[write_idx:]`. Số đơn đã xóa là `n - write_idx`.

| Bước | Chỉ số đọc (`read_idx`) | Chỉ số ghi (`write_idx`) | List (`orders`) |
|---|---|---|---|
| Khởi tạo | - | 0 | `[GF1, GF2(H), GF3(H), GF4, GF5, GF6(H), GF7]` |
| 1 | 0 (`GF1` - giữ) | 0 → 1 | `[GF1, GF2(H), GF3(H), GF4, GF5, GF6(H), GF7]` |
| 2 | 1 (`GF2` - hủy) | 1 | `[GF1, GF2(H), GF3(H), GF4, GF5, GF6(H), GF7]` |
| 3 | 2 (`GF3` - hủy) | 1 | `[GF1, GF2(H), GF3(H), GF4, GF5, GF6(H), GF7]` |
| 4 | 3 (`GF4` - giữ) | 1 → 2 | `[GF1, GF4, GF3(H), GF4, GF5, GF6(H), GF7]` |
| 5 | 4 (`GF5` - giữ) | 2 → 3 | `[GF1, GF4, GF5, GF4, GF5, GF6(H), GF7]` |
| 6 | 5 (`GF6` - hủy) | 3 | `[GF1, GF4, GF5, GF4, GF5, GF6(H), GF7]` |
| 7 | 6 (`GF7` - giữ) | 3 → 4 | `[GF1, GF4, GF5, GF7, GF5, GF6(H), GF7]` |
| Cắt đuôi | `del orders[4:]` | 4 | `[GF1, GF4, GF5, GF7]` (đã xóa `7 - 4 = 3`) |

- **Về đề xuất `orders = [o for o in orders if not is_cancelled(o[1])]`:**
  - **Không** đáp ứng yêu cầu sửa tại chỗ. Phép gán `orders = ...` chỉ làm biến cục bộ `orders` trong hàm trỏ sang một **list mới** trong bộ nhớ, còn list gốc bên ngoài (biến `same` hoặc tham chiếu của màn hình và bộ đếm doanh thu) **không hề thay đổi**.
  - Kiểm chứng: đặt `same = orders`, sau khi gọi hàm sẽ thấy `same is orders` vẫn là `True` ở ngoài nhưng nội dung `same` vẫn còn nguyên các đơn hủy (nếu hàm trả về list mới thì `new_orders is same` là `False`).
- **Chi phí lệnh cắt đuôi `del orders[write_idx:]`:**
  - Vì cắt ở cuối list nên Python **không phải dịch bất kỳ phần tử nào**; chỉ cần giảm `Py_DECREF` (giải phóng tham chiếu) cho `r = n - write_idx` phần tử thừa ở cuối và cập nhật lại kích thước list → tốn $O(r) \le O(n)$ thao tác.
  - Do vòng lặp trước đó đã tốn $O(n)$ nên tổng chi phí là $O(n) + O(r) = O(n)$, **không làm thay đổi Big-O** của cả hàm.

## 4. keep_last có ghi đè không

- Khi $0 < k < n$, đặt `drop_count = n - k > 0`.
- `keep_last` dời `k` đơn cuối lên đầu bằng vòng lặp `i` tăng dần từ `0` đến `k - 1`:
  `orders[i] = orders[drop_count + i]`
- **Không bao giờ ghi đè lên đơn chưa kịp dời**, vì:
  - Với mọi `i`, vị trí ghi `i` luôn **nhỏ hơn hẳn** vị trí đọc `drop_count + i` (do `drop_count > 0`).
  - Tại thời điểm ghi vào ô `i`, nếu ô `i` thuộc vùng `k` đơn cuối cần dời (tức `i >= drop_count`), thì giá trị cũ tại ô `i` đã được đọc và dời sang ô `i - drop_count` ở một bước trước đó rồi.
- Cuối cùng `del orders[k:]` cắt bỏ `drop_count` ô thừa ở đuôi.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `remove_cancelled` trên 7 đơn mẫu (có `GF2`, `GF3` hủy liền nhau) | Trả `3`; list còn `[GF1, GF4, GF5, GF7]` | Trả `3`; list còn `[('GF1', 'DONE'), ('GF4', 'DONE'), ('GF5', 'PENDING'), ('GF7', 'DONE')]` |
| `remove_cancelled` trên `[("A", "DONE")]` (không có đơn hủy) | Trả `0`; list giữ nguyên `[("A", "DONE")]` | Trả `0`; list giữ nguyên `[("A", "DONE")]` |
| `remove_cancelled` trên `[("A", "CANCELLED"), ("B", "cancelled")]` (toàn bộ hủy) | Trả `2`; list thành `[]` | Trả `2`; list thành `[]` |
| `keep_last([1, 2, 3], 5)` và `keep_last([1, 2, 3], 3)` (`k >= n`) | Trả `0`; list giữ nguyên `[1, 2, 3]` | Trả `0`; list giữ nguyên `[1, 2, 3]` |
| `keep_last([1, 2], 0)` và `keep_last([1, 2], -4)` (`k <= 0`) | Trả `2`; list thành `[]` | Trả `2`; list thành `[]` |
| `same = o; remove_cancelled(o); keep_last(o, 2)` (kiểm tra sửa tại chỗ) | `same is o` là `True`; còn `[GF5, GF7]` | `same is o` là `True`; còn `['GF5', 'GF7']` |
| `cleanup_message(big, 1000)` với `200.000` đơn (1/3 hủy) | `"Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."`, đơn đầu `GF198500`, xong `< 1s` | `"Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn."`, đơn đầu `GF198500`, xong `< 1s` |

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ (duyệt + `remove`) | $O(n^2)$ | $O(1)$ |
| `remove_cancelled` | $O(n)$ | $O(1)$ |
| `keep_last` | $O(n)$ (dời $k$ phần tử + cắt $n - k$ phần tử ở cuối) | $O(1)$ |
