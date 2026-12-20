# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

Quy ước: `logins` là `list[tuple[str, str]]`; mỗi tuple gồm `(mã tài khoản, mã thiết bị)`. `limit` là số nguyên. Trước khi so sánh, cả hai mã được chuẩn hóa bằng `strip().upper()`.

| Hàm | Đầu vào | Kết quả khi dữ liệu hợp lệ | Cách xử lý các bẫy |
|---|---|---|---|
| `shared_devices(logins, limit)` | `logins`: list các tuple `(str, str)`; `limit`: int | `dict[str, list[str]]`, khóa là thiết bị, giá trị là danh sách tài khoản khác nhau theo thứ tự gặp lần đầu. Chỉ giữ thiết bị có số tài khoản `>= limit`. | Đăng nhập trùng trên cùng thiết bị không thêm lần hai (Bẫy 1). Chuẩn hóa chữ hoa và khoảng trắng trước khi tạo khóa (Bẫy 2). Tài khoản trên nhiều thiết bị được tính riêng trong từng thiết bị (Bẫy 3). `limit < 2` hoặc không phải số nguyên hợp lệ thì ném `ValueError("Ngưỡng phải từ 2 trở lên")`; nhật ký rỗng trả `{}` (Bẫy 4). Duyệt một lượt, dùng set để đáp ứng dữ liệu lớn (Bẫy 5). |
| `suspicious_accounts(logins, limit)` | Cùng kiểu đầu vào với `shared_devices` | `list[str]`: tài khoản thuộc các thiết bị đáng ngờ, mỗi tài khoản chỉ một lần. Thứ tự là thứ tự duyệt thiết bị và tài khoản trong kết quả `shared_devices`. | Kế thừa chuẩn hóa, loại đăng nhập trùng và kiểm tra `limit` từ `shared_devices`. Dùng thêm set để tài khoản có mặt trên nhiều thiết bị đáng ngờ cũng chỉ xuất hiện một lần. Nhật ký rỗng trả `[]`. `limit` sai ném cùng `ValueError`. |
| `alert_lines(logins, limit)` | Cùng kiểu đầu vào với `shared_devices` | `list[str]`: mỗi thiết bị đáng ngờ tạo một dòng `Thiết bị ...: ... tài khoản (...)`. | Kế thừa việc chuẩn hóa, loại trùng và kiểm tra ngưỡng. Nếu không có thiết bị đáng ngờ (kể cả nhật ký rỗng), trả đúng `['Không có thiết bị đáng ngờ']`. `limit` sai ném cùng `ValueError`. |

## 2. Chạy tay `shared_devices(logins, 3)`

Nhật ký theo đề bài có 9 lượt. Trong bảng:

- `A` là `accounts_by_device`: dict thiết bị -> list tài khoản đã gặp lần đầu trên thiết bị đó.
- `P` là `seen_pairs`: set các tuple `(tài khoản, thiết bị)` đã được ghi nhận. Set chỉ dùng để kiểm tra trùng, không dùng để quyết định thứ tự xuất kết quả.

| Lượt | Cặp sau chuẩn hóa | `A` sau lượt đăng nhập | Các cặp có trong `P` sau lượt đăng nhập |
|---:|---|---|---|
| 1 | `(KH001, DEV-A1)` | `{DEV-A1: [KH001]}` | `{(KH001, DEV-A1)}` |
| 2 | `(KH002, DEV-B7)` | `{DEV-A1: [KH001], DEV-B7: [KH002]}` | `{(KH001, DEV-A1), (KH002, DEV-B7)}` |
| 3 | `(KH003, DEV-A1)` | `{DEV-A1: [KH001, KH003], DEV-B7: [KH002]}` | `{(KH001, DEV-A1), (KH002, DEV-B7), (KH003, DEV-A1)}` |
| 4 | `(KH001, DEV-A1)` | Không đổi: `{DEV-A1: [KH001, KH003], DEV-B7: [KH002]}` | Không đổi; cặp `(KH001, DEV-A1)` đã có trong set nên bị bỏ qua. |
| 5 | `(KH004, DEV-A1)` | `{DEV-A1: [KH001, KH003, KH004], DEV-B7: [KH002]}` | Thêm `(KH004, DEV-A1)`. |
| 6 | `(KH005, DEV-C3)` | `{DEV-A1: [KH001, KH003, KH004], DEV-B7: [KH002], DEV-C3: [KH005]}` | Thêm `(KH005, DEV-C3)`. |
| 7 | `(KH002, DEV-C3)` | `{DEV-A1: [KH001, KH003, KH004], DEV-B7: [KH002], DEV-C3: [KH005, KH002]}` | Thêm `(KH002, DEV-C3)`. Đây là cặp mới vì thiết bị khác `DEV-B7`. |
| 8 | `(KH006, DEV-B7)` | `{DEV-A1: [KH001, KH003, KH004], DEV-B7: [KH002, KH006], DEV-C3: [KH005, KH002]}` | Thêm `(KH006, DEV-B7)`. |
| 9 | `(KH005, DEV-B7)` | `{DEV-A1: [KH001, KH003, KH004], DEV-B7: [KH002, KH006, KH005], DEV-C3: [KH005, KH002]}` | Thêm `(KH005, DEV-B7)`. |

