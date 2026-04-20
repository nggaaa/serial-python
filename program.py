import serial
import csv
import time
from datetime import datetime
import os

# --- KONFIGURASI ---
SERIAL_PORT = 'COM3' 
BAUD_RATE = 115200
OUTPUT_FOLDER = "output"

HEADER = [
    "Waktu_RTC", "ADC_NH3", "V_NH3", "NH3_ppm", 
    "ADC_H2S", "V_H2S", "H2S_ppm", "pH", 
    "Red", "Green", "Blue"
]

def create_new_file():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(OUTPUT_FOLDER, f"data_sensor_{timestamp}.csv")
    
    # Gunakan buffering=0 tidak diperbolehkan untuk mode text, 
    # jadi kita lakukan flush manual di bawah
    with open(filepath, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
    
    print(f"\n[!] Sesi Baru Dimulai: {filepath}")
    return filepath

def main():
    current_filepath = None
    
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print(f"--- Monitoring {SERIAL_PORT} (Mode Proteksi Data Aktif) ---")

        while True:
            if ser.in_waiting > 0:
                line_raw = ser.readline().decode('utf-8', errors='ignore').strip()
                if not line_raw: continue

                print(f"Data: {line_raw}")

                # Trigger Reset ESP32
                if "Alat dinyalakan pada" in line_raw or "Waktu, ADC" in line_raw:
                    current_filepath = create_new_file()
                    continue

                # Penulisan Data
                if "," in line_raw and current_filepath:
                    data_split = [d.strip() for d in line_raw.split(',') if d.strip()]
                    
                    if len(data_split) >= 5:
                        # Buka file dalam mode append
                        with open(current_filepath, mode='a', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow(data_split)
                            
                            # PROTEKSI MATI LAMPU:
                            f.flush()            # Dorong data dari Python ke OS Buffer
                            os.fsync(f.fileno()) # Paksa OS menulis buffer ke hardware (Disk)

    except serial.SerialException as e:
        print(f"\n[Error] Serial Terputus: {e}")
    except KeyboardInterrupt:
        print("\n[!] Program Berhenti.")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == "__main__":
    main()