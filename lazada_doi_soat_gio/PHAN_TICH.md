# PHÂN TÍCH VÀ THIẾT KẾ — ĐỐI SOÁT GIỎ HÀNG ỨNG DỤNG VÀ WEB (LAZADA)

## 1. Bối cảnh & Yêu cầu
Hệ thống giỏ hàng Lazada lưu riêng giỏ ứng dụng (`cart_a`) và giỏ web (`cart_b`), mỗi giỏ là một `list` mã món (ví dụ `"SKU101"`), một món mua nhiều cái thì mã xuất hiện tương ứng nhiều lần. Hai giỏ khớp khi có **đúng các mã món với đúng số lần xuất hiện**, không xét thứ tự.

Trước giờ mở sale lớn, hệ thống cần đối soát hàng triệu cặp giỏ; giỏ khách sỉ có tới vài nghìn món và **phần lớn gần như đã xếp theo mã** do hệ thống kho gom hàng theo mã SKU. Giải pháp phải chỉ dùng kiến thức đến buổi hiện tại (**không dùng `sort()`, `sorted()`, `set`, `dict`, `count()`, `collections`**) và **không sửa đổi** hai giỏ gốc.

---

## 2. Phân tích Input / Output của ba hàm

| Hàm | Kiểu dữ liệu Input | Kiểu & Giá trị Output (Thường) | Các bẫy dữ liệu | Output khi gặp bẫy |
|---|---|---|---|---|
| **`same_items_v1(cart_a, cart_b)`** | `cart_a: list[str]`, `cart_b: list[str]` | `bool` (`True` nếu hai giỏ khớp từng món và số lần, `False` nếu lệch). | - **Bẫy 1 (khác thứ tự):** `["SKU203", "SKU101"]` vs `["SKU101", "SKU203"]`<br>- **Bẫy 2 (cùng mã, khác số lần):** `["A", "A", "B"]` vs `["A", "B", "B"]`<br>- **Bẫy 3 (rỗng / khác độ dài):** `[], []` hoặc `5` món vs `4` món<br>- **Bẫy 4 (không sửa giỏ gốc)**<br>- **Bẫy 5 (3.000 món gần xếp × 20 lần)** | - Bẫy 1: `True`<br>- Bẫy 2: `False` (mỗi lần ghép đánh dấu 1 vị trí nên `"A"` thứ hai không tìm thấy vị trí chưa đánh dấu)<br>- Bẫy 3: `True` cho `[], []`; `False` ngay ở bước kiểm tra độ dài nếu khác kích thước<br>- Bẫy 4: `cart_a`, `cart_b` giữ nguyên thứ tự gốc<br>- Bẫy 5: Trả `True` đúng nhưng tốn `~6,57 giây` (không đạt ngưỡng 1 giây) |
| **`same_items_v2(cart_a, cart_b)`** | `cart_a: list[str]`, `cart_b: list[str]` | `bool` (luôn cho cùng kết quả với `same_items_v1` trên mọi đầu vào). | Như trên (Bẫy 1–5). | - Bẫy 1: `True`<br>- Bẫy 2: `False` (`["A", "A", "B"]` lệch `["A", "B", "B"]` ngay tại chỉ số `1`)<br>- Bẫy 3: `True` cho `[], []`; `False` ngay nếu khác độ dài<br>- Bẫy 4: Chỉ xếp trên hai bản chép `copy_a`, `copy_b`, giữ nguyên giỏ gốc<br>- Bẫy 5: Trả `True` và hoàn tất 20 lần trong `~0,033 giây` (đạt ngưỡng `< 1 giây`) |
| **`compare_carts(cart_a, cart_b)`** | `cart_a: list[str]`, `cart_b: list[str]` | `str`:<br>- Khớp `k` món → `"Khớp <k> món"`<br>- Cùng số món nhưng lệch → `"Lệch món: cần đồng bộ lại"`<br>- Khác số món → `"Lệch số món: ứng dụng <a>, web <b>"` | - **Bẫy 1:** Khớp 5 món khác thứ tự<br>- **Bẫy 2:** `["A", "A", "B"]` vs `["A", "B", "B"]`<br>- **Bẫy 3:** `[], []` và `5` món vs `4` món<br>- **Bẫy 4:** Giữ nguyên giỏ gốc<br>- **Bẫy 5:** 3.000 món gần xếp × 20 lần | - Bẫy 1: `"Khớp 5 món"`<br>- Bẫy 2: `"Lệch món: cần đồng bộ lại"`<br>- Bẫy 3: `"Khớp 0 món"` và `"Lệch số món: ứng dụng 5, web 4"`<br>- Bẫy 4: Giỏ gốc không đổi<br>- Bẫy 5: Dùng `same_items_v2`, xong 20 lần trong **`0,0326 giây`** (`< 1 giây`) |

