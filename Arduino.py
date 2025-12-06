import serial
import tkinter as tk
from tkinter import ttk
import time
import threading
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv


arduino_port = '/dev/ttyACM0'

ser = serial.Serial(arduino_port, 9600, timeout=1)
time.sleep(2)

# CSV setup

fileName = "Dixie05 Data.csv"
csv_file = open(fileName, mode = "w", newline = "")
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["Timestamp", "Voltage (V)", "Temperature (\u00B0F)", "Current (A)", "Airflow (CFM)"])

# GUI Window setup

root = tk.Tk()
root.title("Arduino Sensor Dashboard")
root.geometry("1000x500")

# Setup of output data

voltage_label = ttk.Label(root, text = "Voltage values: ---", font = ("Arial", 16))
voltage_label.pack(pady=5)

temp_label = ttk.Label(root, text = "Temperature values: ---", font = ("Arial", 16))
temp_label.pack(pady=5)

current_label = ttk.Label(root, text = "Current values: ---", font = ("Arial", 16))
current_label.pack(pady=5)

airflow_label = ttk.Label(root, text = "Airflow values: ---", font = ("Arial", 16))
airflow_label.pack(pady=5)



# GUI Graph setup

window_size = 100  # number of samples shown in graph
voltage_data = deque([0.0]*window_size, maxlen=window_size)
temp_data = deque([0.0]*window_size, maxlen=window_size)
current_data = deque([0.0]*window_size, maxlen=window_size)
airflow_data = deque([0.0]*window_size, maxlen=window_size)

fig, (ax1,ax2, ax3, ax4) = plt.subplots(4,1,figsize=(6, 6), sharex=True)

# Individual Graph initialization

voltage_line, = ax1.plot(voltage_data, color="mediumslateblue", linewidth=2)
ax1.set_ylim(0, 5)
ax1.set_xlim(0, window_size)
ax1.set_xlabel("Samples")
ax1.set_ylabel("Voltage (V)")
ax1.grid(True, linestyle="--", alpha=0.6)
ax1.legend()

temp_line, = ax2.plot(temp_data, color="orchid", linewidth=2)
ax2.set_ylim(0, 100)
ax2.set_xlim(0, window_size)
ax2.set_xlabel("Samples")
ax2.set_ylabel("Temperature (\u00B0F)")
ax2.grid(True, linestyle="--", alpha=0.6)
ax2.legend()


current_line, = ax3.plot(current_data, color="chartreuse", linewidth=2)
ax3.set_ylim(0, 3000)
ax3.set_xlim(0, window_size)
ax3.set_xlabel("Samples")
ax3.set_ylabel("Current (mA)")
ax3.grid(True, linestyle="--", alpha=0.6)
ax3.legend()


airflow_line, = ax4.plot(airflow_data, color="navajowhite", linewidth=2)
ax4.set_ylim(0, 150)
ax4.set_xlim(0, window_size)
ax4.set_xlabel("Samples")
ax4.set_ylabel("Airflow (CFM)")
ax4.grid(True, linestyle="--", alpha=0.6)
ax4.legend()


fig.tight_layout()

canvas = FigureCanvasTkAgg(fig, master=root)
canvas_widget = canvas.get_tk_widget()
canvas_widget.pack(pady=10)

# Reading the data from the connected Arduino

def read_serial():
    while True:
        try:
            raw = ser.readline().decode('utf-8', errors='ignore').strip()
            if raw:
                try:
                    volt, temperature, current, airflow = raw.split(',')
                    voltage = float(volt)
                    temp = float(temperature)
                    curr = float(current)
                    air = float(airflow) - 105
                    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

                    csv_writer.writerow([timestamp, voltage, temp, curr, air])
                    csv_file.flush()

                    root.after(0, update_gui, voltage, temp, curr, air)
                except ValueError:
                    pass  # skip bad lines
        except Exception as e:
            print("Serial error:", e)
        time.sleep(0.1)

# Initialization of Axis Labels
# Automatic adjustment of the Graphs if values change

def update_gui(voltage,temperature, current, airflow):
    voltage_label.config(text=f"Voltage: {voltage:.2f} V")
    temp_label.config(text=f"Temperature: {temperature:.2f} \u00B0F")
    current_label.config(text=f"Current: {current:.2f} A")
    airflow_label.config(text=f"Airflow: {airflow:.2f} CFM")

    voltage_data.append(voltage)
    temp_data.append(temperature)
    current_data.append(current)
    airflow_data.append(airflow)

    voltage_line.set_ydata(voltage_data)
    temp_line.set_ydata(temp_data)
    current_line.set_ydata(current_data)
    airflow_line.set_ydata(airflow_data)

    canvas.draw_idle()


threading.Thread(target=read_serial, daemon=True).start()

# Start and End

def close():
    ser.close()
    csv_file.close()
    root.destroy()


root.protocol("WM_DELETE<WINDOW", close)

root.mainloop()
