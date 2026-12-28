"""Các hàm nghiệp vụ tính cước taxi theo bậc quãng đường."""

from bisect import bisect_left
import re

# Đơn vị quãng đường là 0,1 km; các ngưỡng thuộc bậc bên dưới.
LIMITS = [10, 100, 300]
RATES = {
    4: [12000, 15800, 13600, 11000],
    # Đề chưa cung cấp bảng đơn giá xe 7 chỗ; dùng một bảng mẫu có thể thay tại đây.
    7: [14000, 17800, 15600, 13000],
}
DISTANCE_ERROR = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
VEHICLE_ERROR = "Loại xe phải là 4 hoặc 7"


def parse_distance(value):
    """Kiểm tra chuỗi số km và trả về số đơn vị 0,1 km."""
    text = str(value).strip()
    match = re.fullmatch(r"(\d{1,3})(?:\.(\d))?", text)
    if match is None:
        raise ValueError(DISTANCE_ERROR)
    # Ghép phần nguyên và chữ số thập phân, không đi qua số thực.
    tenths = int(match.group(1)) * 10 + int(match.group(2) or "0")
    if not 1 <= tenths <= 9999:
        raise ValueError(DISTANCE_ERROR)
    return tenths


def tier_of(distance_tenths):
    """Trả về số bậc (1–4), dùng bisect_left để giữ ngưỡng ở bậc dưới."""
    return bisect_left(LIMITS, distance_tenths) + 1


def calculate_fare(distance_tenths, vehicle=4):
    """Trả về (số_bậc_cuối, cước_đồng) của một chuyến."""
    if vehicle not in RATES:
        raise ValueError(VEHICLE_ERROR)
    boundaries = [0, *LIMITS, distance_tenths]
    fare = sum(
        max(0, min(distance_tenths, upper) - lower) * rate
        for lower, upper, rate in zip(boundaries, boundaries[1:], RATES[vehicle])
    ) // 10
    return tier_of(distance_tenths), fare


def calculate_trips(values, vehicle=4):
    """Kiểm tra toàn bộ danh sách trước khi trả kết quả (batch nguyên tử)."""
    trips = [parse_distance(value) for value in values]
    return [calculate_fare(distance, vehicle) for distance in trips]


def format_money(amount):
    """Форматирует целое число донгов с точками-разделителями."""
    return f"{amount:,}".replace(",", ".") + "đ"