---

## 3. Đề xuất hai giải pháp

### 3.1. Giải pháp 1 — `same_items_v1`: Đánh dấu ghép cặp trực tiếp (Match & Mark)

**Ý tưởng:**
Nếu hai giỏ khác độ dài thì kết luận `False` ngay. Ngược lại, tạo một bản chép `remaining = list(cart_b)` để không sửa giỏ gốc; với mỗi món `item` trong `cart_a`, duyệt tuyến tính `remaining` tìm đúng một phần tử bằng `item` rồi đánh dấu vị trí đó bằng một đối tượng đánh dấu duy nhất `_MARKED` (không trùng với bất kỳ mã SKU nào). Nếu có món nào duyệt hết `remaining` mà không tìm được cặp thì trả về `False`; ghép xong toàn bộ `cart_a` thì trả về `True`.

**Minh họa trên ví dụ dòng 1 kịch bản:**
- `cart_a = ['SKU203', 'SKU101', 'SKU101', 'SKU450', 'SKU377']`
- `cart_b = ['SKU101', 'SKU450', 'SKU203', 'SKU377', 'SKU101']`
- Tạo `remaining = ['SKU101', 'SKU450', 'SKU203', 'SKU377', 'SKU101']` (ký hiệu `X` thay cho `_MARKED`):
  1. Xét `'SKU203'` → khớp tại `j = 2` → `remaining = ['SKU101', 'SKU450', X, 'SKU377', 'SKU101']`
  2. Xét `'SKU101'` → khớp tại `j = 0` → `remaining = [X, 'SKU450', X, 'SKU377', 'SKU101']`
  3. Xét `'SKU101'` → khớp tại `j = 4` → `remaining = [X, 'SKU450', X, 'SKU377', X]`
  4. Xét `'SKU450'` → khớp tại `j = 1` → `remaining = [X, X, X, 'SKU377', X]`
  5. Xét `'SKU377'` → khớp tại `j = 3` → `remaining = [X, X, X, X, X]`
- Toàn bộ 5 món đều ghép được cặp → trả về `True` (tổng 15 phép so sánh).

**Giải thuật từng bước:**
- **B1:** Nếu `len(cart_a) != len(cart_b)` → trả về `False`.
- **B2:** Tạo bản chép `remaining = list(cart_b)`, đặt `n = len(remaining)`.
- **B3:** Duyệt từng `item` trong `cart_a`:
  - **B3.1:** Đặt `matched = False`.
  - **B3.2:** Với `j` từ `0` đến `n - 1`: nếu `remaining[j] == item` thì gán `remaining[j] = _MARKED`, đặt `matched = True`, thoát vòng trong (`break`).
  - **B3.3:** Nếu `not matched` → trả về `False`.
- **B4:** Kết thúc vòng lặp ngoài → trả về `True`.

**Lưu đồ Giải pháp 1 (`same_items_v1`):**
```text
          +-----------------------------+
          |   Bắt đầu (cart_a, cart_b)  |
          +--------------+--------------+
                         |
                         v
          +--------------+--------------+   Đúng
          | len(cart_a) != len(cart_b)? +---------> [ Trả về False ]
          +--------------+--------------+
                         | Sai
                         v
          +-----------------------------+
          |  remaining = list(cart_b)   |
          +--------------+--------------+
                         |
                         v
          +-----------------------------+   Hết
     +--->|  Còn item trong cart_a?     +---------> [ Trả về True ]
     |    +--------------+--------------+
     |                   | Còn
     |                   v
     |    +-----------------------------+
     |    | Duyệt j = 0..n-1 tìm        |
     |    | remaining[j] == item        |
     |    +--------------+--------------+
     |                   |
     |                   v
     |    +--------------+--------------+   Sai
     |    |      Tìm thấy cặp?          +---------> [ Trả về False ]
     |    +--------------+--------------+
     |                   | Đúng
     |                   v
     |    +-----------------------------+
     +----+   remaining[j] = _MARKED    |
          +-----------------------------+
```

