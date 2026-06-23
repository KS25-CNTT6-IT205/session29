from abc import ABC, abstractmethod

# --- Lớp Trừu Tượng ---
class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        if not self.validate_device_code(device_code):
            raise ValueError("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
        self.__device_code = device_code
        self._device_name = self._normalize_name(device_name)
        self.__operating_hours = 0.0

    @property
    def device_code(self): return self.__device_code
    
    @property
    def device_name(self): return self._device_name
    
    @property
    def operating_hours(self): return self.__operating_hours

    def add_hours(self, hours: float):
        if hours <= 0: raise ValueError("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
        self.__operating_hours += hours

    def _normalize_name(self, name: str) -> str:
        return " ".join(name.strip().upper().split())

    @abstractmethod
    def track_performance(self): pass

    @abstractmethod
    def run_diagnostic(self): pass

    @staticmethod
    def validate_device_code(code: str) -> bool:
        return isinstance(code, str) and len(code) == 10 and code.startswith("IOT")

    @classmethod
    def update_maintenance_cost(cls, new_cost: float):
        cls.base_maintenance_cost = new_cost

    def __add__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours < other.operating_hours

# --- Các Subclasses ---
class ProductionRobot(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self):
        return f"Hiệu suất OEE: {(self.completed_products / (self.operating_hours + 1) * 100):.2f}%"

    def run_diagnostic(self):
        return "Cảnh báo: Bảo dưỡng cần thiết!" if self.completed_products > 10000 else "Robot hoạt động bình thường."

class ThermalSensor(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.current_temperature = 30.0
        self.safety_threshold = 80.0

    def track_performance(self):
        return f"Biên độ nhiệt: {self.current_temperature} độ C"

    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ: {self.current_temperature} độ C / Ngưỡng: {self.safety_threshold} độ C)"
        return "Nhiệt độ ổn định."

class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code, device_name):
        ProductionRobot.__init__(self, device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self):
        return f"{ProductionRobot.track_performance(self)} | {ThermalSensor.track_performance(self)}"

    def run_diagnostic(self):
        return f"{ProductionRobot.run_diagnostic(self)} & {ThermalSensor.run_diagnostic(self)}"

# --- Duck Typing Gateways ---
class MQTTEngineGateway:
    def process_stream(self, device):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")

class ERPReportGateway:
    def process_stream(self, device):
        print("[Hệ thống ERP]: Đồng bộ chỉ số vào bảng dữ liệu doanh nghiệp...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")

def export_telemetry_data(data_gateway, device_object):
    if not hasattr(data_gateway, "process_stream"):
        raise AttributeError("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")
    data_gateway.process_stream(device_object)

# --- Main CLI ---
def main():
    devices_list = []
    current_device = None

    while True:
        print("\n===== RIKKEI SMART FACTORY IOT SIMULATOR =====")
        print("1. Đăng ký & Khởi tạo thiết bị\n2. Xem thông tin & MRO\n3. Ghi nhận vận hành\n4. Chẩn đoán kỹ thuật\n5. Kiểm kê & So sánh (Overloading)\n6. Xuất dữ liệu ngoại vi (Duck Typing)\n7. Thoát")
        
        try:
            choice = input("Chọn chức năng (1-7): ")
            if choice == "7": break
            if choice not in [str(i) for i in range(1, 7)]:
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                continue

            if choice == "1":
                t = input("Loại (1: Robot, 2: Cảm biến, 3: Hybrid): ")
                code = input("Mã (10 ký tự): ")
                name = input("Tên: ")
                if t == "1": current_device = ProductionRobot(code, name)
                elif t == "2": current_device = ThermalSensor(code, name)
                elif t == "3": current_device = HybridSmartActuator(code, name)
                devices_list.append(current_device)
                print("[Thành công]: Đăng ký thành công!")

            elif choice in ["2", "3", "4", "5", "6"]:
                if not current_device:
                    print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                    continue
                
                if choice == "2":
                    print(f"MRO: {' -> '.join([c.__name__ for c in type(current_device).__mro__])}")
                elif choice == "3":
                    hrs = float(input("Số giờ chạy mới: "))
                    current_device.add_hours(hrs)
                elif choice == "4":
                    print(current_device.run_diagnostic())
                elif choice == "6":
                    gw = MQTTEngineGateway() if input("1. MQTT, 2. ERP: ") == "1" else ERPReportGateway()
                    export_telemetry_data(gw, current_device)

        except Exception as e: print(e)

if __name__ == "__main__":
    main()