"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    # Kỹ thuật hai con trỏ: duyệt một lượt O(n), không dịch phần tử
    write_idx = 0
    for read_idx in range(len(orders)):
        if not is_cancelled(orders[read_idx][1]):
            orders[write_idx] = orders[read_idx]
            write_idx += 1
    removed_count = len(orders) - write_idx
    # Cắt phần thừa ở đuôi tại chỗ, giữ nguyên tham chiếu list ban đầu
    del orders[write_idx:]
    return removed_count


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    total = len(orders)
    if k >= total:
        return 0
    if k <= 0:
        del orders[:]
        return total
    # Dời k đơn cuối lên đầu tại chỗ O(k); vì i < drop_count + i nên không ghi đè đơn chưa dời
    drop_count = total - k
    for i in range(k):
        orders[i] = orders[drop_count + i]
    del orders[k:]
    return drop_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled_count = remove_cancelled(orders)
    dropped_count = keep_last(orders, k)
    return f"Đã xóa {cancelled_count} đơn hủy, bỏ {dropped_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])