---

### 3.2. Giải pháp 2 — `same_items_v2`: Sắp xếp chèn hai bản chép rồi so sánh từng vị trí

**Ý tưởng:**
Nếu hai giỏ khác độ dài thì trả về `False` ngay. Ngược lại, sao chép sang hai list độc lập `copy_a = list(cart_a)` và `copy_b = list(cart_b)`, sắp xếp tăng dần cả hai bằng **Insertion sort** (tận dụng đặc thù giỏ sỉ gần xếp theo mã để đạt $O(n)$), rồi duyệt chỉ số `i` từ `0` đến `n - 1` đối chiếu `copy_a[i] != copy_b[i]`. Hai giỏ khớp khi và chỉ khi mọi vị trí sau khi sắp xếp đều trùng nhau.

**Minh họa trên ví dụ dòng 1 kịch bản:**
- `cart_a = ['SKU203', 'SKU101', 'SKU101', 'SKU450', 'SKU377']`
- `cart_b = ['SKU101', 'SKU450', 'SKU203', 'SKU377', 'SKU101']`
- Sao chép và xếp chèn:
  - `copy_a` sau khi xếp: `['SKU101', 'SKU101', 'SKU203', 'SKU377', 'SKU450']`
  - `copy_b` sau khi xếp: `['SKU101', 'SKU101', 'SKU203', 'SKU377', 'SKU450']`
- So sánh từng vị trí `i = 0..4`: cả 5 cặp đều bằng nhau → trả về `True` (tổng 20 phép so sánh).

**Giải thuật từng bước:**
- **B1:** Nếu `len(cart_a) != len(cart_b)` → trả về `False`.
- **B2:** Tạo hai bản chép `copy_a = list(cart_a)` và `copy_b = list(cart_b)`.
- **B3:** Chạy `_insertion_sort(copy_a)` và `_insertion_sort(copy_b)`:
  - Với `i` từ `1` đến `n - 1`: lưu `key = items[i]`, đặt `j = i - 1`; trong khi `j >= 0` và `items[j] > key` thì dịch `items[j + 1] = items[j]`, giảm `j -= 1`; cuối cùng chèn `items[j + 1] = key`.
- **B4:** Với `i` từ `0` đến `n - 1`: nếu `copy_a[i] != copy_b[i]` → trả về `False`.
- **B5:** Kết thúc vòng đối chiếu → trả về `True`.

**Lưu đồ Giải pháp 2 (`same_items_v2`):**
```text
          +-----------------------------+
          |   Bắt đầu (cart_a, cart_b)  |
          +--------------+--------------+
                         |
                         v
          +--------------+--------------+   Đúng
          | len(cart_a) != len(cart_b)? +---------> [ Trả về False ]
          +--------------+--------------+
                         | Sai
                         v
          +-----------------------------+
          |  copy_a = list(cart_a)      |
          |  copy_b = list(cart_b)      |
          +--------------+--------------+
                         |
                         v
          +-----------------------------+
          | _insertion_sort(copy_a)     |
          | _insertion_sort(copy_b)     |
          +--------------+--------------+
                         |
                         v
          +-----------------------------+   Hết
     +--->|   Còn chỉ số i = 0..n-1?    +---------> [ Trả về True ]
     |    +--------------+--------------+
     |                   | Còn
     |                   v
     |    +--------------+--------------+   Đúng
     |    |   copy_a[i] != copy_b[i]?   +---------> [ Trả về False ]
     |    +--------------+--------------+
     |                   | Sai
     +-------------------+
```

---

## 4. Chạy tay hai giải pháp trên cặp giỏ dòng thứ hai của kịch bản

Cặp giỏ dòng thứ hai của kịch bản (Bẫy 2 — cùng độ dài, cùng các mã khác nhau nhưng lệch số lần lặp):
- `cart_a = ['A', 'A', 'B']`
- `cart_b = ['A', 'B', 'B']`

