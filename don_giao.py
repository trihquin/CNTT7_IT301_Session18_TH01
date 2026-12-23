"""Lịch giao đơn thuốc trong ngày của Long Châu: hai kho đã xếp theo giờ, trộn thành một lịch giao chung."""


def make_sources():
    """Có sẵn. Dữ liệu mẫu: hai kho, mỗi kho là list các cặp (giờ giao, mã đơn) đã xếp theo giờ."""
    store_a = [("08:00", "LC1001"), ("09:30", "LC1003"), ("11:15", "LC1006")]
    store_b = [("07:45", "LC1002"), ("09:30", "LC1004"), ("10:00", "LC1005"), ("13:20", "LC1007")]
    return store_a, store_b


def check_time(text):
    """Có sẵn. Giờ giao dạng HH:MM từ 06:00 đến 22:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "22:00":
        raise ValueError("Giờ giao phải có dạng HH:MM từ 06:00 đến 22:00")
    return t


def check_code(code):
    """Mã đơn dạng LC và 4 chữ số (không phân biệt hoa thường); trả mã viết hoa."""
    normalized = code.strip().upper() if isinstance(code, str) else ""
    if not (
        len(normalized) == 6
        and normalized.startswith("LC")
        and normalized[2:].isascii()
        and normalized[2:].isdigit()
    ):
        raise ValueError("Mã đơn phải có dạng LC và 4 chữ số")
    return normalized


def add_order(store, other, code, time_text):
    """Thêm đơn vào cuối kho store (other là kho còn lại, để kiểm tra trùng mã); trả mã đã chuẩn hóa.

    Kho phải luôn đã xếp theo giờ: giờ mới không được sớm hơn đơn cuối của kho.
    """
    normalized_code = check_code(code)

    if any(existing_code.upper() == normalized_code for _, existing_code in store) or any(
        existing_code.upper() == normalized_code for _, existing_code in other
    ):
        raise ValueError(f"Mã đơn đã có: {normalized_code}")

    valid_time = check_time(time_text)
    if store and valid_time < store[-1][0]:
        raise ValueError(
            f"Giờ giao không được sớm hơn đơn cuối của kho ({store[-1][0]})"
        )

    store.append((valid_time, normalized_code))
    return normalized_code


def merge_orders(store_a, store_b):
    """Trộn hai kho thành list MỚI theo giờ; cùng giờ thì đơn của kho A trước; trả (list, số phép so sánh).

    Tự viết phép trộn bằng hai chỉ số, không dùng hàm sắp xếp có sẵn; không sửa hai kho.
    Mỗi lần so giờ của hai đơn tính 1 phép so sánh; phần nối đuôi không tính.
    """
    merged = []
    idx_a = 0
    idx_b = 0
    comparisons = 0
    len_a = len(store_a)
    len_b = len(store_b)

    while idx_a < len_a and idx_b < len_b:
        comparisons += 1
        # Dùng <= để khi cùng giờ luôn ưu tiên đơn của kho A (store_a)
        if store_a[idx_a][0] <= store_b[idx_b][0]:
            merged.append(store_a[idx_a])
            idx_a += 1
        else:
            merged.append(store_b[idx_b])
            idx_b += 1

    if idx_a < len_a:
        merged.extend(store_a[idx_a:])
    if idx_b < len_b:
        merged.extend(store_b[idx_b:])

    return merged, comparisons


def earliest(store_a, store_b, k_text):
    """k đơn giao sớm nhất của lịch chung (k từ 1 đến tổng số đơn)."""
    total_orders = len(store_a) + len(store_b)
    k_error = f"Số đơn phải từ 1 đến {total_orders}"
    if isinstance(k_text, bool):
        raise ValueError(k_error)
    raw_k = k_text.strip() if isinstance(k_text, str) else str(k_text)
    try:
        k_value = int(raw_k)
    except ValueError:
        raise ValueError(k_error)
    if not (1 <= k_value <= total_orders):
        raise ValueError(k_error)

    merged_rows, _ = merge_orders(store_a, store_b)
    return merged_rows[:k_value]
