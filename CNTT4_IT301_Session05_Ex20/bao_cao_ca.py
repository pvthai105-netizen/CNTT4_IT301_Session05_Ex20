"""Báo cáo cuối ca của tài xế GrabBike: bản cũ chạy rất chậm cần tối ưu."""


def summary_slow(trips, top):
    """Có sẵn. Bản cũ đang chạy. trips: list các bộ (mã cuốc, trạng thái, tiền); trả về (tổng tiền các cuốc DONE, số cuốc hủy, list mã top cuốc DONE mới nhất trước)."""
    done = []
    for trip in trips:
        done = done + [trip]                    # giữ toàn bộ rồi lọc sau
    cancelled = 0
    for trip in list(done):
        if trip[1] == "CANCELLED":
            done.remove(trip)
            cancelled += 1
    total = 0
    queue = list(done)
    while queue:
        total += queue.pop(0)[2]
    latest = []
    for trip in done:
        latest.insert(0, trip[0])
    return total, cancelled, latest[:top]

def summary_fast(trips, top):
    """Trả về kết quả như summary_slow nhưng không sửa trips."""
    total = 0
    cancelled = 0
    done_count = 0

    for trip in trips:
        if trip[1] == "CANCELLED":
            cancelled += 1
        else:
            total += trip[2]
            done_count += 1

    if top >= 0:
        limit = min(top, done_count)
    else:
        limit = max(0, done_count + top)

    latest = []
    for i in range(len(trips) - 1, -1, -1):
        trip = trips[i]
        if trip[1] != "CANCELLED":
            if len(latest) >= limit:
                break
            latest.append(trip[0])
    return total, cancelled, latest



def shift_report(trips, top):
    """Tạo một dòng báo cáo cuối ca."""
    total, cancelled, latest = summary_fast(trips, top)
    total_text = f"{total:,}".replace(",", ".")
    nearest = ", ".join(latest) if latest else "(không có)"
    return f"Thu {total_text}đ, hủy {cancelled} cuốc, gần nhất: {nearest}"

if __name__ == "__main__":
    shift = [("BK1", "DONE", 25000), ("BK2", "CANCELLED", 0), ("BK3", "DONE", 32000),
             ("BK4", "DONE", 18000), ("BK5", "CANCELLED", 0)]
    print(summary_slow(shift, 2))
    print(summary_fast(shift, 2))
    print(shift_report(shift, 2))
    print(shift_report([], 3))
    month = [(f"BK{k}", "CANCELLED" if k % 7 == 0 else "DONE", 20000 + k % 5 * 1000) for k in range(200000)]
    print(shift_report(month, 3))