### 4.1. Chạy tay Giải pháp 1 (`same_items_v1`)
- Kiểm tra độ dài: `len(cart_a) == len(cart_b) == 3` (tiếp tục).
- Bản chép ban đầu: `remaining = ['A', 'B', 'B']` (ký hiệu `X` là `_MARKED`).
- **Xét `item = 'A'` (vị trí `0` của `cart_a`):**
  1. Phép so #1 (`j = 0`): `remaining[0] ('A') == 'A'` → `True`. Đánh dấu `remaining[0] = X` → **`remaining = [X, 'B', 'B']`**, `break`.
- **Xét `item = 'A'` (vị trí `1` của `cart_a`):**
  2. Phép so #2 (`j = 0`): `remaining[0] (X) == 'A'` → `False`.
  3. Phép so #3 (`j = 1`): `remaining[1] ('B') == 'A'` → `False`.
  4. Phép so #4 (`j = 2`): `remaining[2] ('B') == 'A'` → `False`.
  - Duyệt hết `remaining` nhưng `matched == False` → **dừng ngay và trả về `False`** (chưa cần xét `'B'` ở vị trí `2` của `cart_a`).
- **Kết quả:** `False` (`"Lệch món: cần đồng bộ lại"`), tổng cộng **4 phép so sánh**.

### 4.2. Chạy tay Giải pháp 2 (`same_items_v2`)
- Kiểm tra độ dài: `len(cart_a) == len(cart_b) == 3` (tiếp tục).
- Tạo hai bản chép: `copy_a = ['A', 'A', 'B']`, `copy_b = ['A', 'B', 'B']`.
- **Bước xếp chèn `copy_a`:**
  1. `i = 1, key = 'A'`: Phép so #1: `copy_a[0] ('A') > 'A'` → `False` (dừng vòng dịch).
  2. `i = 2, key = 'B'`: Phép so #2: `copy_a[1] ('A') > 'B'` → `False` (dừng vòng dịch).
  - Dữ liệu trung gian sau khi xếp: **`copy_a = ['A', 'A', 'B']`**.
- **Bước xếp chèn `copy_b`:**
  3. `i = 1, key = 'B'`: Phép so #3: `copy_b[0] ('A') > 'B'` → `False` (dừng vòng dịch).
  4. `i = 2, key = 'B'`: Phép so #4: `copy_b[1] ('B') > 'B'` → `False` (dừng vòng dịch).
  - Dữ liệu trung gian sau khi xếp: **`copy_b = ['A', 'B', 'B']`**.
- **Bước so sánh từng vị trí:**
  5. `i = 0`: Phép so #5: `copy_a[0] ('A') != copy_b[0] ('A')` → `False` (khớp).
  6. `i = 1`: Phép so #6: `copy_a[1] ('A') != copy_b[1] ('B')` → `True` (**lệch!**) → **dừng ngay và trả về `False`**.
- **Kết quả:** `False` (`"Lệch món: cần đồng bộ lại"`), tổng cộng **6 phép so sánh**.

---

## 5. Đo số phép so sánh và thời gian thực thi (`timeit`)

**Môi trường đo thực tế:**
- **Phiên bản Python:** `Python 3.10.16`
- **Máy đo:** `Linux-4.19.0-gvisor-x86_64-with-glibc2.36` (`x86_64`)
- **Hạt giống cố định:** `seed = 15` (`cart_a` gồm `n` mã `SKU00000..SKU{n-1}`; giỏ **gần xếp theo mã** lấy `cart_b` đổi đúng 1 cặp kề nhau bằng `Random(15)`; giỏ **xáo trộn** xáo `cart_a` bằng `Random(15)` và xáo `cart_b` bằng `Random(16)`).

### 5.1. Giỏ gần xếp theo mã

| `n` | V1: Phép so sánh | V1: Thời gian (`ms`) | V2: Phép so sánh | V2: Thời gian (`ms`) | V2 nhanh hơn V1 |
|---:|---:|---:|---:|---:|---:|
| 500 | 125.250 | 10,18 | 1.499 | 0,26 | **~39×** |
| 1.000 | 500.500 | 34,85 | 2.999 | 0,51 | **~68×** |
| 2.000 | 2.001.000 | 139,74 | 5.999 | 1,02 | **~137×** |

