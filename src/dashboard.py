import socket
import struct
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator 
from collections import deque
import time
import csv
import datetime
import os
import statistics
from fpdf import FPDF
import threading

# ==========================================
# 1. CONFIGURATION
# ==========================================
UDP_IP = "127.0.0.1"
UDP_PORT = 5000
SEND_PORT = 6000
PACKET_SIZE = 56
ENCRYPTION_KEY = 0x5A

# Protection Limits
V_TRIP = 50000.0
F_LOW = 58.5
F_HIGH = 61.5
STARTUP_DELAY = 0.5  

# FORENSIC CAPTURE SETTINGS
POST_FAULT_WINDOW = 4.0 

# Buffer
BUF_SIZE = 36000
v_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE)
f_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE)
j_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE)
t_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE)
s_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE)
recv_time_hist = deque([None] * BUF_SIZE, maxlen=BUF_SIZE) 

# ==========================================
# 2. PLOT SETUP (3 GRAPHS ONLY)
# ==========================================
plt.ion()
# Changed from 4 to 3 subplots
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
plt.subplots_adjust(hspace=0.25)
fig.suptitle(f"STATION MONITOR | Initializing Stream...", fontsize=14, fontweight='bold')

# X-Axis Config
ax3.xaxis.set_major_locator(MultipleLocator(1)) 
ax3.grid(True, which='major', alpha=0.8) 
ax3.set_xlim(0, 10) 

# Voltage
line1, = ax1.plot([], [], 'g-', linewidth=1.5, label='Voltage (V)')
ax1.set_ylim(0, 120000)
ax1.set_ylabel("Volts")
ax1.legend(loc='upper right')
ax1.grid(True, alpha=0.5)

# Frequency
line2, = ax2.plot([], [], 'm-', linewidth=1.5, label='Frequency (Hz)')
ax2.set_ylim(57, 62.5)
ax2.set_ylabel("Hz")
ax2.legend(loc='upper right')
ax2.grid(True, alpha=0.5)

# Jitter
line3, = ax3.plot([], [], 'b-', linewidth=1, label='Jitter (s)')
ax3.set_ylim(0, 1.0) 
ax3.set_ylabel("Seconds")
ax3.legend(loc='upper right')
ax3.grid(True, alpha=0.5)

# ==========================================
# 3. UTILITIES
# ==========================================
def compute_comm_stats(recv_time_hist, t_hist):
    recv_times = [x for x in recv_time_hist if x is not None]
    sim_times = [x for x in t_hist if x is not None]
    latencies = []
    for r, s in zip(recv_times[-len(sim_times):], sim_times[-len(recv_times):]):
        if r is None or s is None: continue
        latencies.append(r - s)
    if not latencies: return {'count':0, 'lat_min':0, 'lat_max':0, 'lat_avg':0, 'jitter':0}
    lat_avg = statistics.mean(latencies)
    jitter = statistics.pstdev(latencies) if len(latencies) > 1 else 0.0
    return {'count': len(latencies), 'lat_min': min(latencies), 'lat_max': max(latencies), 'lat_avg': lat_avg, 'jitter': jitter}

