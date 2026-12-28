# Phân tích và thiết kế — Vinasun Fare CLI

## 1. Dữ liệu và quy ước

- Quãng đường được nhập bằng km với tối đa một chữ số thập phân, sau đó đổi thành số nguyên đơn vị 0,1 km. Ví dụ `12.5` → `125`.
- `LIMITS = [10, 100, 300]`: các ngưỡng là 1,0; 10,0; 30,0 km và thuộc bậc dưới.
- `RATES[4] = [12000, 15800, 13600, 11000]` (đồng/km), theo số liệu xe 4 chỗ trong đề.
- Đề không nêu đơn giá xe 7 chỗ. Trong code đang đặt bảng mẫu `[14000, 17800, 15600, 13000]`; thay các giá trị này trong `RATES[7]` khi có bảng chính thức.

## 2. Input/Output theo chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi |
|---|---|---|---|
| 1. Xem bảng cước | Chọn `1` | Bốn bậc và đơn giá của xe đang chọn | Không có dữ liệu chuyến cần kiểm tra |
| 2. Chọn xe | Chọn `2`, rồi `4` hoặc `7` | `Đang tính cho xe <4/7> chỗ` | Lựa chọn khác: `Lỗi: Loại xe phải là 4 hoặc 7`; menu tiếp tục |
| 3. Một chuyến | Số km hợp lệ | `<km> km | bậc <b> | <cước>` | `0`, `1000`, `12.55`, `1,5`, `5.`, chữ hoặc rỗng: in đúng lỗi quãng đường |
| 4. Nhiều chuyến | Các số km phân cách bởi `;` | In lần lượt từng chuyến rồi `Tổng <n> chuyến: <cước>` | Không có chuyến: `Lỗi: Chưa nhập chuyến nào`. Có chuyến lỗi: chỉ in lỗi đầu tiên theo thứ tự `Lỗi: Chuyến thứ <k>: <lỗi>`, không in kết quả/tổng |
| 5. Thoát | Chọn `5` | Kết thúc chương trình | — |

Menu bắt đầu với xe 4 chỗ. Lựa chọn menu ngoài `1`–`5` in lỗi hướng dẫn và vòng lặp tiếp tục.

## 3. Tra bậc bằng bisect

Gọi `bisect_left(LIMITS, distance_tenths) + 1`. `bisect_left` trả vị trí đầu tiên có ngưỡng lớn hơn hoặc bằng quãng đường: bằng ngưỡng thì vẫn ở bậc dưới. `bisect_right` đi qua ngưỡng bằng nhau nên sẽ đẩy chuyến đúng ngưỡng sang bậc kế tiếp.

| Quãng đường | Đơn vị 0,1 km | `bisect_left` → bậc | `bisect_right` → bậc | Đúng bậc? |
|---:|---:|---:|---:|---|
| 1.0 km | 10 | 1 | 2 | `bisect_left` |
| 1.1 km | 11 | 2 | 2 | Cả hai |
| 10.0 km | 100 | 2 | 3 | `bisect_left` |
| 10.1 km | 101 | 3 | 3 | Cả hai |
| 30.0 km | 300 | 3 | 4 | `bisect_left` |
| 30.1 km | 301 | 4 | 4 | Cả hai |

Tra bậc có độ phức tạp `O(log n)` với `n` là số ngưỡng; `tier_of` không duyệt danh sách và không có câu lệnh `if`, `for`, `while`.

## 4. Tính cước lũy tiến

Với mỗi bậc, lấy phần quãng đường giao với khoảng của bậc đó, nhân đơn giá rồi cộng. Quãng đường đang lưu bằng phần mười km, do đó tổng tiền là `sum(số đơn vị 0,1 km * đồng/km) / 10`.

Chuyến 12,5 km (125 đơn vị), xe 4 chỗ:

1. Bậc 1: 10 đơn vị × 12.000 / 10 = 12.000đ.
2. Bậc 2: 90 đơn vị × 15.800 / 10 = 142.200đ.
3. Bậc 3: 25 đơn vị × 13.600 / 10 = 34.000đ.
4. Bậc 4: 0đ.
5. Tổng: 12.000 + 142.200 + 34.000 = **188.200đ**.

Dùng số nguyên phần mười km giữ chính xác dữ liệu một chữ số thập phân và tránh sai số nhị phân của số thực (chẳng hạn `0.1 + 0.2`). Kiểm tra chuỗi đầu vào trước khi chuyển đổi cũng loại được dấu phẩy, nhiều chữ số thập phân và dấu chấm thập phân không có phần sau.

## 5. Luồng chương trình

1. Khởi tạo loại xe 4 chỗ, in menu, nhận lựa chọn.
2. Với chuyến đơn: xác thực chuỗi, chuyển thành phần mười km, tra bậc, tính từng phần bậc, định dạng và in.
3. Với danh sách: tách theo `;`, xác thực toàn bộ trước khi in. Gặp chuyến lỗi thứ `k` thì in lỗi gắn chỉ số `k` và bỏ cả lô; nếu tất cả hợp lệ thì in từng chuyến và tổng.
4. Lỗi input được bắt tại menu, in sau tiền tố `Lỗi:` và quay lại menu. Chỉ lựa chọn 5 kết thúc vòng lặp.

## 6. Thay đổi bảng cước

Khi thêm một bậc, cập nhật `LIMITS` và các danh sách đơn giá trong `RATES` (mỗi loại xe thêm một giá). Hàm tra bậc và tính theo các đoạn dùng dữ liệu bảng nên không cần thêm nhánh điều kiện cho bậc mới. So với chuỗi `if … elif`, không cần sửa/đổi thứ tự một chuỗi so sánh ngưỡng riêng trong logic tra bậc.