Kết thúc lượt 9, lọc các thiết bị có ít nhất 3 tài khoản: `DEV-A1` có 3 tài khoản, `DEV-B7` có 3 tài khoản, còn `DEV-C3` chỉ có 2 nên bị loại. Kết quả giữ nguyên thứ tự thiết bị xuất hiện lần đầu:

```python
{
    "DEV-A1": ["KH001", "KH003", "KH004"],
    "DEV-B7": ["KH002", "KH006", "KH005"]
}
```

## 3. Cấu trúc dữ liệu và khóa tuple

Dùng hai cấu trúc chính:

- `accounts_by_device` là dict, ánh xạ mã thiết bị đã chuẩn hóa tới list tài khoản. Dict giữ thứ tự thêm khóa; list giữ thứ tự thêm tài khoản. Nhờ vậy kết quả ổn định theo nhật ký đầu vào.
- `seen_pairs` là set chứa khóa `(account, device)`. Trước khi thêm tài khoản vào list, kiểm tra cặp này đã có trong set chưa. Nếu chưa có thì thêm cặp vào set và thêm tài khoản vào list.

Khóa phải là tuple vì tuple là kiểu dữ liệu bất biến và hashable khi các phần tử của nó hashable. Vì vậy tuple có thể làm phần tử của set. List có thể thay đổi nội dung nên không hashable, không thể dùng trực tiếp làm phần tử set hoặc khóa dict; dùng list sẽ gây lỗi `TypeError: unhashable type: 'list'`.

Cần dùng cả tài khoản lẫn thiết bị trong khóa. Ví dụ `(KH002, DEV-B7)` và `(KH002, DEV-C3)` là hai cặp khác nhau: cùng một tài khoản xuất hiện trên hai thiết bị thì phải được tính một lần ở mỗi thiết bị. Việc loại trùng chỉ áp dụng cho cùng một cặp tài khoản-thiết bị.

## 4. So sánh kiểm tra đăng nhập lại bằng list và set

Giả sử một thiết bị đã có `m` tài khoản khác nhau:

| Cách kiểm tra | Chi phí trung bình cho một lần kiểm tra | Lý do |
|---|---:|---|
| `account in accounts_of[device]` với list | `O(m)` | Python phải lần lượt so sánh với các phần tử trong list cho tới khi tìm thấy hoặc hết list. |
| `(account, device) in seen_pairs` với set | `O(1)` trung bình | Set tra cứu theo giá trị băm; không cần quét lần lượt `m` tài khoản. |

Nếu nhiều lượt đăng nhập thuộc cùng một thiết bị, kiểm tra bằng list có thể tốn tổng cộng `O(n²)` trong trường hợp tăng dần số tài khoản. Dùng set giúp tổng thời gian xử lý kỳ vọng là `O(n)` cho `n` lượt đăng nhập, với giả định thao tác băm/tra cứu set trung bình `O(1)`. Trường hợp va chạm băm bất lợi có thể chậm hơn, nhưng không phải trường hợp trung bình.

## 5. Vì sao kiểm tra `limit` ở đầu hàm?

`limit` là điều kiện nghiệp vụ bắt buộc. Kiểm tra ngay đầu `shared_devices` có ba lợi ích:

1. Ngưỡng sai luôn tạo đúng `ValueError("Ngưỡng phải từ 2 trở lên")`, kể cả khi `logins` rỗng.
2. Không tốn thời gian chuẩn hóa và duyệt nhật ký khi tham số đã không hợp lệ.
3. Không tạo ra kết quả trung gian dựa trên một ngưỡng không hợp lệ.

Hai hàm còn lại gọi `shared_devices`, nên cũng nhận được cùng quy tắc kiểm tra mà không phải viết lặp lại.

## 6. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được tính từ quy tắc nghiệp vụ trước khi chạy. Kết quả chạy thật lấy từ chương trình đã hoàn thiện; sáu bài kiểm thử được cung cấp trong `test_thiet_bi_chung.py` cũng đã chạy thành công.

