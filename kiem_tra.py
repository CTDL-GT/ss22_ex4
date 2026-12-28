"""Bốn nhóm kiểm tra tự động cho bài Vinasun Fare CLI."""

import inspect
import subprocess
import sys

import cuoc_taxi


def check_core_cases():
    """Kiểm tra ngưỡng, luỹ tiến, định dạng và dữ liệu lỗi."""
    assert [cuoc_taxi.tier_of(x) for x in (10, 11, 100, 101, 300, 301)] == [1, 2, 2, 3, 3, 4]
    assert cuoc_taxi.calculate_fare(125, 4) == (3, 188200)
    assert cuoc_taxi.calculate_fare(100, 4) == (2, 154200)
    assert cuoc_taxi.calculate_fare(101, 4) == (3, 155560)
    assert cuoc_taxi.format_money(188200) == "188.200đ"
    for raw in ("0", "1000", "12.55", "1,5", "5.", "abc"):
        try:
            cuoc_taxi.parse_distance(raw)
        except ValueError as error:
            assert str(error) == cuoc_taxi.DISTANCE_ERROR
        else:
            raise AssertionError(f"Phải từ chối {raw!r}")


def check_batch_behavior():
    """Kiểm tra danh sách hợp lệ và bảo đảm danh sách lỗi không tính dở."""
    result = cuoc_taxi.calculate_trips(["12.5", "0.8", "31"], 4)
    assert result == [(3, 188200), (1, 12000), (4, 416200)]
    try:
        cuoc_taxi.calculate_trips(["12.5", "bad", "31"], 4)
    except ValueError as error:
        assert str(error) == cuoc_taxi.DISTANCE_ERROR
    else:
        raise AssertionError("Danh sách có chuyến sai phải bị từ chối")


def check_tier_uses_bisect():
    """Đảm bảo hàm tra bậc dùng bisect và không tự duyệt/điều kiện."""
    source = inspect.getsource(cuoc_taxi.tier_of)
    assert "bisect_left" in source
    assert all(word not in source for word in ("if ", "for ", "while "))


def check_cli_integration():
    """Chạy menu thật với input hợp lệ, sai, batch lỗi và thoát."""
    inputs = "\n".join((
        "1", "3", "12.5", "3", "10", "3", "12.55", "2", "9",
        "4", "12.5; bad; 31", "4", "12.5; 0.8; 31", "4", " ; ", "5", "",
    ))
    completed = subprocess.run(
        [sys.executable, "main.py"], input=inputs, text=True,
        capture_output=True, check=True, timeout=5,
    )
    output = completed.stdout
    expected = (
        "Bậc 1 (đến 1.0 km): 12.000đ/km",
        "12.5 km | bậc 3 | 188.200đ",
        "10.0 km | bậc 2 | 154.200đ",
        "Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân",
        "Lỗi: Loại xe phải là 4 hoặc 7",
        "Lỗi: Chuyến thứ 2: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân",
        "Tổng 3 chuyến: 637.400đ",
        "Lỗi: Chưa nhập chuyến nào",
    )
    for message in expected:
        assert message in output, f"Thiếu thông báo: {message}"
    # Chuyến thứ nhất của batch lỗi không được in trước khi phát hiện chuyến thứ hai sai.
    error_block = output.split("Lỗi: Chuyến thứ 2:", 1)[1].split("===== VINASUN", 1)[0]
    assert "12.5 km | bậc 3" not in error_block


def main():
    checks = (check_core_cases, check_batch_behavior, check_tier_uses_bisect, check_cli_integration)
    for index, check in enumerate(checks, start=1):
        check()
        print(f"Mục {index}/4: đạt")
    print("Tất cả 4 mục kiểm tra đều đạt.")


if __name__ == "__main__":
    main()
