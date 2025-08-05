        # LIBRARY IMPORTS
import serial
import time
        #------------------------------------------------------------------
        # USER LIBRARY IMPORTS

        #------------------------------------------------------------------
        # DEFINE SOME CONSTANTS

        #------------------------------------------------------------------


        #DEFINE CLASS UART
class UART:
    def __init__(self, port='/dev/serial0', baudrate=9600, timeout=1):
        """
        Khởi tạo đối tượng UART.

        Args:
            port (str): Cổng serial để kết nối (ví dụ: '/dev/serial0').
            baudrate (int): Tốc độ baud của giao tiếp serial.
            timeout (int): Thời gian chờ (giây) cho hoạt động đọc serial.
        """
        self.baudrate = baudrate
        # Đảm bảo port không có khoảng trắng thừa
        self.port = port.strip()
        self.parity = serial.PARITY_NONE
        self.stopbits = serial.STOPBITS_ONE
        self.bytesize = serial.EIGHTBITS
        self.timeout = timeout
        self.serial_connection = None  # Đối tượng kết nối serial

    def setPort(self, port):
        """
        Đặt cổng cho giao tiếp UART.

        Args:
            port (str): Cổng serial mới (ví dụ: '/dev/ttyS0').
        """
        self.port = port.strip() # Đảm bảo loại bỏ khoảng trắng

    def getPort(self):
        """
        Lấy cổng hiện tại được cấu hình cho giao tiếp UART.

        Returns:
            str: Cổng serial hiện tại.
        """
        return self.port

    def connect(self):
        """
        Thiết lập kết nối đến cổng UART.
        """
        if not self.port:
            print("Lỗi: Cổng serial chưa được đặt. Sử dụng setPort() để chỉ định cổng.")
            return False
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                parity=self.parity,
                stopbits=self.stopbits,
                bytesize=self.bytesize,
                timeout=self.timeout
            )
            print(f"Đã kết nối tới {self.port} với tốc độ {self.baudrate} baud.")
            return True
        except serial.SerialException as e:
            print(f"Lỗi: Không thể kết nối tới {self.port}: {e}")
            self.serial_connection = None # Đảm bảo reset kết nối nếu thất bại
            return False

    def disconnect(self):
        """
        Đóng kết nối UART.
        """
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print(f"Đã ngắt kết nối khỏi {self.port}.")
        else:
            print("Không có kết nối đang hoạt động để ngắt.")

    def send_data(self, data):
        """
        Gửi dữ liệu qua kết nối UART.

        Args:
            data (str): Chuỗi dữ liệu cần gửi.
        """
        if not self.serial_connection or not self.serial_connection.is_open:
            print("Lỗi: Kết nối UART chưa được thiết lập hoặc đã đóng.")
            return False
        try:
            # Dữ liệu cần được mã hóa thành bytes trước khi gửi
            self.serial_connection.write(data.encode('utf-8'))
            print(f"Đã gửi: '{data}'")
            return True
        except serial.SerialException as e:
            print(f"Lỗi: Không thể gửi dữ liệu: {e}")
            return False

    def receive_data(self):
        """
        Nhận dữ liệu từ kết nối UART.
        Đọc một dòng (cho đến ký tự xuống dòng) và giải mã nó.

        Returns:
            str: Dữ liệu đã nhận và giải mã, hoặc chuỗi rỗng nếu không có dữ liệu
                 hoặc lỗi xảy ra.
        """
        if not self.serial_connection or not self.serial_connection.is_open:
            print("Lỗi: Kết nối UART chưa được thiết lập hoặc đã đóng.")
            return ""
        try:
            # Kiểm tra xem có dữ liệu trong bộ đệm nhận không
            if self.serial_connection.in_waiting > 0:
                received_bytes = self.serial_connection.readline()
                # Giải mã dữ liệu và loại bỏ ký tự trắng (như \n, \r)
                data = received_bytes.decode('utf-8').strip()
                print(f"Đã nhận thô: '{data}'")
                return data
            else:
                # print("Không có dữ liệu trong bộ đệm nhận.")
                return "" # Trả về chuỗi rỗng nếu không có dữ liệu
        except serial.SerialException as e:
            print(f"Lỗi: Không thể nhận dữ liệu: {e}")
            return ""
        except UnicodeDecodeError as e:
            print(f"Lỗi giải mã Unicode: {e}. Dữ liệu nhận được có thể không phải UTF-8 hợp lệ.")
            return ""


    def transmitPlannedListPos(self, planned_list_pos):
        """
        Truyền danh sách các vị trí đã lên kế hoạch qua UART và xử lý phản hồi.

        Args:
            planned_list_pos (list): Danh sách các tuple (x, y) đại diện cho vị trí.
                                     Ví dụ: [(1000, 3000), (2000, 4000)]
        Returns:
            bool: True nếu tất cả các vị trí được truyền thành công và nhận được phản hồi 'S',
                  False nếu nhận được 'F' hoặc có lỗi.
        """
        if not self.serial_connection or not self.serial_connection.is_open:
            print("Lỗi: Kết nối UART chưa được thiết lập hoặc đã đóng.")
            return False

        for x, y in planned_list_pos:
            data_to_send = f"{x}|{y}\n" # Thêm ký tự xuống dòng để readline() hoạt động tốt
            if not self.send_data(data_to_send):
                print(f"Không thể gửi dữ liệu cho vị trí ({x}, {y}). Dừng lại.")
                return False
            print(f"Đã gửi vị trí {data_to_send}. Đang chờ phản hồi...")
            # Đợi một chút để thiết bị kia có thời gian xử lý và phản hồi
            time.sleep(0.5)

            # Nhận phản hồi
            response = self.receive_data()

            if not response:
                print(f"Không nhận được phản hồi cho vị trí ({x}, {y}).")
                # Tùy thuộc vào logic của bạn, bạn có thể muốn thử lại hoặc dừng lại
                return False

            # Phân tích phản hồi
            parts = response.split('|')

            if len(parts) >= 1:
                status_char = parts[0].strip() # Lấy ký tự trạng thái và loại bỏ khoảng trắng

                if status_char == 'S':
                    print(f"Vị trí ({x}, {y}): Đã nhận phản hồi 'S'. Tiếp tục.")
                    # Bạn có thể xử lý các giá trị khác nếu có trong phản hồi 'S'
                    if len(parts) >= 3:
                        try:
                            val1 = int(parts[1])
                            val2 = int(parts[2])
                            print(f"  Giá trị phản hồi: {val1}, {val2}")
                        except ValueError:
                            print("  Cảnh báo: Giá trị trong phản hồi 'S' không phải số nguyên.")
                elif status_char == 'F':
                    print(f"Vị trí ({x}, {y}): Đã nhận phản hồi 'F'. DỪNG LẠI.")
                    print("Falt") # In ra "Falt" như yêu cầu
                    return False # Dừng toàn bộ quá trình nếu nhận được 'F'
                else:
                    print(f"Vị trí ({x}, {y}): Phản hồi không xác định: '{response}'.")
                    return False # Dừng lại nếu phản hồi không xác định
            else:
                print(f"Vị trí ({x}, {y}): Phản hồi không đúng định dạng: '{response}'.")
                return False # Dừng lại nếu định dạng sai

        print("Tất cả các vị trí đã được truyền và xác nhận thành công.")
        return True
        
