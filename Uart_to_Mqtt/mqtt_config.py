import paho.mqtt.client as mqtt

#Tham số cấu hình broker
MQTT_BROKER = "test.mosquitto.org"
MQTT_PORT = 1883
MQTT_TOPIC = "farmbot/state"

#Khởi tạo mqtt client để nhận tín hiệu
def create_mqtt_client():
    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("✅ MQTT kết nối thành công")
        else:
            print(f"❌ Lỗi MQTT: {rc}")

    client = mqtt.Client()
    client.on_connect = on_connect

    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
        return client
    except Exception as e:
        print(f"❌ Lỗi kết nối MQTT: {e}")
        exit(1)