# ==========================================
# 4. REPORT GENERATOR
# ==========================================
def generate_pdf_report(event_id, trigger_reason, v_buff, f_buff, t_buff, s_buff, recv_buff, comm_stats):
    print(f"\n[DEBUG] Starting PDF Generation for {event_id}...")
    try:
        out_dir = os.path.join(os.getcwd(), "Reports")
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)

        now_utc = datetime.datetime.now(datetime.timezone.utc)
        timestamp = now_utc.strftime("%Y-%m-%d_%H-%M-%S_UTC")
        unique_suffix = now_utc.strftime("%H%M%S")
        
        img_name = os.path.join(out_dir, f"Trace_{event_id}.png")
        csv_name = os.path.join(out_dir, f"StateDump_{event_id}_{unique_suffix}.csv") 
        pdf_name = os.path.join(out_dir, f"Incident_{event_id}_{unique_suffix}.pdf")

        time.sleep(0.5) 
        if not os.path.exists(img_name):
            print(f"[ERROR] Image file not found: {img_name}")
            return

        try:
            with open(csv_name, 'w', newline='') as cf:
                writer = csv.writer(cf)
                writer.writerow(["index", "sim_time", "recv_time", "seq", "voltage", "freq"])
                for i in range(len(v_buff)):
                    if v_buff[i] is not None:
                        writer.writerow([i, t_buff[i], recv_buff[i], s_buff[i], v_buff[i], f_buff[i]])
            print(f"[DEBUG] CSV Saved: {csv_name}")
        except PermissionError:
            print(f"[WARNING] Could not save CSV (File Locked). Skipping CSV, proceeding to PDF.")

        valid_idx = [i for i, x in enumerate(v_buff) if x is not None]
        if not valid_idx: 
            print("[ERROR] No valid data for PDF stats.")
            return
        
        pre_slice = valid_idx[-60:-10] if len(valid_idx) >= 70 else valid_idx[:-10]
        during_slice = valid_idx[-10:-1] if len(valid_idx) >= 12 else valid_idx[-5:-1]
        post_slice = [valid_idx[-1]]

        def mean_of(indices, arr):
            vals = [arr[i] for i in indices if arr[i] is not None]
            return statistics.mean(vals) if vals else 0

        pre_v, pre_f = mean_of(pre_slice, v_buff), mean_of(pre_slice, f_buff)
        dur_v, dur_f = mean_of(during_slice, v_buff), mean_of(during_slice, f_buff)
        post_v, post_f = mean_of(post_slice, v_buff), mean_of(post_slice, f_buff)

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 8, "IEEE C37.118 Synchrophasor Fault Report", 0, 1, 'C')
        pdf.set_font("Arial", size=10)
        pdf.cell(0, 6, f"Event ID: {event_id}      Generated: {timestamp}", 0, 1, 'C')
        pdf.ln(4)

        pdf.set_font("Arial", 'B', 12)
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(0, 7, "1. EVENT SUMMARY", 0, 1, 'L', fill=True)
        pdf.set_font("Arial", size=10)
        pdf.cell(0, 6, f"Trigger: {trigger_reason}", 0, 1)
        if comm_stats.get('lat_avg'):
            pdf.cell(0, 6, f"Network Jitter: {comm_stats['jitter']*1000:.1f} ms | Latency: {comm_stats['lat_avg']*1000:.1f} ms", 0, 1)
        pdf.ln(4)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 7, "2. OSCILLOGRAPHY", 0, 1)
        try:
            pdf.image(img_name, x=10, y=None, w=190)
        except Exception as e:
            print(f"[ERROR] Failed to insert image: {e}")
        pdf.ln(4)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 7, "3. METRICS (Pre / Dur / Post)", 0, 1, 'L', fill=True)
        pdf.set_font("Courier", size=10)
        pdf.cell(50, 6, "Metric", 1)
        pdf.cell(45, 6, "Pre-Fault", 1)
        pdf.cell(45, 6, "During Fault", 1)
        pdf.cell(45, 6, "Post-Fault", 1, 1)
        pdf.cell(50, 6, "Voltage (V)", 1)
        pdf.cell(45, 6, f"{pre_v:.2f}", 1)
        pdf.cell(45, 6, f"{dur_v:.2f}", 1)
        pdf.cell(45, 6, f"{post_v:.2f}", 1, 1)
        pdf.ln(4)
        
        pdf.output(pdf_name)
        print(f"[SUCCESS] PDF Generated: {pdf_name}")
        
    except Exception as e:
        print(f"[CRITICAL ERROR] PDF Generation Failed: {e}")

# ==========================================
# 5. MAIN LOOP
# ==========================================
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
sock.settimeout(0.01)

print(f"SYSTEM READY on Port {UDP_PORT}")

tripped = False
report_generated = False
trip_start_time = None 

packet_count = 0
last_recv_time = 0
event_counter = 0