| # | Đầu vào / trường hợp thử | Kết quả mong đợi | Kết quả chạy thật |
|---:|---|---|---|
| 1 | Nhật ký kịch bản mẫu, gọi `shared_devices(logins, 3)` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` | Khớp hoàn toàn. Thứ tự thiết bị và tài khoản đúng như mong đợi. |
| 2 | `[('KH1','D'), ('KH1','D'), ('kh1','d '), ('KH2','D')]`, `limit=2` | `{"D": ["KH1", "KH2"]}`; ba lượt đầu chỉ là một cặp sau chuẩn hóa. | `{'D': ['KH1', 'KH2']}` — khớp. |
| 3 | `[('KH1','D1'), ('KH2','D1'), ('KH1','D2'), ('KH3','D2')]`, gọi `suspicious_accounts(..., 2)` | `['KH1', 'KH2', 'KH3']`; `KH1` chỉ xuất hiện một lần dù ở cả hai thiết bị đáng ngờ. | `['KH1', 'KH2', 'KH3']` — khớp. |
| 4 | Gọi với `limit` lần lượt là `1`, `0`, `-3` | Cả ba trường hợp đều ném `ValueError: Ngưỡng phải từ 2 trở lên`. | Cả ba lần đều ném đúng `ValueError` và thông báo yêu cầu. |
| 5 | `logins=[]`, `limit=2`; kiểm tra cả ba hàm | `shared_devices -> {}`, `suspicious_accounts -> []`, `alert_lines -> ['Không có thiết bị đáng ngờ']`. | Cả ba kết quả khớp. |
| 6 | `[('KH1','D1'), ('KH2','D2')]`, gọi `alert_lines(..., 2)` | Không thiết bị nào có đủ 2 tài khoản; trả `['Không có thiết bị đáng ngờ']`. | `['Không có thiết bị đáng ngờ']` — khớp. |
| 7 | 400.000 lượt đăng nhập tạo từ 200.000 cặp duy nhất lặp lại hai lần, 50.000 thiết bị; `limit=4` | Có 50.000 thiết bị trong kết quả; `DEV00007` có `['KH000007', 'KH050007', 'KH100007', 'KH150007']`. Hoàn tất trong 3 giây. | Test dữ liệu lớn trong pytest đạt; kết quả có 50.000 thiết bị và danh sách `DEV00007` đúng. Toàn bộ 6 test chạy trong `0.57s` trên môi trường kiểm thử này. |

## 7. Độ phức tạp

Ký hiệu:

- `n`: số lượt đăng nhập trong `logins`.
- `p`: số cặp tài khoản-thiết bị khác nhau sau chuẩn hóa (`p <= n`).
- `d`: số thiết bị khác nhau.
- `k`: tổng số cặp tài khoản-thiết bị thuộc các thiết bị được giữ lại.
- `u`: số tài khoản khác nhau trong kết quả đáng ngờ.

Các độ phức tạp dưới đây là kỳ vọng/trung bình của thao tác dict và set; xem độ dài mã tài khoản, mã thiết bị là bị chặn để trình bày theo số lượt đăng nhập.

| Hàm | Thời gian | Bộ nhớ phụ / trung gian | Lý do |
|---|---:|---:|---|
| `shared_devices` | `O(n)` trung bình | `O(p + d)`, tối đa `O(n)` | Duyệt `n` lượt; tra cứu/thêm tuple trong set trung bình `O(1)`. Dict chứa `d` thiết bị và các list chứa tổng cộng `p` tài khoản theo từng thiết bị. Bước lọc duyệt các thiết bị một lần. |
| `suspicious_accounts` | `O(n + k)` trung bình, rút gọn `O(n)` | `O(p + d + u)`, tối đa `O(n)` | Gọi `shared_devices` tốn `O(n)`, sau đó duyệt tối đa `k <= p <= n` tài khoản-cặp; set `seen_accounts` loại tài khoản lặp trung bình `O(1)`. |
| `alert_lines` | `O(n + L)` trung bình, với `L` là tổng số ký tự cần ghép vào các dòng | `O(p + d + L)`, tối đa tuyến tính theo kích thước đầu vào và đầu ra | Gọi `shared_devices` tốn `O(n)`, sau đó duyệt các thiết bị đáng ngờ và ghép tên tài khoản thành chuỗi. Nếu độ dài mã bị chặn thì `L = O(n)`, do đó thời gian là `O(n)`. |

**Kết luận:** Giải pháp dùng set các tuple để loại cặp đăng nhập trùng trong thời gian trung bình `O(1)` mỗi lượt, dict và list để bảo toàn thứ tự. Vì vậy `shared_devices` xử lý kỳ vọng `O(n)` thay vì phải quét list tài khoản của từng thiết bị ở mỗi lượt đăng nhập.
