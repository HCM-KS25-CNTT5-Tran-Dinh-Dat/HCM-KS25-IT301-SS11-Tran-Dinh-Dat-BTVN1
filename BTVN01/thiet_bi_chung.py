"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    # Kiểm tra ngưỡng trước khi duyệt dữ liệu để mọi đầu vào không hợp lệ
    # đều nhận cùng một thông báo, kể cả khi nhật ký rỗng.
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    accounts_by_device = {}
    seen_pairs = set()

    for account, device in logins:
        # Chuẩn hóa trước khi so sánh để loại bỏ khác biệt chữ hoa/chữ thường
        # và khoảng trắng ở hai đầu chuỗi.
        account = account.strip().upper()
        device = device.strip().upper()

        pair = (account, device)

        # Tra cứu set có chi phí trung bình O(1), tránh quét list tài khoản
        # của thiết bị (có thể tốn O(m) cho mỗi lượt đăng nhập).
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            accounts_by_device.setdefault(device, []).append(account)

    # Dict giữ thứ tự thêm khóa; list giữ thứ tự tài khoản gặp lần đầu.
    # Vì vậy lọc theo ngưỡng vẫn bảo toàn thứ tự ổn định của kết quả.
    result = {}
    for device, accounts in accounts_by_device.items():
        if len(accounts) >= limit:
            result[device] = accounts

    return result


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    devices = shared_devices(logins, limit)
    result = []
    seen_accounts = set()

    # Duyệt thiết bị và tài khoản theo thứ tự đã được shared_devices bảo toàn.
    # Set giúp một tài khoản xuất hiện trên nhiều thiết bị chỉ được thêm một lần.
    for accounts in devices.values():
        for account in accounts:
            if account not in seen_accounts:
                seen_accounts.add(account)
                result.append(account)

    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    devices = shared_devices(logins, limit)

    if not devices:
        return ["Không có thiết bị đáng ngờ"]

    lines = []
    for device, accounts in devices.items():
        account_text = ", ".join(accounts)
        lines.append(
            f"Thiết bị {device}: {len(accounts)} tài khoản ({account_text})"
        )

    return lines


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)
