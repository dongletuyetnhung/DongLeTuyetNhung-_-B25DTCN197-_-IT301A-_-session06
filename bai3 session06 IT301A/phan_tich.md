# Phân tích lỗi: hàng chờ đặt xe tại sân bay

## 1. Chạy tay kịch bản với mã hiện tại

| Thao tác | Nội dung hàng sau thao tác | Kết quả trả về |
|---|---|---|
| join YC01..YC04 | ["YC01", "YC02", "YC03", "YC04"] | None |
| serve() lần 1 | ["YC01", "YC02", "YC03"] | "YC04" |
| serve() lần 2 | ["YC01", "YC02"] | "YC03" |
| position("YC04") | ["YC01", "YC02"] | Lỗi ValueError: 'YC04' is not in list |

Thao tác làm sai thứ tự:
Phương thức serve() dùng self._items.pop() (lấy phần tử ở cuối danh sách) thay vì lấy phần tử ở đầu danh sách, làm biến hàng chờ FIFO (vào trước ra trước) thành ngăn xếp LIFO (vào sau ra trước). Ngoài ra serve() không kiểm tra hàng rỗng nên sẽ báo IndexError khi gọi trên hàng trống.

## 2. serve đúng; Big-O; hàng 300 và 200.000 người
Sửa serve() bằng cách kiểm tra hàng rỗng trước, sau đó lấy và xóa phần tử đầu tiên bằng self._items.pop(0):
if not self._items:
    return None
return self._items.pop(0)

- Thao tác self._items.pop(0) có độ phức tạp thời gian là O(n), vì sau khi lấy phần tử ở chỉ số 0, Python phải dịch chuyển toàn bộ n - 1 tham chiếu phía sau sang trái một vị trí.
- Với hàng 300 người (giờ cao điểm tại sân bay): 300 phần tử là rất nhỏ, thao tác pop(0) chạy gần như tức thì (vài micro-giây), màn hình quầy hoạt động mượt và không bị sập.
- Với hàng 200.000 người: mỗi lần phục vụ phải dồn tối đa ~200.000 tham chiếu; nếu phục vụ hết 200.000 lượt liên tiếp thì tổng chi phí là O(n^2), gây chậm trễ rõ rệt (mất vài giây đến hàng chục giây), khi đó cần dùng collections.deque với popleft() để đạt O(1).

## 3. position: vì sao nhỏ hơn một; mã không có
- Chỉ số của list trong Python đánh số từ 0, còn số thứ tự xếp hàng thông báo cho hành khách tính từ 1 (người đứng đầu hàng ở chỉ số 0 tương ứng vị trí 1), nên self._items.index(code) trả về giá trị nhỏ hơn thực tế 1 đơn vị.
- Khi code không có trong hàng, self._items.index(code) ném ngoại lệ ValueError thay vì trả về None. Cần kiểm tra code in self._items trước (hoặc bắt ValueError) rồi trả về self._items.index(code) + 1.

## 4. cancel
- Ở mã gốc, self._items.remove(code) báo ValueError khi code không tồn tại trong hàng (chưa từng đặt hoặc đã được phục vụ/đã hủy trước đó).
- Để trả về False khi không có mã đó, kiểm tra điều kiện if code not in self._items: return False trước khi gọi self._items.remove(code) rồi trả về True.

## 5. Số phần tử phải xét trong trường hợp xấu nhất
- Với position(code): kiểm tra code in self._items duyệt tối đa n phần tử và self._items.index(code) duyệt tối đa n phần tử, tổng cộng xét tối đa 2n phần tử (vẫn thuộc O(n), khi mã nằm ở cuối hàng hoặc không có trong hàng). Nếu chỉ dùng try ... except ValueError bao quanh self._items.index(code) + 1 thì chỉ duyệt tối đa n phần tử.
- Với cancel(code): kiểm tra code not in self._items duyệt tối đa n phần tử và self._items.remove(code) duyệt tối đa n phần tử kèm dồn mảng, tổng cộng xét tối đa 2n phần tử (O(n)) trong trường hợp xấu nhất (mã ở cuối hàng hoặc không tồn tại).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Hàng rỗng: serve(), position("YC01"), cancel("YC01"), size() | serve() -> None, position -> None, cancel -> False, size -> 0 | Đạt (trả về None, None, False, 0, không lỗi) |
| Hủy mã không có: hàng ["YC01", "YC02"], gọi cancel("YC09") | False, hàng giữ nguyên ["YC01", "YC02"] | Đạt (trả về False, size vẫn bằng 2) |
| Mã đứng đầu: hàng ["YC01", "YC02", "YC03"], position("YC01"), cancel("YC01") | position -> 1, cancel -> True, hàng còn ["YC02", "YC03"] | Đạt (vị trí 1, hủy thành công, YC02 lên đầu) |
| Mã đứng cuối: hàng ["YC01", "YC02", "YC03"], position("YC03"), cancel("YC03") | position -> 3, cancel -> True, hàng còn ["YC01", "YC02"] | Đạt (vị trí 3, hủy thành công, size còn 2) |
