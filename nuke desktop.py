import ctypes
import ctypes.wintypes
import random
import time
import math
import os

# --- CORE DLL SETUP ---
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32

# --- CONSTANTS ---
SM_CXSCREEN, SM_CYSCREEN = 0, 1
SRCCOPY = 0x00CC0020
NOTSRCCOPY = 0x00330008
SW_MINIMIZE = 6

# --- RECT STRUCTURE ---
class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), 
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

def initialize():
    # Hide terminal
    hwnd = kernel32.GetConsoleWindow()
    user32.ShowWindow(hwnd, SW_MINIMIZE)
    user32.MessageBoxW(0, "Synced Kinetic Engine: Online.", "System32 Physics", 0x40)
    
    sw, sh = user32.GetSystemMetrics(SM_CXSCREEN), user32.GetSystemMetrics(SM_CYSCREEN)
    hdc = user32.GetDC(0)
    
    # Pre-run: 1000+ bit effects to prime the screen
    for i in range(1000):
        x, y = random.randint(0, sw), random.randint(0, sh)
        gdi32.StretchBlt(hdc, x, y, 80, 80, hdc, x, y, 10, 10, SRCCOPY)
    
    user32.ReleaseDC(0, hdc)

def run_synced_chaos():
    sw = user32.GetSystemMetrics(SM_CXSCREEN)
    sh = user32.GetSystemMetrics(SM_CYSCREEN)
    hdc = user32.GetDC(0)
    
    # Physics State
    angle = 0.0
    velocity_y = 0.0
    gravity = 0.8
    pos_y = 0.0
    tick = 0
    
    icon_indices = [3, 4, 15, 23, 30, 43, 70, 100, 235, 240, 248]

    while True:
        try:
            tick += 1
            mode = random.randint(1, 1000)
            
            # --- PHASE 1: KINETIC GRAVITY (The Whole Screen Bounces) ---
            velocity_y += gravity
            pos_y += velocity_y
            if pos_y > 40:
                pos_y = 40
                velocity_y *= -0.85 # Bounce coefficient
            elif pos_y < -40:
                pos_y = -40
                velocity_y *= -0.85

            # --- PHASE 2: ROTATIONAL TORQUE (The Whole Screen Spins) ---
            angle += 0.15
            rot_x = int(math.cos(angle) * 15)
            rot_y = int(math.sin(angle) * 15) + int(pos_y)
            
            # This BitBlt moves the desktop based on combined gravity + rotation
            gdi32.BitBlt(hdc, rot_x, rot_y, sw, sh, hdc, 0, 0, SRCCOPY)

            # --- PHASE 3: SQUISH & STRETCH (X-Axis Physics) ---
            if mode % 2 == 0:
                s_factor = int(math.sin(angle * 0.5) * 25)
                gdi32.StretchBlt(hdc, s_factor, 0, sw - (s_factor * 2), sh, hdc, 0, 0, sw, sh, SRCCOPY)

            # --- PHASE 4: THE OLD GLITCHES (Synced) ---
            # Horizontal Shredding
            if mode < 300:
                y_tear = random.randint(0, sh)
                gdi32.BitBlt(hdc, random.randint(-60, 60), y_tear, sw, random.randint(10, 50), hdc, 0, y_tear, SRCCOPY)
            
            # Vertical Bar Tearing
            if 300 <= mode < 500:
                x_tear = random.randint(0, sw)
                gdi32.BitBlt(hdc, x_tear, random.randint(-40, 40), random.randint(5, 80), sh, hdc, x_tear, 0, SRCCOPY)

            # --- PHASE 5: 8-BIT PARTICLE FALL ---
            # Random blocks are downsampled and "fall"
            px, py = random.randint(0, sw), random.randint(0, sh)
            gdi32.StretchBlt(hdc, px, py + 10, 50, 50, hdc, px, py, 10, 10, SRCCOPY)

            # --- PHASE 6: SYSTEM 32 ICON RAIN ---
            if mode > 850:
                ix, iy = random.randint(0, sw), random.randint(0, sh)
                h_icon = shell32.ExtractIconW(0, "shell32.dll", random.choice(icon_indices))
                user32.DrawIcon(hdc, ix, iy, h_icon)
                # Drawing a second "ghost" icon for physics motion blur
                user32.DrawIcon(hdc, ix + rot_x, iy + rot_y, h_icon)
                user32.DestroyIcon(h_icon)

            # --- PHASE 7: GLOBAL INVERSION FLASH ---
            if mode == 999:
                gdi32.BitBlt(hdc, 0, 0, sw, sh, hdc, 0, 0, NOTSRCCOPY)

            # High-intensity timing
            time.sleep(0.001)

        except KeyboardInterrupt:
            # Restore Terminal
            hwnd = kernel32.GetConsoleWindow()
            user32.ShowWindow(hwnd, 9) # SW_RESTORE
            break

    user32.ReleaseDC(0, hdc)

if __name__ == "__main__":
    if os.name == 'nt':
        initialize()
        run_synced_chaos()