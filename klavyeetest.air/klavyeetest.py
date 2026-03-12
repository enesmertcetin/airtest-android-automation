# -*- encoding=utf8 -*-
__author__ = "EMC"

from airtest.core.api import *
import requests
import random
import string
import time
import os
import re
import sys
from airtest.core.api import connect_device, G
from socket import error as SockErr, timeout as SockTimeout

# Türkçe klavye koordinatları (GÜNCELLENMIŞ)
KEYBOARD_COORDS = {
    # Harfler - üst sıra
    'q': (38, 1194), 'w': (94, 1194), 'e': (152, 1194), 'r': (217, 1194), 't': (267, 1194),
    'y': (329, 1194), 'u': (390, 1194), 'ı': (449, 1194), 'o': (502, 1194), 'p': (564, 1194),
    'ğ': (616, 1194), 'ü': (675, 1194),
    
    # Harfler - orta sıra
    'a': (56, 1297), 's': (127, 1297), 'd': (184, 1297), 'f': (240, 1297), 'g': (300, 1297),
    'h': (362, 1297), 'j': (417, 1297), 'k': (473, 1297), 'l': (532, 1297), 'ş': (586, 1297),
    'i': (650, 1297),
    
    # Harfler - alt sıra
    'z': (143, 1398), 'x': (200, 1398), 'c': (260, 1398), 'v': (315, 1398), 'b': (377, 1398),
    'n': (435, 1398), 'm': (493, 1398), 'ö': (552, 1398), 'ç': (609, 1398),
    
    # Özel karakterler
    ' ': (400, 1500),  # boşluk tuşu
    '.': (561, 1500),  # nokta
    ',': (214, 1508),  # virgül (sayı klavyesinden)
    '@': (40, 1300),   # @ işareti
}

# Sayı klavyesi koordinatları (sayı klavyesine geçtikten sonra)
NUMBER_KEYBOARD_NORMAL = {
    '1': (43, 1190), '2': (112, 1190), '3': (184, 1190), '4': (251, 1190), '5': (323, 1190),
    '6': (390, 1190), '7': (461, 1190), '8': (532, 1190), '9': (607, 1190), '0': (667, 1190)
}

# Sayı klavyesine geçme koordinatı
SWITCH_TO_NUMBER_KEYBOARD = (59, 1499)

# Doğum tarihi için özel rakam klavyesi koordinatları (değişmedi)
NUMBER_KEYBOARD_COORDS = {
    '1': (90, 1184), '2': (275, 1184), '3': (450, 1184),
    '4': (90, 1287), '5': (275, 1288), '6': (468, 1287),
    '7': (90, 1387), '8': (275, 1392), '9': (462, 1392),
    '0': (275, 1500)
}

def type_with_number_keyboard(text):
    """
    Doğum tarihi girişi için özel rakam klavyesi koordinatlarını kullanır.
    """
    if not text:
        print("[type_with_number_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_number_keyboard] Yazılıyor: {text}")
    
    for char in text:
        if char in NUMBER_KEYBOARD_COORDS:
            touch(NUMBER_KEYBOARD_COORDS[char])
            time.sleep(0.15)
        else:
            print(f"[type_with_number_keyboard] Desteklenmeyen karakter: {char}")

def type_with_number_keyboard_normal(text):
    """
    Normal sayı klavyesi koordinatlarını kullanır (sayı klavyesine geçtikten sonra).
    """
    if not text:
        print("[type_with_number_keyboard_normal] Boş değer gönderildi.")
        return
    
    print(f"[type_with_number_keyboard_normal] Yazılıyor: {text}")
    
    # Önce sayı klavyesine geç
    touch(SWITCH_TO_NUMBER_KEYBOARD)
    time.sleep(0.15)
    
    for char in text:
        if char in NUMBER_KEYBOARD_NORMAL:
            touch(NUMBER_KEYBOARD_NORMAL[char])
            time.sleep(0.15)
        else:
            print(f"[type_with_number_keyboard_normal] Desteklenmeyen karakter: {char}")

def type_with_keyboard(text):
    """
    Gerçek klavye koordinatlarını kullanarak metin yazar.
    Türkçe karakterleri ve küçük harfleri destekler.
    """
    if not text:
        print("[type_with_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_keyboard] Yazılıyor: {text}")
    
    for char in text:
        char_lower = char.lower()
        if char_lower in KEYBOARD_COORDS:
            touch(KEYBOARD_COORDS[char_lower])
            time.sleep(0.10)
        elif char.isdigit():
            # Sayı için normal sayı klavyesini kullan
            type_with_number_keyboard_normal(char)
        else:
            print(f"[type_with_keyboard] Desteklenmeyen karakter: {char}")

