"""Bộ kiểm thử 8 test cho doi_soat_gio.py (phủ đủ 5 bẫy, test cả hai giải pháp V1 & V2).

Chạy:
    pytest -q

Lưu ý: Đặt tên riêng để không ghi đè file test có sẵn của đề (nếu có).
"""

import ast
import os
import random
import timeit

import doi_soat_gio as dsg

SOLVERS = (dsg.same_items_v1, dsg.same_items_v2)


def test_1_khac_thu_tu_khop():
    """Bẫy 1: Hai giỏ cùng món, khác thứ tự phải trả về True ở cả hai giải pháp."""
    cart_a = ["SKU203", "SKU101"]
    cart_b = ["SKU101", "SKU203"]
    for solver in SOLVERS:
        assert solver(cart_a, cart_b) is True

    app = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]
    web = ["SKU101", "SKU450", "SKU203", "SKU377", "SKU101"]
    for solver in SOLVERS:
        assert solver(app, web) is True
    assert dsg.compare_carts(app, web) == "Khớp 5 món"


def test_2_cung_ma_khac_so_lan():
    """Bẫy 2: Cùng các mã khác nhau, cùng độ dài nhưng khác số lần lặp -> False."""
    cart_a = ["A", "A", "B"]
    cart_b = ["A", "B", "B"]
    for solver in SOLVERS:
        assert solver(cart_a, cart_b) is False
        assert solver(cart_b, cart_a) is False
    assert dsg.compare_carts(cart_a, cart_b) == "Lệch món: cần đồng bộ lại"


def test_3_gio_rong_va_khac_do_dai():
    """Bẫy 3: Hai giỏ rỗng -> Khớp 0 món; khác độ dài -> in đúng hai số món."""
    for solver in SOLVERS:
        assert solver([], []) is True
        assert solver([], ["SKU101"]) is False
        assert solver(["SKU101", "SKU203"], ["SKU101"]) is False

    assert dsg.compare_carts([], []) == "Khớp 0 món"
    assert (
        dsg.compare_carts(
            ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"],
            ["SKU203", "SKU101", "SKU450", "SKU377"],
        )
        == "Lệch số món: ứng dụng 5, web 4"
    )
    assert dsg.compare_carts([], ["SKU101"]) == "Lệch số món: ứng dụng 0, web 1"


def test_4_khong_sua_gio_goc():
    """Bẫy 4: Cả hai giải pháp và compare_carts không làm thay đổi thứ tự hai giỏ gốc."""
    cart_a = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]
    cart_b = ["SKU101", "SKU450", "SKU203", "SKU377", "SKU101"]
    snap_a = list(cart_a)
    snap_b = list(cart_b)

    for solver in SOLVERS:
        assert solver(cart_a, cart_b) is True
        assert cart_a == snap_a
        assert cart_b == snap_b

    assert dsg.compare_carts(cart_a, cart_b) == "Khớp 5 món"
    assert cart_a == snap_a
    assert cart_b == snap_b


def test_5_mot_mon_va_trung_toan_bo():
    """Trường hợp biên: 1 món, tất cả các món giống hệt nhau, và lệch đúng 1 món cuối."""
    for solver in SOLVERS:
        assert solver(["SKU1"], ["SKU1"]) is True
        assert solver(["SKU1"], ["SKU2"]) is False
        assert solver(["X", "X", "X"], ["X", "X", "X"]) is True
        assert solver(["X", "X", "X"], ["X", "X", "Y"]) is False


def test_6_hai_giai_phap_dong_nhat_ngau_nhien():
    """Hai hàm _v1 và _v2 phải cho cùng kết quả trên nhiều cặp giỏ ngẫu nhiên."""
    rng = random.Random(2026)
    pool = ["SKU01", "SKU02", "SKU03", "SKU04", "SKU05"]
    for _ in range(50):
        size = rng.randint(0, 12)
        cart_a = [rng.choice(pool) for _ in range(size)]
        cart_b = list(cart_a)
        rng.shuffle(cart_b)
        if rng.random() < 0.5 and size > 0:
            cart_b[rng.randrange(size)] = rng.choice(pool)
        assert dsg.same_items_v1(cart_a, cart_b) == dsg.same_items_v2(cart_a, cart_b)


def test_7_gio_si_gan_xep_duoi_1_giay():
    """Bẫy 5: 2 giỏ 3.000 món gần xếp theo mã, gọi compare_carts 20 lần < 1 giây."""
    cart_a = [f"SKU{i:05d}" for i in range(3000)]
    cart_b = list(cart_a)
    cart_b[1500], cart_b[1501] = cart_b[1501], cart_b[1500]

    assert dsg.compare_carts(cart_a, cart_b) == "Khớp 3000 món"
    elapsed = timeit.timeit(lambda: dsg.compare_carts(cart_a, cart_b), number=20)
    assert elapsed < 1.0, f"compare_carts chạy 20 lần mất {elapsed:.3f}s (>= 1s)"


def test_8_khong_dung_cau_truc_bi_cam():
    """Kiểm tra mã nguồn doi_soat_gio.py không dùng sort(), sorted(), set, dict, count(), collections."""
    module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "doi_soat_gio.py")
    with open(module_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=module_path)

    banned_names = {"sorted", "set", "dict", "collections"}
    banned_attrs = {"sort", "count"}
    for node in ast.walk(tree):
        assert not isinstance(node, (ast.Set, ast.Dict, ast.SetComp, ast.DictComp)), (
            f"Không được dùng {type(node).__name__}"
        )
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name != "collections"
        elif isinstance(node, ast.ImportFrom):
            assert node.module != "collections"
        elif isinstance(node, ast.Name):
            assert node.id not in banned_names, f"Không được dùng {node.id}"
        elif isinstance(node, ast.Attribute):
            assert node.attr not in banned_attrs, f"Không được dùng .{node.attr}()"
