import socket
import struct
import time
import pygame

# --- KONFIGURASI NETWORK ---
RASPI_IP = "192.168.1.100"  # Sesuaikan dengan IP Raspberry Pi 5 kamu
UDP_PORT = 5005

# --- INISIALISASI JOYSTICK ---
pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("Joystick F310 tidak terdeteksi!")
    exit()

joystick = pygame.joystick.Joystick(0)
joystick.init()
print(
    f"Terhubung ke: {joystick.get_name()} | Mengirim ke {RASPI_IP}:{UDP_PORT}"
)

# Inisialisasi Socket UDP
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

clock = pygame.time.Clock()

while True:
    pygame.event.pump()

    packet = struct.pack(
        "<hhhhB",
        int(joystick.get_axis(0) * 100),
        int(joystick.get_axis(1) * 100),
        int(joystick.get_axis(3) * 100),
        int(joystick.get_axis(4) * 100),
        sum((joystick.get_button(i) << i) for i in range(8))
    )

    sock.sendto(packet, (RASPI_IP, UDP_PORT))
    clock.tick(50)