def safe_input_text(value, use_number_keyboard=False):
    """
    Gerçek klavye koordinatlarını kullanarak yazı yazar.
    Google'un şüpheli görmemesi için klavye tuşlarına dokunur.
    
    Args:
        value: Yazılacak metin
        use_number_keyboard: True ise doğum tarihi rakam klavyesini kullanır
    """
    if not value:
        print("[safe_input_text] Boş değer gönderildi.")
        return
    
    try:
        print(f"[safe_input_text] Yazılıyor: {value}")
        if use_number_keyboard:
            type_with_number_keyboard(value)
        else:
            type_with_keyboard(value)
    except Exception as e:
        print(f"[safe_input_text HATA] {e}")

# Geri kalan kod aynı kalıyor...
original_exit = sys.exit

def debug_log(message, level="INFO"):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}][{level}] {message}")
    
    try:
        with open(f"airtest_debug.log", "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}][{level}] {message}\n")
    except:
        pass
    
def logged_exit(code):
    import traceback
    debug_log(f"sys.exit({code}) cagirildi:", "ERROR")
    debug_log(traceback.format_stack()[-2], "ERROR")
    original_exit(code)

sys.exit = logged_exit

# Cihaz ID'sinden instance index'ini çıkar
instance_index = 0
device_serial = G.DEVICE.uuid if hasattr(G, 'DEVICE') and G.DEVICE else None

if device_serial:
    print(f"Cihaz Serial: {device_serial}")
    model = device().shell("getprop ro.product.model").strip()
    size_info = device().shell("wm size").strip()
    print(f"Cihaz Modeli: {model}")
    print(f"Ekran Boyutu: {size_info}")
    
    if device_serial.startswith('emulator-'):
        try:
            port = int(device_serial.split('-')[1])
            instance_index = (port - 5554) // 2
            print(f"Instance index: {instance_index}")
        except:
            instance_index = 0
            print("Instance index cikarilamadi, varsayilan 0 kullaniliyor")

print(f"Kullanilan instance index: {instance_index}")

# Cihaz yeniden bağlantı işleyicisi
SERIAL = G.DEVICE.uuid
DEVICE_URI = (
    f"Android:///{SERIAL}"
    "?cap_method=MINICAP&ori_method=ADBORI&touch_method=MAXTOUCH"
)

def reconnect(max_try=3):
    for i in range(max_try):
        try:
            print("[!] Baglanti koptu - yeniden baglaniliyor...")
            G.DEVICE = connect_device(DEVICE_URI)
            return
        except Exception as e:
            print(f"    Yeniden baglanti basarisiz ({e}) - deneme {i+1}/{max_try}")
            time.sleep(2)
    raise RuntimeError("Yeniden baglanti basarisiz!")

# Türkçe karakter değişimi
def replace_turkish_characters(text):
    char_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return text.translate(char_map)

# Rastgele kullanıcı oluşturucu
def generate_random_user():
    names = ["ayse", "fatma", "zeynep", "elif", "meryem", "hatice", "esra", "emine", "selin", "gul"]
    surnames = ["yilmaz", "celik", "demir", "kaya", "sahin", "yildiz", "ozdemir", "kilic", "aslan", "kurt"] 

    try:
        response = requests.get("https://randomuser.me/api/?gender=female&nat=tr", timeout=10)
        if response.status_code == 200:
            data = response.json()
            user_data = data.get("results", [{}])[0]
            first = user_data.get("name", {}).get("first", "").lower()
            last = user_data.get("name", {}).get("last", "").lower()

            if first and last:
                name = replace_turkish_characters(first)
                surname = replace_turkish_characters(last)
                random_number = ''.join(random.choices(string.digits, k=6))
                username = f"{name}{surname}a{random_number}".lower()
                password = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
                return name, surname, username, password
    except Exception as e:
        print(f"[generate_random_user] API hatası: {e}")

    # 👇 DAİMA fallback çalışır
    name = random.choice(names)
    surname = random.choice(surnames)
    name = replace_turkish_characters(name)
    surname = replace_turkish_characters(surname)
    random_number = ''.join(random.choices(string.digits, k=6))
    username = f"{name}{surname}a{random_number}".lower()
    password = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return name, surname, username, password

def save_gmail_to_file(gmail_username, password, kurtarma, device_model, screen_size):
    """Gmail'i gmailler.txt dosyasına kaydet (mail:parola:kurtarma:cihazmodeli:widthxheight)"""
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        
        # Ekran boyutunu width x height formatına çevir
        if "Physical size:" in screen_size:
            # "Physical size: 360x703" formatından "360x703" çıkar
            dimensions = screen_size.split("Physical size:")[-1].strip()
        else:
            dimensions = screen_size.strip()
            
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}:{device_model}:{dimensions}\n")
        print(f"Gmail dosyaya kaydedildi: {gmail_full}")
    except Exception as e:
        print(f"Gmail kayit hatasi: {e}")
        
        
        
safe_input_text("alice")

time.sleep(0.6)

touch(Template(r"tpl1749758287133.png", record_pos=(-0.319, -0.246), resolution=(720, 1650)))

time.sleep(1)


# Gerçek klavye ile soyad yaz
safe_input_text("kaya")        