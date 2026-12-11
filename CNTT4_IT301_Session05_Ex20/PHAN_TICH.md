# Phân tích và thiết kế: tối ưu báo cáo cuối ca

## 1. Input / Output

| Hàm | Đầu vào | Đầu ra |
|---|---|---|
| `summary_fast(trips, top)` | `trips`: list tuple `(mã, trạng thái, tiền)`; `top`: số lượng mã cần lấy | Tuple `(tổng tiền, số cuốc CANCELLED, list mã DONE mới nhất trước)` |
| `shift_report(trips, top)` | Giống trên | Chuỗi báo cáo, tiền có dấu chấm phân cách hàng nghìn |

- Trạng thái `"CANCELLED"` chỉ được đếm vào số cuốc hủy; mọi trạng thái khác đều được tính là cuốc hoàn thành.
- `top = 0`: list mã rỗng. `top` lớn hơn số cuốc hoàn thành: lấy tất cả. Ca rỗng: `(0, 0, [])`.
- Mã trùng vẫn được giữ đúng số lần xuất hiện. Không sửa `trips`.
- Bản triển khai cũng giữ ngữ nghĩa cắt list của Python với `top` âm.

## 2. Các đoạn của `summary_slow`

Gọi `n` là số cuốc đầu vào, `m` là số cuốc không bị hủy (`m <= n`).

| Đoạn | Việc làm | Thao tác list | Tham chiếu chép / dịch | Big-O |
|---|---|---|---|---|
| `done = done + [trip]` | Thêm từng cuốc | Nối list bằng `+` | Lượt thứ `i` chép `i` tham chiếu cũ; tổng khoảng `n(n-1)/2` tham chiếu cũ, cộng `n` tham chiếu mới | O(n²) |
| `list(done)` | Tạo bản sao để duyệt | Sao chép list | `n` tham chiếu | O(n) |
| `done.remove(trip)` | Xóa cuốc hủy | Tìm phần tử rồi dồn phần sau | Tối đa O(n) tìm kiếm và O(n) dịch mỗi lần; tổng xấu nhất O(n²) | O(n²) |
| `queue = list(done)` | Tạo hàng đợi tính tiền | Sao chép list | `m` tham chiếu | O(m) |
| `queue.pop(0)` | Lấy từng cuốc tính tiền | Xóa đầu list | Mỗi lần dịch `m-1` tham chiếu; tổng `m(m-1)/2` | O(m²) |
| `latest.insert(0, ...)` | Đưa mã mới lên đầu | Chèn đầu list | Tổng `m(m-1)/2` tham chiếu bị dịch | O(m²) |
| `latest[:top]` | Lấy `top` mã | Cắt list | Chép tối đa số phần tử kết quả | O(min(top, m)) nếu `top` không âm |

Đoạn nối list bằng `+` đã có chi phí O(n²); `remove`, `pop(0)` và `insert(0, ...)` tiếp tục tạo thêm chi phí bậc hai. Vì vậy bản cũ có thời gian tổng thể O(n²). `append()` ở cuối list thường O(1) khấu hao, còn chèn/xóa ở đầu phải dịch các phần tử phía sau.

## 3. `remove` với cuốc giống hệt nhau

`remove(trip)` xóa phần tử đầu tiên bằng `trip`, không xóa theo vị trí. Tuy nhiên, hai tuple giống hệt nhau có cùng trạng thái. Nếu chúng là `"CANCELLED"`, vòng lặp trên `list(done)` sẽ gặp mỗi bản sao một lần và mỗi lần `remove` xóa một bản sao còn lại. Vì thế số cuốc hủy và danh sách cuốc còn lại vẫn đúng.

Bản nhanh không xóa phần tử. Nó duyệt từng tuple và kiểm tra trực tiếp `trip[1] == "CANCELLED"`, nên mỗi lần xuất hiện được tính đúng một lần, kể cả tuple trùng hoàn toàn.

## 4. Thiết kế `summary_fast`

