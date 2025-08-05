let client;
const topicSub = 'farmbot/state';
const topicPub = 'farmbot/control';
let firstMessageReceived = false;
let isReallyConnected = false;

//Cập nhật trạng thái 
function updateMQTTStatus(connected) {
  const statusEl = document.getElementById("mqtt-status");
  if (!statusEl) return;

  if (connected) {
    statusEl.textContent = "✅ MQTT: Đã kết nối";
    statusEl.style.color = "green";
  } else {
    statusEl.textContent = "❌ MQTT: Mất kết nối";
    statusEl.style.color = "red";
  }
}

window.addEventListener('DOMContentLoaded', () => {
  const loadingEl = document.getElementById('loading');
  if (loadingEl) {
    loadingEl.style.display = 'block';
    loadingEl.textContent = "⏳ Đang nhận dữ liệu từ MQTT...";
  }

// Khi kết nối setTimeOut cho đó sẽ thể hiện trên 5s để kết nối
//Kết nối lại là 3s
// mosquitto.org làm tín hiệu broker trung gian để pub từ (uart_to_mqtt) và sub cho web
  client = mqtt.connect('wss://test.mosquitto.org:8081', {
    reconnectPeriod: 3000,
    connectTimeout: 5000,
  });

  client.on('connect', () => {
    console.log('✅ Kết nối thành công tới MQTT');
    client.subscribe(topicSub, (err) => {
      if (!err) {
        console.log('📥 Subscribed to:', topicSub);
      } else {
        console.error('❌ Lỗi khi subscribe:', err);
      }
    });
  });

  client.on('message', (topic, message) => {
    const msg = message.toString();
    console.log('📨 Nhận được message:', msg);

    if (!firstMessageReceived) {
      firstMessageReceived = true;
      isReallyConnected = true;
      updateMQTTStatus(true);

      if (loadingEl) loadingEl.style.display = 'none';
    }

    if (topic === topicSub) {
      try {
        const data = JSON.parse(msg);
        const x = data.x;
        const y = data.y;
        const state = data.state || "unknown";

        document.getElementById('state').textContent = `📡 Trạng thái: ${state} (${x}, ${y})`;

        if (typeof x === 'number' && typeof y === 'number' && !isNaN(x) && !isNaN(y)) {
          drawGarden(x, y);
        } else {
          notDraw();
        }
      } catch (e) {
        console.error("⚠️ JSON lỗi:", msg);
        document.getElementById('state').textContent = "❌ Dữ liệu lỗi từ MQTT";
      }
    }
  });

  client.on('close', () => {
    console.warn('🔌 MQTT đã đóng kết nối');
    updateMQTTStatus(false);
    isReallyConnected = false;
  });

  client.on('offline', () => {
    console.warn('⚠️ MQTT offline');
    updateMQTTStatus(false);
    isReallyConnected = false;
  });

  client.on('error', (err) => {
    console.error('❌ MQTT lỗi:', err);
    updateMQTTStatus(false);
    isReallyConnected = false;
  });

  setTimeout(() => {
    if (!isReallyConnected) {
      console.warn("⛔ Không nhận được dữ liệu MQTT");
      updateMQTTStatus(false);
      if (loadingEl) {
        loadingEl.style.display = 'block';
        loadingEl.textContent = "❌ Không thể kết nối MQTT _ Không có dữ liệu!";
      }
    }
  }, 5000);

  drawAxis();
});

//Khởi động khi start
function startMachine() {
  if (!client || !isReallyConnected) {
    alert("⚠️ MQTT chưa kết nối!");
    return;
  }

  const payload = JSON.stringify({ command: "start" });
  client.publish(topicPub, payload);
  document.getElementById("state").textContent = `🔄 Gửi lệnh Start...`;
}

// Kết thúc
function EndMachine() {
  if (!client || !isReallyConnected) {
    alert("⚠️ MQTT chưa kết nối!");
    return;
  }

  const payload = JSON.stringify({ command: "stop" });
  client.publish(topicPub, payload);
  document.getElementById("state").textContent = "🛑 Gửi lệnh Stop...";
  notDraw();
}

//Vẽ 
function drawAxis() {
  const canvas = document.getElementById('gardenCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  const background = new Image();
  background.src = 'image/field3.jpg';

  background.onload = () => {
    ctx.drawImage(background, 0, 0, canvas.width, canvas.height);

    const originX = 30;
    const originY = canvas.height - 20;
    const axisWidth = 800;
    const axisHeight = 500;

    ctx.strokeStyle = '#000';
    ctx.lineWidth = 2;

    ctx.beginPath();
    ctx.moveTo(originX, originY);
    ctx.lineTo(originX + axisWidth, originY);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(originX, originY);
    ctx.lineTo(originX, originY - axisHeight);
    ctx.stroke();

    ctx.font = "14px Arial";
    ctx.fillStyle = "black";
    ctx.textAlign = "center";
    for (let x = 0; x <= axisWidth; x += 100) {
      ctx.fillText(x.toString(), originX + x, originY + 15);
    }

    ctx.textAlign = "right";
    for (let y = 100; y <= axisHeight; y += 100) {        
      ctx.fillText(y.toString(), originX - 5, originY - y + 5);
    }
  };
}

// Vẽ vườn
function drawGarden(x, y) {
  drawAxis();
  drawPointMark(x, y);
}

// Vẽ điểm khi nhận được tín hiệu tọa độ pub từ RasPi
function drawPointMark(x, y, color = 'red') {
  const canvas = document.getElementById('gardenCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const originX = 30;
  const originY = canvas.height - 20;

  const canvasX = originX + x;
  const canvasY = originY - y;

  ctx.strokeStyle = color;
  ctx.lineWidth = 2;

  ctx.beginPath();
  ctx.moveTo(canvasX - 5, canvasY - 5);
  ctx.lineTo(canvasX + 5, canvasY + 5);
  ctx.moveTo(canvasX + 5, canvasY - 5);
  ctx.lineTo(canvasX - 5, canvasY + 5);
  ctx.stroke();
}

function notDraw() {
  drawAxis();
}