*Nhận xét:* Khi `n` gấp đôi (`500 → 1.000 → 2.000`), số phép so sánh của **V1** tăng đúng **4,00×** (luôn bằng $\frac{n(n+1)}{2}$, $O(n^2)$) và thời gian tăng ~4×; trong khi **V2** tăng đúng **2,00×** ($3n - 1$, $O(n)$) và thời gian cũng tăng đúng **2,00×**.

### 5.2. Giỏ xáo trộn hoàn toàn

| `n` | V1: Phép so sánh | V1: Thời gian (`ms`) | V2: Phép so sánh | V2: Thời gian (`ms`) | Tỉ lệ thời gian (V2 / V1) |
|---:|---:|---:|---:|---:|---:|
| 500 | 125.250 | 8,85 | 129.391 | 22,19 | V1 nhanh hơn **~2,5×** |
| 1.000 | 500.500 | 36,50 | 495.043 | 87,56 | V1 nhanh hơn **~2,4×** |
| 2.000 | 2.001.000 | 153,14 | 1.997.606 | 438,27 | V1 nhanh hơn **~2,9×** |

*Nhận xét:* Trên giỏ xáo trộn khớp nhau, cả hai đều tốn xấp xỉ $\frac{n^2}{2}$ phép so sánh ($O(n^2)$), nhưng **V1 chạy nhanh hơn V2 khoảng 2,4–2,9 lần** vì V1 chỉ đọc/so sánh mà không phải thực hiện hàng triệu thao tác dịch mảng (`items[j + 1] = items[j]`) như Insertion sort trên hai bản chép.

### 5.3. Kiểm thử Bẫy 5 (`n = 3.000` món gần xếp theo mã, gọi 20 lần)
- **`compare_carts` (dùng V2):** **`0,0326 giây`** — **ĐẠT** yêu cầu `< 1 giây` (dư biên hơn 30 lần).
- **`same_items_v1` (V1):** **`6,5731 giây`** — **KHÔNG ĐẠT** (chậm hơn V2 hơn **200 lần**).

> *(Lưu ý: Khi nộp bài nếu giảng viên yêu cầu số đo trên máy Windows Python 3.13 của cá nhân, bạn có thể chạy lại đoạn đo `timeit` trên máy mình và cập nhật cột thời gian; cột số phép so sánh giữ nguyên tuyệt đối vì không phụ thuộc máy.)*

---

## 6. Bảng so sánh 5 tiêu chí & Lựa chọn giải pháp

| Tiêu chí | Giải pháp 1 (`same_items_v1` — Đánh dấu ghép cặp) | Giải pháp 2 (`same_items_v2` — Xếp chèn + so từng vị trí) |
|---|---|---|
| **1. Thời gian (Big-O)** | - **Tốt nhất:** $O(1)$ khi khác độ dài; $O(n)$ khi cùng độ dài nhưng món đầu không có trong `cart_b`.<br>- **Xấu nhất (và mọi trường hợp khớp):** **$O(n^2)$** (kể cả khi giỏ đã/gần xếp sẵn). | - **Tốt nhất:** $O(1)$ khi khác độ dài; **$O(n)$** khi hai giỏ đã xếp hoặc gần xếp theo mã.<br>- **Xấu nhất:** **$O(n^2)$** khi giỏ xếp ngược hoặc xáo trộn hoàn toàn. |
| **2. Bộ nhớ phụ (Big-O)** | **$O(n)$** — chỉ sao chép **1** list `remaining = list(cart_b)` (đo thực tế `n = 2.000`: đỉnh **`15,9 KB`**). | **$O(n)$** — phải sao chép **2** list `copy_a`, `copy_b` (đo thực tế `n = 2.000`: đỉnh **`31,5 KB`**, gấp ~2× V1). |
| **3. Kết quả đo thực tế (`n = 2.000`)** | - Gần xếp: `2.001.000` phép so, **`139,74 ms`** (Bẫy 5: `6,57s` — trượt).<br>- Xáo trộn: `2.001.000` phép so, **`153,14 ms`**. | - Gần xếp: `5.999` phép so, **`1,02 ms`** (Bẫy 5: **`0,0326s`** — đạt dễ dàng).<br>- Xáo trộn: `1.997.606` phép so, **`438,27 ms`**. |
| **4. Độ dễ đọc & dễ bảo trì** | Rất ngắn gọn (~15 dòng), tự chứa hoàn toàn trong một hàm, chỉ cần lưu ý dùng sentinel `_MARKED = object()` thay vì `None` để tránh đụng giá trị dữ liệu. | Rất rõ ràng nhờ tách riêng `_insertion_sort`, dễ nâng cấp sau này (khi được phép đổi thuật toán sắp xếp sang Merge sort $O(n \log n)$, chỉ cần thay đúng hàm sắp xếp phụ mà không sửa logic đối soát). |
| **5. Phù hợp bối cảnh Lazada** | **Không phù hợp:** Bỏ lỡ hoàn toàn lợi thế giỏ sỉ gần xếp theo mã; ở quy mô hàng triệu cặp giỏ trước giờ mở sale sẽ gây nghẽn hàng chờ thanh toán. | **Rất phù hợp:** Khai thác trực tiếp tính chất gần xếp theo mã của giỏ sỉ để chạy trong thời gian tuyến tính $O(n)$, vượt xa yêu cầu `< 1 giây` của Bẫy 5 và dễ nâng cấp kiến trúc về sau. |

