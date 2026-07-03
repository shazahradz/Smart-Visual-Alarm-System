"""============================================================================
Pemrogram : Kelompok RE-3D/5
    1. 05-Ariska Nur Rahmawati                  NIM:4.34.23.3.05
    2. 11-Haidar Faozan Azhiema                 NIM:4.34.23.3.11
    3. 17-Pudjarafi Aqil Arvin Saputra          NIM:4.34.23.3.17
    4. 23-Shafira Az Zahra Dzatin Nithaqaini    NIM:4.34.23.3.23
Proyek Akhir
smart_visual_alarm.py
Sistem Alarm Visual Cerdas Berbasis Deteksi Gerak
Menggunakan Raspberry Pi 4 dan IP Webcam
Materi Baru:
- Raspberry Pi 4
- IP Webcam (kamera HP via aplikasi IP Webcam)
- OpenCV (Computer Vision)
- Deteksi Gerak (Frame Differencing)
- Modul Driver Motor L298N
- Robot (gpiozero) — kontrol motor DC dua arah
-------------------------------------------------------------------------------
Komponen:
- Raspberry Pi 4                x1
- LED                           x1
- Buzzer Aktif                  x1
- Modul Driver Motor L298N      x1
- Motor DC                      x1
- Smartphone (IP Webcam)        x1
- Resistor 220Ω (LED)           x1
- Kabel Jumper                  secukupnya
- Power Supply 5V               x1
-------------------------------------------------------------------------------
Fitur Sistem:
- Alarm berbasis waktu (jam diset manual via konfigurasi)
- LED dan buzzer aktif saat alarm berbunyi
- Robot berputar saat alarm aktif
- Deteksi gerak menggunakan frame differencing via OpenCV
- Kamera menggunakan stream HTTP dari aplikasi IP Webcam (Android)
- Alarm otomatis mati ketika gerakan terdeteksi (lambaikan tangan)
- Foto otomatis tersimpan saat gerakan terdeteksi
- Sapaan kontekstual berdasarkan waktu (pagi/siang/sore/malam)
-------------------------------------------------------------------------------
Konfigurasi
Waktu Alarm     : format HH:MM (diset pada variabel ALARM_TIME)
Motion Threshold: 1500 piksel (batas deteksi gerak)
Camera URL      : http://<IP_HP>:8080/video (IP Webcam Android)
Photo Folder    : /home/pi/RE3D05/projectAkhir/alarm_photos
-------------------------------------------------------------------------------
Alur Kerja Sistem:
1. Program menunggu hingga waktu = ALARM_TIME
2. LED, buzzer, dan motor aktif
3. Kamera membaca stream dari IP Webcam
4. Frame differencing berjalan secara loop
5. Jika motion_pixels > MOTION_THRESHOLD → alarm mati, foto disimpan
6. Program selesai
============================================================================"""

from gpiozero import LED, Buzzer, Robot
from datetime import datetime
from time import sleep
import cv2
import os

# ==========================

# GPIO

# ==========================

led = LED(18)          # pindahkan LED ke GPIO27
buzzer = Buzzer(22)

motorAB = Robot(
left=(23,24),
right=(25,8)
)

# ==========================

# KONFIGURASI

# ==========================

ALARM_TIME = "19.30"
MOTION_THRESHOLD = 1500

CAMERA_URL = "http://192.168.137.144:8080/video"

PHOTO_FOLDER = "/home/pi/RE3D05/projectAkhir/alarm_photos"

os.makedirs(PHOTO_FOLDER, exist_ok=True)

print("=================================")
print(" SMART VISUAL ALARM ROBOT")
print("=================================")
print("Alarm diset ke:", ALARM_TIME)

alarm_triggered = False

# ==========================

# LOOP UTAMA

# ==========================

while True:

  current_time = datetime.now().strftime("%H:%M")
  
  print(f"Jam sekarang: {current_time}", end="\r")
  
  if current_time == ALARM_TIME and not alarm_triggered:
  
      alarm_triggered = True
  
      print("\n=================================")
      print("ALARM AKTIF!")
      print("LED ON")
      print("BUZZER ON")
      print("ROBOT BERPUTAR")
      print("Lambaikan tangan untuk mematikan alarm")
      print("=================================")
  
      # Alarm aktif
      led.on()
      buzzer.on()
  
      # Robot muter di tempat
      motorAB.left(speed=0.5)
  
      # ==========================
      # KAMERA
      # ==========================
  
      cap = cv2.VideoCapture(CAMERA_URL)
  
      ret, frame1 = cap.read()
  
      if not ret:
  
          print("Gagal membuka kamera!")
  
          led.off()
          buzzer.off()
          motorAB.stop()
  
          break
  
      frame1 = cv2.resize(frame1, (320,240))
      frame1_gray = cv2.cvtColor(
          frame1,
          cv2.COLOR_BGR2GRAY
      )
  
      while True:
  
          cap.grab()
          cap.grab()
  
          ret, frame2 = cap.read()
  
          if not ret:
              continue
  
          frame2 = cv2.resize(frame2, (320,240))
  
          frame2_gray = cv2.cvtColor(
              frame2,
              cv2.COLOR_BGR2GRAY
          )
  
          diff = cv2.absdiff(
              frame1_gray,
              frame2_gray
          )
  
          _, thresh = cv2.threshold(
              diff,
              25,
              255,
              cv2.THRESH_BINARY
          )
  
          motion_pixels = cv2.countNonZero(
              thresh
          )
  
          print(
              f"Motion: {motion_pixels}",
              end="\r"
          )
  
          frame1_gray = frame2_gray
  
          # ==========================
          # GERAKAN TERDETEKSI
          # ==========================
  
          if motion_pixels > MOTION_THRESHOLD:
  
              print("\nGerakan terdeteksi!")
  
              timestamp = datetime.now().strftime(
                  "%Y%m%d_%H%M%S"
              )
  
              filename = (
                  f"{PHOTO_FOLDER}/{timestamp}.jpg"
              )
  
              cv2.imwrite(
                  filename,
                  frame2
              )
  
              print("Foto disimpan:")
              print(filename)
  
              # Matikan alarm
              led.off()
              buzzer.off()
  
              # Hentikan robot
              motorAB.stop()
  
              cap.release()
  
              hour = datetime.now().hour
  
              if 5 <= hour < 11:
                  greeting = "Selamat pagi"
              elif 11 <= hour < 15:
                  greeting = "Selamat siang"
              elif 15 <= hour < 18:
                  greeting = "Selamat sore"
              else:
                  greeting = "Selamat malam"
  
              print("\n=================================")
              print(greeting)
              print("Alarm dimatikan")
              print("Robot berhenti")
              print("=================================")
              break
  
      break

sleep(1)