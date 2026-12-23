"""Chương trình menu dòng lệnh lịch giao đơn Long Châu. Chạy: python main.py"""
from don_giao import make_sources, add_order, merge_orders, earliest


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LONG CHÂU - LỊCH GIAO ĐƠN THUỐC =====")
    print("1. Xem đơn của hai kho")
    print("2. Thêm đơn vào một kho")
    print("3. Xem lịch giao chung")
    print("4. Xem k đơn sớm nhất")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. 07:45 | LC1002"."""
    for k, (time, code) in enumerate(rows, 1):
        print("%d. %s | %s" % (k, time, code))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store_a, store_b = make_sources()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            print("Kho A (Quận 1):")
            show_rows(store_a)
            print("Kho B (Thủ Đức):")
            show_rows(store_b)
        elif choice == "2":
            store_key = input("Kho (A/B): ").strip().upper()
            if store_key not in ("A", "B"):
                print("Lỗi: Kho phải là A hoặc B")
                continue

            code_in = input("Mã đơn: ")
            time_in = input("Giờ giao (HH:MM): ")
            target_store, other_store = (
                (store_a, store_b) if store_key == "A" else (store_b, store_a)
            )
            try:
                added_code = add_order(target_store, other_store, code_in, time_in)
                print(f"Đã thêm {added_code} vào kho {store_key}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            merged_rows, comparisons = merge_orders(store_a, store_b)
            show_rows(merged_rows)
            print(f"Tổng {len(merged_rows)} đơn, {comparisons} phép so sánh")
        elif choice == "4":
            k_in = input("Số đơn cần xem: ")
            try:
                top_rows = earliest(store_a, store_b, k_in)
                show_rows(top_rows)
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "5":
            total = len(store_a) + len(store_b)
            print(f"Đang có {total} đơn. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
