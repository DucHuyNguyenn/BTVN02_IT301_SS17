"""Module đối soát giỏ hàng ứng dụng và web của Lazada.

Cung cấp hai giải pháp đối soát cùng giao diện (không sửa giỏ gốc, không dùng
hàm sắp xếp dựng sẵn, tập hợp, từ điển hay thư viện ngoài):
- same_items_v1: Đánh dấu ghép cặp trực tiếp trên bản chép của cart_b.
- same_items_v2: Sắp xếp chèn (Insertion sort) trên hai bản chép rồi so sánh từng vị trí.
- compare_carts: Dùng same_items_v2 (tối ưu O(n) cho giỏ gần xếp theo mã).
"""

from __future__ import annotations

import sys

# Giá trị đánh dấu nội bộ duy nhất cho các món đã được ghép trong same_items_v1
_MARKED = object()


def _insertion_sort(items: list[str]) -> None:
    """Sắp xếp tăng dần tại chỗ bằng Insertion sort.

    Ý tưởng: Giữ đoạn đầu items[0..i-1] luôn tăng dần, lần lượt lấy key = items[i]
    dịch các phần tử lớn hơn sang phải rồi chèn key vào đúng vị trí.
    Độ phức tạp thời gian: tốt nhất O(n) (đã xếp / gần xếp), xấu nhất O(n^2) (xếp ngược).
    Độ phức tạp bộ nhớ phụ: O(1).
    """
    n = len(items)
    for i in range(1, n):
        key = items[i]
        j = i - 1
        while j >= 0 and items[j] > key:
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = key


def same_items_v1(cart_a: list[str], cart_b: list[str]) -> bool:
    """Giải pháp 1: Đối soát hai giỏ bằng cách đánh dấu ghép cặp trực tiếp.

    Ý tưởng: Kiểm tra độ dài trước; tạo bản chép của cart_b. Với từng món trong
    cart_a, duyệt tuyến tính bản chép để tìm đúng một vị trí khớp chưa đánh dấu;
    nếu gặp thì đánh dấu bằng _MARKED, nếu duyệt hết không thấy thì kết luận lệch.
    Độ phức tạp thời gian: tốt nhất O(1) khi khác độ dài (hoặc O(n) khi món đầu không khớp);
    xấu nhất và khi hai giỏ khớp là O(n^2).
    Độ phức tạp bộ nhớ phụ: O(n) cho bản chép của cart_b.
    """
    if len(cart_a) != len(cart_b):
        return False

    remaining = list(cart_b)
    n = len(remaining)
    for item in cart_a:
        matched = False
        for j in range(n):
            if remaining[j] == item:
                remaining[j] = _MARKED
                matched = True
                break
        if not matched:
            return False
    return True


def same_items_v2(cart_a: list[str], cart_b: list[str]) -> bool:
    """Giải pháp 2: Đối soát hai giỏ bằng xếp chèn trên hai bản chép rồi so từng vị trí.

    Ý tưởng: Kiểm tra độ dài trước; tạo hai bản chép độc lập của cart_a và cart_b,
    sắp xếp tăng dần cả hai bằng Insertion sort rồi duyệt so sánh từng cặp phần tử
    cùng chỉ số. Dừng ngay khi gặp vị trí đầu tiên khác nhau.
    Độ phức tạp thời gian: tốt nhất O(1) khi khác độ dài, O(n) khi hai giỏ đã/gần xếp
    theo mã; xấu nhất O(n^2) khi giỏ xếp ngược hoặc xáo trộn hoàn toàn.
    Độ phức tạp bộ nhớ phụ: O(n) cho hai bản chép copy_a và copy_b.
    """
    if len(cart_a) != len(cart_b):
        return False

    copy_a = list(cart_a)
    copy_b = list(cart_b)
    _insertion_sort(copy_a)
    _insertion_sort(copy_b)

    n = len(copy_a)
    for i in range(n):
        if copy_a[i] != copy_b[i]:
            return False
    return True


def compare_carts(cart_a: list[str], cart_b: list[str]) -> str:
    """Đối soát giỏ ứng dụng (cart_a) và giỏ web (cart_b), trả về dòng thông báo kết quả.

    Ý tưởng: Kiểm tra số món trước; nếu lệch số món báo ngay; nếu cùng số món thì
    dùng same_items_v2 (tận dụng đặc thù giỏ sỉ gần xếp theo mã đạt O(n)).
    Độ phức tạp thời gian: O(1) khi lệch số món, O(n) khi gần xếp, O(n^2) trường hợp xấu nhất.
    Độ phức tạp bộ nhớ phụ: O(n).
    """
    count_a = len(cart_a)
    count_b = len(cart_b)
    if count_a != count_b:
        return f"Lệch số món: ứng dụng {count_a}, web {count_b}"

    if same_items_v2(cart_a, cart_b):
        return f"Khớp {count_a} món"
    return "Lệch món: cần đồng bộ lại"


def _configure_utf8_stdout() -> None:
    """Đảm bảo hiển thị tiếng Việt có dấu ổn định trên terminal Windows."""
    if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


if __name__ == "__main__":
    _configure_utf8_stdout()

    cart_app = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]
    cart_web_match = ["SKU101", "SKU450", "SKU203", "SKU377", "SKU101"]
    cart_mismatch_a = ["A", "A", "B"]
    cart_mismatch_b = ["A", "B", "B"]
    cart_web_short = ["SKU203", "SKU101", "SKU450", "SKU377"]

    print(
        compare_carts(cart_app, cart_web_match),
        same_items_v1(cart_app, cart_web_match),
        same_items_v2(cart_app, cart_web_match),
    )
    print(compare_carts(cart_mismatch_a, cart_mismatch_b))
    print(compare_carts(cart_app, cart_web_short))
    print(compare_carts([], []))
    print(f"Giỏ ứng dụng: {cart_app}")
