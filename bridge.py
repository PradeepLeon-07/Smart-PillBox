import serial
import threading
import smtplib
from email.message import EmailMessage
from flask import Flask, jsonify
from flask_cors import CORS

COM_PORT = 'COM10'
BAUD_RATE = 9600
SENDER_EMAIL = "pradeepleoni123@gmail.com"
RECEIVER_EMAIL = "pradeepleoni123@gmail.com"
APP_PASSWORD = "ftup zzef mxks xzrm"

app = Flask(__name__)
CORS(app)

shared_state = {
    "lid": "CLOSED",
    "dose": "PENDING",
    "alarm": "OFF",
    "currentTime": "--:--",
    "targetTime": "--:--",
    "history": []
}

def send_notification(time_taken):
    msg = EmailMessage()
    msg.set_content(f"Medication Alert: The dose was successfully taken at {time_taken}.")
    msg['Subject'] = "Dose Confirmed"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
        print(f">>> SUCCESS: Email sent for dose at {time_taken}")
    except Exception as e:
        print(f">>> EMAIL ERROR: {e}")

def serial_worker():
    global shared_state
    last_logged_status = "PENDING" 

    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=1)
        print(f"--- Connected to Arduino on {COM_PORT} ---")
        
        while True:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"DEBUG: {line}") # This helps you see raw data in terminal
                
                if "|" in line:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 4: # Changed to 4 for better compatibility
                        shared_state["currentTime"] = parts[0].replace("TIME:", "").strip()
                        shared_state["lid"] = "OPEN" if "OPEN" in parts[1] else "CLOSED"
                        shared_state["dose"] = "DONE" if "DONE" in parts[2] else "PENDING"
                        shared_state["alarm"] = "ACTIVE" if "ACTIVE" in parts[3] else "OFF"
                        
                        if len(parts) >= 5:
                            shared_state["targetTime"] = parts[4].replace("NEXT:", "").strip()

                        if shared_state["dose"] == "DONE" and last_logged_status == "PENDING":
                            dose_time = shared_state["currentTime"]
                            shared_state["history"].insert(0, dose_time)
                            shared_state["history"] = shared_state["history"][:10]
                            threading.Thread(target=send_notification, args=(dose_time,)).start()
                            last_logged_status = "DONE"
                        
                        if shared_state["dose"] == "PENDING":
                            last_logged_status = "PENDING"
            
    except Exception as e:
        print(f"Serial Error: {e}")

threading.Thread(target=serial_worker, daemon=True).start()

@app.route('/data')
def get_data():
    return jsonify(shared_state)

if __name__ == '__main__':
    app.run(port=5000, debug=False, threaded=True)