1. Duyệt `trips` từ trái sang phải: nếu trạng thái là `"CANCELLED"` thì tăng biến đếm; ngược lại cộng tiền và tăng số cuốc hoàn thành.
2. Tính số mã cần lấy theo ngữ nghĩa `latest[:top]`: nếu `top >= 0` thì lấy tối đa `top`; nếu `top < 0` thì lấy `max(0, số_cuốc_DONE + top)`.
3. Duyệt `trips` bằng chỉ số từ cuối về đầu. Gặp trạng thái khác `"CANCELLED"` thì `append` mã vào `latest`, dừng khi đủ số lượng.
4. Trả về `(total, cancelled, latest)`.

Cách này không tạo bản sao toàn bộ `trips`, không xóa/chèn đầu list và không nối list. Đọc ngược bằng chỉ số giúp mã mới nhất được thêm trước.

## 5. Độ phức tạp

Gọi `k` là số mã thực tế được trả về (`k <= m`).

| Bản | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `summary_slow` | O(n²) | O(n) |
| `summary_fast` | O(n + k), tức O(n) | O(k), tối đa O(n) |

Bộ nhớ phụ không tính list `trips` đầu vào. `summary_fast` chỉ tạo list kết quả `latest`; khi `top = 3`, list này chỉ chứa tối đa 3 mã, không phụ thuộc việc đầu vào có 2.000 hay 200.000 cuốc.

## Nghiên cứu mở rộng: `tracemalloc`

`tracemalloc` theo dõi các vùng nhớ được cấp phát bởi Python. Sau `tracemalloc.start()`, gọi `get_traced_memory()` sẽ nhận `(current, peak)`: bộ nhớ đang được theo dõi tại thời điểm gọi và mức đỉnh kể từ khi bắt đầu hoặc reset đỉnh. Trong `nghien_cuu.py`, dữ liệu đầu vào được tạo trước khi bật theo dõi; do đó số đo tập trung vào bộ nhớ phụ phát sinh khi chạy hàm.

Lệnh chạy: `python nghien_cuu.py`.

### Số đo mẫu

- **Python:** 3.13.5
- **Máy đo:** Linux x86_64, glibc 2.41 (môi trường thực thi của lần đo này)
- **Thiết lập:** `top = 3`; mỗi hàm được đo một lần bằng `timeit`; bộ nhớ đỉnh đo riêng bằng `tracemalloc`.

| n | Thời gian chậm (s) | Thời gian nhanh (s) | Bộ nhớ đỉnh chậm (KB) | Bộ nhớ đỉnh nhanh (KB) |
|---:|---:|---:|---:|---:|
| 2.000 | 0.009345 | 0.000093 | 31.84 | 0.24 |
| 4.000 | 0.035025 | 0.000176 | 62.66 | 0.24 |
| 8.000 | 0.144766 | 0.000437 | 125.16 | 0.24 |

Khi `n` gấp đôi, thời gian bản chậm tăng khoảng 3.75 lần rồi 4.13 lần, gần xu hướng O(n²). Bản nhanh tăng khoảng 1.89 lần rồi 2.47 lần; ở kích thước nhỏ, sai số đo và chi phí cố định khiến tỷ lệ chưa đúng 2 tuyệt đối, nhưng xu hướng gần O(n). Bộ nhớ đỉnh bản chậm gần gấp đôi theo `n` vì tạo nhiều list tạm có kích thước tăng dần. Bản nhanh gần như không đổi trong phép đo này vì chỉ trả về tối đa 3 mã.

### Giải thích gửi nhóm sản phẩm

Bản cũ thực hiện nhiều thao tác phải sao chép hoặc dịch list, khiến thời gian tăng gần theo bình phương số cuốc. Khi dữ liệu tăng gấp đôi, thời gian đo của bản cũ tăng khoảng bốn lần. Bản mới chỉ duyệt dữ liệu hai lượt và đọc ngược để lấy các mã gần nhất, nên thời gian tăng gần tuyến tính; với `top = 3`, bộ nhớ phụ đo được gần như cố định. Vì vậy bản mới phù hợp hơn với báo cáo tháng 200.000 cuốc. Số đo phụ thuộc máy và phiên bản Python, nên nhóm cần chạy lại `nghien_cuu.py` trên môi trường triển khai để xác nhận ngưỡng 1 giây.

### Nguồn đã đọc

1. Python Software Foundation, tài liệu `tracemalloc`: https://docs.python.org/3/library/tracemalloc.html
2. Python Software Foundation, tài liệu `timeit`: https://docs.python.org/3/library/timeit.html
