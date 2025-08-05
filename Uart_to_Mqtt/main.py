import time
import json
from uart import UART
from mqtt_config import create_mqtt_client, MQTT_TOPIC
from csv import log_to_csv

uart = UART('/dev/serial0', 9600)
if not uart.connect():
    exit("⛔ Không thể kết nối UART")

client = create_mqtt_client()

print("🚀 Sẵn sàng nhận UART + gửi MQTT + log CSV...\n")

try:
    while True:
        raw = uart.receive_data()
        if raw:
            print(f"📨 UART: {raw}")
            try:
                if '=' in raw:
                    parts = raw.split(';')
                    x = int(parts[0].split('=')[1].strip())
                    y = int(parts[1].split('=')[1].strip())
                elif ',' in raw:
                    x, y = map(int, raw.split(','))
                elif '|' in raw:
                    x, y = map(int, raw.split('|'))
                else:
                    raise ValueError("Dữ liệu không đúng định dạng")

                payload = {
                    "x": x,
                    "y": y,
                    "state": "Đang chạy"
                }

                client.publish(MQTT_TOPIC, json.dumps(payload))
                print(f"📡 Đã gửi MQTT: {payload}")
                log_to_csv(x, y, payload["state"])
                print("📝 Đã ghi CSV")

            except Exception as e:
                print(f"⚠️ Dữ liệu lỗi: {raw} ({e})")

        time.sleep(0.3)

except KeyboardInterrupt:
    print("🛑 Đã dừng.")
    client.loop_stop()
    client.disconnect()