### Lựa chọn cho `compare_carts` & Lý do
**Chọn Giải pháp 2 (`same_items_v2`)** cho `compare_carts`.
- Trong bối cảnh thực tế của Lazada, hệ thống kho đã gom món theo mã nên phần lớn giỏ sỉ đều gần xếp theo mã. Trên dữ liệu này, `same_items_v2` đạt $O(n)$ — giảm số phép so sánh ở `n = 2.000` từ `2.001.000` xuống `5.999` (**ít hơn 333 lần**), rút ngắn thời gian chạy xuống **1,02 ms** (**nhanh hơn 137 lần**) và xử lý 20 lượt giỏ 3.000 món chỉ trong **0,0326 giây** (trong khi V1 tốn tới **6,57 giây**).
- Đánh đổi bộ nhớ phụ tăng gấp đôi (từ 1 bản chép lên 2 bản chép, tức chỉ vài chục KB cho giỏ vài nghìn món) hoàn toàn không đáng kể so với hiệu năng tiết kiệm được khi mở sale.

### Nếu giỏ luôn xáo trộn hoàn toàn, lựa chọn có đổi không?
**Có — nếu vẫn bị giới hạn chỉ dùng các kỹ thuật hiện tại (chưa dùng `dict`/bảng băm hay thuật toán $O(n \log n)$), thì sẽ đổi sang chọn Giải pháp 1 (`same_items_v1`)**, vì 3 lý do dựa trên số đo thực nghiệm:
1. **Nhanh hơn 2,4–2,9 lần trên giỏ xáo trộn khớp nhau:** Ở `n = 2.000`, V1 chỉ mất `153,14 ms` so với `438,27 ms` của V2 (do V2 phải thực hiện thêm hàng triệu thao tác dịch mảng trên cả hai bản chép).
2. **Thoát sớm khi lệch món:** Nếu hai giỏ xáo trộn không khớp, V1 dừng ngay khi gặp món đầu tiên không tìm thấy cặp (tốt nhất $O(n)$), trong khi V2 vẫn phải sắp xếp xong hoàn toàn cả hai giỏ ($O(n^2)$) trước khi so sánh.
3. **Tiết kiệm 50% bộ nhớ phụ:** Chỉ cần sao chép `cart_b` thay vì cả hai giỏ.

*(Mở rộng cho môi trường production không bị ràng buộc buổi học: nếu giỏ luôn xáo trộn ở quy mô hàng nghìn món và hàng triệu lượt đối soát, cả V1 và V2 đều là $O(n^2)$ nên giải pháp thực tế tốt nhất sẽ là đếm tần suất bằng bảng băm `dict` đạt $O(n)$, hoặc dùng thuật toán sắp xếp $O(n \log n)$ như Timsort/Merge sort.)*
