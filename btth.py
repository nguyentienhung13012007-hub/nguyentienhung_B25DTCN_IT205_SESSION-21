import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)


def show_devices(devices: list):
    """Hàm xử lý hiển thị: Nhận vào danh sách thiết bị để duyệt và in bảng dữ liệu.

    Không trả về giá trị.
    """
    if not devices:
        print("\n[THÔNG BÁO] Hệ thống trống. Chưa có thiết bị nào được giám sát.")
        return

    print("\n" + "=" * 85)
    print(
        f"{'Mã TB':<10} | {'Vị trí xưởng':<25} | {'Chỉ số cũ':<12} | {'Chỉ số mới':<12} | {'Trạng thái':<12}"
    )
    print("-" * 85)
    for dev in devices:
        print(
            f"{dev['id']:<10} | {dev['location']:<25} | {dev['old_index']:<12} | {dev['new_index']:<12} | {dev['status']:<12}"
        )
    print("=" * 85 + "\n")


def update_indices(devices: list):
    """Hàm xử lý cập nhật chỉ số: Kiểm tra sự tồn tại của mã định danh và cập nhật

    chỉ số trực tiếp sau khi validate dữ liệu.
    """
    print("\n--- CẬP NHẬT CHỈ SỐ ĐIỆN TIÊU HAO ---")
    device_id = input("Nhập Mã thiết bị: ").strip()

    device = next((d for d in devices if d["id"] == device_id), None)
    if not device:
        print(f"[ERR-E01] Không tìm thấy mã thiết bị '{device_id}' trong hệ thống!")
        return

    while True:
        try:
            old_idx = float(input("Nhập Chỉ số cũ: "))
            if old_idx < 0:
                print("Chỉ số phải là số lớn hơn hoặc bằng 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("[LỖI] Định dạng số không hợp lệ. Vui lòng nhập lại.")

    while True:
        try:
            new_idx = float(input("Nhập Chỉ số mới: "))
            if new_idx < 0:
                print("Chỉ số phải là số lớn hơn hoặc bằng 0. Vui lòng nhập lại.")
                continue
            if new_idx < old_idx:
                print(
                    f"[ERR-E02] Chỉ số mới không được nhỏ hơn chỉ số cũ ({old_idx}). Vui lòng nhập lại."
                )
                continue
            break
        except ValueError:
            print("[LỖI] Định dạng số không hợp lệ. Vui lòng nhập lại.")

    device["old_index"] = old_idx
    device["new_index"] = new_idx
    print(f"[THÀNH CÔNG] Đã cập nhật chỉ số cho thiết bị {device_id}.\n")


def activate_overload_warning(devices: list):
    """Hàm xử lý kích hoạt cảnh báo: Tìm kiếm thiết bị theo mã và chuyển trạng thái

    sang Overload nếu đạt điều kiện tiêu thụ > 5000 kWh.
    """
    print("\n--- KÍCH HOẠT TRẠNG THÁI CẢNH BÁO QUÁ TẢI ---")
    device_id = input("Nhập mã thiết bị cần duyệt cảnh báo: ").strip()

    device = next((d for d in devices if d["id"] == device_id), None)

    if not device:
        print(f"[ERR-E01] Không tìm thấy mã thiết bị '{device_id}' trong hệ thống!")
        return

    if device["status"] == "Overload":
        print(f"[ERR-E04] Thiết bị {device_id} đã ở trạng thái quá tải từ trước!")
        return

    consumption = device["new_index"] - device["old_index"]

    if consumption > 5000:
        device["status"] = "Overload"
        print(f"[THÀNH CÔNG] Kích hoạt trạng thái Overload cho thiết bị {device_id}.")
        logging.warning(
            f"Thiết bị {device_id} tại {device['location']} vượt ngưỡng tiêu thụ an toàn! (Tiêu thụ: {consumption} kWh)"
        )
    else:
        print(
            f"[THÔNG BÁO] Thiết bị {device_id} hoạt động bình thường. Mức tiêu thụ ({consumption} kWh) chưa vượt ngưỡng 5,000 kWh."
        )


def calculate_energy_financials(devices: list) -> tuple:
    """Hàm xử lý tính toán tài chính: Chỉ làm nhiệm vụ tính toán và return về một

    Tuple chứa 3 giá trị gồm: (tổng lượng điện tiêu thụ, phần trăm chiết khấu, tổng

    tiền sau chiết khấu)
    """
    base_price = 3000   
    total_consumption = 0

    for dev in devices:
        consumption = dev["new_index"] - dev["old_index"]
        if consumption > 0:
            total_consumption += consumption

    if total_consumption >= 50000:
        discount_rate = 0.03
    else:
        discount_rate = 0.0

    total_money_before_discount = total_consumption * base_price
    discount_amount = total_money_before_discount * discount_rate
    total_money_after_discount = total_money_before_discount - discount_amount

    return (total_consumption, discount_rate * 100, total_money_after_discount)


def main():
    """Hàm điều phối chính: Chứa vòng lặp menu while True, tiếp nhận lựa chọn và gọi

    hàm xử lý.
    """
    devices = [
        {
            "id": "M01",
            "location": "Mechanical Shop A",
            "old_index": 1200.0,
            "new_index": 4500.0,
            "status": "Normal",
        },
        {
            "id": "M02",
            "location": "Assembly Line B",
            "old_index": 2300.0,
            "new_index": 8500.0,
            "status": "Overload",
        },
        {
            "id": "M03",
            "location": "Packaging Room C",
            "old_index": 1000.0,
            "new_index": 52000.0,
            "status": "Normal",
        },
    ]

    while True:
        print("\n" + "*" * 40)
        print(" SMART ENERGY MONITOR - PHÒNG CƠ ĐIỆN ")
        print("*" * 40)
        print("1. Xem danh sách thiết bị giám sát")
        print("2. Cập nhật chỉ số điện tiêu thụ")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        print("*" * 40)

        try:
            choice = int(input("Nhập lựa chọn của bạn (1-5): "))
        except ValueError:
            print("[LỖI] Lựa chọn không hợp lệ! Vui lòng nhập một số từ 1 đến 5.")
            continue

        if choice == 1:
            show_devices(devices)
        elif choice == 2:
            update_indices(devices)
        elif choice == 3:
            activate_overload_warning(devices)
        elif choice == 4:
            total_con, discount, total_money = calculate_energy_financials(devices)
            print("\n" + "-" * 50)
            print(" BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG TOÀN NHÀ MÁY ")
            print("-" * 50)
            print(f"- Tổng lượng điện tiêu thụ thực tế : {total_con:,.1f} kWh")
            print(f"- Phần trăm chiết khấu áp dụng    : {discount:.0f}%")
            print(f"- Tổng tiền điện sau chiết khấu    : {total_money:,.0f} VND")
            print("-" * 50)
        elif choice == 5:
            print("\n[TẠM BIỆT] Cảm ơn bạn đã sử dụng Smart Energy Monitor system. Goodbye!")
            break
        else:
            print("[CẢNH BÁO] Lựa chọn nằm ngoài phạm vi 1-5. Vui lòng chọn lại.")


if __name__ == "__main__":
    main()         