try:
    plt.draw()
    plt.pause(0.01)

    while True:
        try:
            try:
                data, addr = sock.recvfrom(2048)
            except ConnectionResetError:
                continue

            now = time.time()

            if len(data) == PACKET_SIZE:
                # Decrypt
                encrypted_bytes = bytearray(data)
                decrypted_bytes = bytearray(len(encrypted_bytes))
                for i in range(len(encrypted_bytes)):
                    decrypted_bytes[i] = encrypted_bytes[i] ^ ENCRYPTION_KEY

                values = struct.unpack('!7d', decrypted_bytes)
                sim_time, seq, v, freq = values[0], int(values[1]), values[2], values[6]

                if last_recv_time == 0: jitter = 0.0
                else: jitter = now - last_recv_time
                last_recv_time = now

                recv_time_hist.append(now)
                v_hist.append(v)
                f_hist.append(freq)
                j_hist.append(jitter)
                t_hist.append(sim_time)
                s_hist.append(seq)
                
                # --- FAULT LOGIC (Simplified: Voltage or Freq only) ---
                fault_elec = (v < V_TRIP) or (freq < F_LOW) or (freq > F_HIGH)
                
                if fault_elec and sim_time > STARTUP_DELAY:
                    if not tripped:
                        tripped = True
                        trip_start_time = time.time()
                        event_counter += 1
                        event_id = f"EVT-{event_counter}"
                        print(f"\n!!! FAULT TRIP: {event_id} (Capturing data...) !!!")
                    
                    sock.sendto(struct.pack('!d', 0.0), (UDP_IP, SEND_PORT))
                    
                    if not report_generated and (time.time() - trip_start_time >= POST_FAULT_WINDOW):
                        
                        comm_stats = compute_comm_stats(recv_time_hist, t_hist)
                        
                        if not os.path.exists("Reports"): os.makedirs("Reports")
                        img_path = os.path.join("Reports", f"Trace_{event_id}.png")
                        plt.savefig(img_path, dpi=100)
                        
                        t = threading.Thread(target=generate_pdf_report, 
                                          args=(event_id, "Electrical Trip", list(v_hist), list(f_hist), list(t_hist), list(s_hist), list(recv_time_hist), comm_stats))
                        t.start()
                        
                        report_generated = True
                        ax1.set_title("INCIDENT REPORT GENERATING...", color='darkred')

                else:
                    sock.sendto(struct.pack('!d', 1.0), (UDP_IP, SEND_PORT))
                    if tripped:
                        tripped = False
                        report_generated = False
                        ax1.set_title("")

                if packet_count % 10 == 0:
                    status = "TRIPPED" if tripped else "NORMAL"
                    clr = 'red' if tripped else 'green'
                    if tripped and not report_generated:
                        rem = max(0, POST_FAULT_WINDOW - (time.time() - trip_start_time))
                        status = f"TRIPPED (Capturing {rem:.1f}s)"
                        
                    fig.suptitle(f"STATION 1 | V: {v/1000:.1f}kV | F: {freq:.3f}Hz | {status}", color=clr, fontweight='bold')
            
                packet_count += 1
                if packet_count % 10 == 0:
                    valid_idx = [i for i, val in enumerate(v_hist) if val is not None]
                    if len(valid_idx) > 5:
                        step = 5
                        ts = [t_hist[i] for i in valid_idx][::step]
                        vs = [v_hist[i] for i in valid_idx][::step]
                        fs = [f_hist[i] for i in valid_idx][::step]
                        js = [j_hist[i] for i in valid_idx][::step]

                        line1.set_data(ts, vs)
                        line2.set_data(ts, fs)
                        line3.set_data(ts, js)
                        
                        if len(ts) > 0:
                            curr = ts[-1]
                            window = 10 
                            ax3.set_xlim(max(0, curr - window), curr + 1)
                    
                    plt.draw()
                    plt.pause(0.001)

        except socket.timeout:
            plt.pause(0.01)
        except Exception as e:
            print("Error:", e)

except KeyboardInterrupt:
    sock.close()
    plt.close()