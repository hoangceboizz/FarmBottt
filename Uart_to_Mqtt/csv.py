import csv
import os
from datetime import datetime

#File csv nhận được dữ liệu và lưu vào uart_log.csv
CSV_FILE = "uart_log.csv"
CSV_HEADERS = ["timestamp", "x", "y", "state"]

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)

def log_to_csv(x, y, state):
    with open(CSV_FILE, mode='a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), x, y, state])
