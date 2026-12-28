"""Giao diện dòng lệnh cho hệ thống tính cước Vinasun."""

from cuoc_taxi import (
    LIMITS,
    RATES,
    VEHICLE_ERROR,
    calculate_fare,
    format_money,
    parse_distance,
)


def show_menu(vehicle):
    """In menu chính với loại xe hiện hành."""
    print(f"===== VINASUN - TÍNH CƯỚC (XE {vehicle} CHỖ) =====")
    print("1. Xem bảng cước")
    print("2. Chọn loại xe")
    print("3. Tính cước một chuyến")
    print("4. Tính cước nhiều chuyến")
    print("5. Thoát")


def show_rates(vehicle):
    """In bảng giá theo các ngưỡng đã cấu hình."""
    rates = RATES[vehicle]
    labels = ["đến 1.0 km", "đến 10.0 km", "đến 30.0 km", "trên 30.0 km"]
    for tier, (label, rate) in enumerate(zip(labels, rates), start=1):
        print(f"Bậc {tier} ({label}): {format_money(rate)}/km")


def print_trip(distance_tenths, vehicle):
    """Tính và in một chuyến đã được kiểm tra."""
    tier, fare = calculate_fare(distance_tenths, vehicle)
    km = f"{distance_tenths // 10}.{distance_tenths % 10}"
    print(f"{km} km | bậc {tier} | {format_money(fare)}")


def main():
    """Chạy vòng lặp menu; dữ liệu sai chỉ báo lỗi và tiếp tục."""
    vehicle = 4
    while True:
        show_menu(vehicle)
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_rates(vehicle)
        elif choice == "2":
            selected = input("Chọn loại xe (4/7): ").strip()
            if selected not in ("4", "7"):
                print(f"Lỗi: {VEHICLE_ERROR}")
            else:
                vehicle = int(selected)
                print(f"Đang tính cho xe {vehicle} chỗ")
        elif choice == "3":
            raw = input("Quãng đường (km): ")
            try:
                distance = parse_distance(raw)
                print_trip(distance, vehicle)
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            raw = input("Nhập các quãng đường (km), cách nhau bằng dấu chấm phẩy: ")
            values = raw.split(";") if raw.strip() else []
            if not values or all(not value.strip() for value in values):
                print("Lỗi: Chưa nhập chuyến nào")
                continue
            # Kiểm tra cả lô trước; chuyến lỗi đầu tiên dừng lô và không in chuyến nào.
            distances = []
            bad_trip = None
            for index, value in enumerate(values, start=1):
                try:
                    distances.append(parse_distance(value))
                except ValueError as error:
                    bad_trip = (index, str(error))
                    break
            if bad_trip:
                print(f"Lỗi: Chuyến thứ {bad_trip[0]}: {bad_trip[1]}")
            else:
                total = 0
                for distance in distances:
                    _, fare = calculate_fare(distance, vehicle)
                    print_trip(distance, vehicle)
                    total += fare
                print(f"Tổng {len(distances)} chuyến: {format_money(total)}")
        elif choice == "5":
            break
        else:
            print("Lỗi: Vui lòng chọn chức năng từ 1 đến 5")
        print()


if __name__ == "__main__":
    main()
