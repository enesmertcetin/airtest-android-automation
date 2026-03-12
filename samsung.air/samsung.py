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

# Türkçe klavye koordinatları
KEYBOARD_COORDS = {
    # Rakamlar (normal klavye)
    '1': (80, 1570), '2': (180, 1570), '3': (280, 1570), '4': (380, 1570), '5': (480, 1570),
    '6': (580, 1570), '7': (680, 1570), '8': (780, 1570), '9': (908, 1570), '0': (1000, 1570),
    
    # Üst sıra harfler
    'q': (65, 1714), 'w': (165, 1714), 'e': (265, 1714), 'r': (380, 1714), 't': (480, 1714),
    'y': (590, 1714), 'u': (690, 1714), 'i': (790, 1714), 'o': (906, 1714), 'p': (1000, 1714),
    
    # Orta sıra harfler
    'a': (120, 1865), 's': (220, 1865), 'd': (320, 1865), 'f': (427, 1865), 'g': (537, 1865),
    'h': (646, 1868), 'j': (750, 1864), 'k': (850, 1860), 'l': (955, 1860),
    
    # Alt sıra harfler
    'z': (220, 2013), 'x': (325, 2013), 'c': (430, 2015), 'v': (530, 2015), 'b': (640, 2015),
    'n': (740, 2015), 'm': (850, 2008),
    
    # Noktalama ve özel
    ',': (220, 2160), '.': (850, 2160), ' ': (535, 2164)
}

# Doğum tarihi için özel rakam klavyesi koordinatları
NUMBER_KEYBOARD_COORDS = {
    '1': (130, 1610), '2': (400, 1610), '3': (650, 1610),
    '4': (130, 1790), '5': (400, 1790), '6': (650, 1790),
    '7': (130, 1965), '8': (400, 1965), '9': (650, 1965),
    '0': (390, 2137)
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
            time.sleep(0.10)
        else:
            print(f"[type_with_number_keyboard] Desteklenmeyen karakter: {char}")

def type_with_keyboard(text):
    """
    Gerçek klavye koordinatlarını kullanarak metin yazar.
    Sadece küçük harflerle yazar.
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

# ANA KOD
try:
    print(f"Instance {instance_index} isleme basliyor")
    
    # Kullanıcı bilgileri oluştur
    name, surname, username, password = generate_random_user()
    gmail_username = f"{name}{surname}{random.randint(100000,999999)}".lower()  # @gmail.com olmayan kısım
    gmail_username = replace_turkish_characters(gmail_username)
    
    print(f"\n=== Instance {instance_index} HESAP BILGILERI ===")
    print(f"Gmail Username: {gmail_username}")
    print(f"Full Gmail: {gmail_username}@gmail.com")
    print(f"Sifre: {password}")
    print("===============================\n")
 
    time.sleep(1)
    start_app("com.google.android.gm")
    time.sleep(3)
    
    if exists(Template(r"tpl1749135826783.png", record_pos=(-0.352, 0.894), resolution=(1080, 2400))):
           touch(Template(r"tpl1749135826783.png", record_pos=(-0.352, 0.894), resolution=(1080, 2400)))   
    
    
    if exists(Template(r"tpl1749139085588.png", record_pos=(0.382, -0.933), resolution=(1080, 2400))):
           touch(Template(r"tpl1749139096852.png", record_pos=(0.382, -0.935), resolution=(1080, 2400)))
           touch(Template(r"tpl1749139100998.png", record_pos=(-0.057, -0.105), resolution=(1080, 2400)))
           touch(Template(r"tpl1749139121359.png", record_pos=(-0.403, -0.377), resolution=(1080, 2400)))
    else:
           touch(Template(r"tpl1749135832876.png", record_pos=(-0.392, -0.298), resolution=(1080, 2400)))

           touch(Template(r"tpl1749133582246.png", record_pos=(-0.398, -0.375), resolution=(1080, 2400)))

    time.sleep(10)
    
    touch(Template(r"tpl1747497420852.png", record_pos=(-0.233, 0.84), resolution=(360, 703)))
    time.sleep(1)
    

    touch(Template(r"tpl1749137065548.png", record_pos=(-0.347, -0.219), resolution=(1080, 2400)))
    
    time.sleep(4)

    touch(Template(r"tpl1747497438755.png", record_pos=(-0.314, -0.024), resolution=(360, 703)))
    
    time.sleep(1)
    # Gerçek klavye ile ad yaz
    safe_input_text(name)

    time.sleep(0.6)

    touch(Template(r"tpl1747497481642.png", record_pos=(-0.292, 0.257), resolution=(360, 703)))
    time.sleep(1)
    
    
    # Gerçek klavye ile soyad yaz
    safe_input_text(surname)
    touch(Template(r"tpl1749133676068.png", record_pos=(0.321, 0.057), resolution=(1080, 2400)))

    touch(Template(r"tpl1749134345230.png", record_pos=(-0.344, -0.419), resolution=(1080, 2400)))
    time.sleep(1)
    # Random gün (1-27 arası) - rakam klavyesi ile
    random_day = "{:02d}".format(random.randint(1, 27))
    
    
    safe_input_text(random_day, use_number_keyboard=True)
    
    touch(Template(r"tpl1749137092249.png", record_pos=(-0.051, -0.419), resolution=(1080, 2400)))

    
    touch(Template(r"tpl1749137098386.png", record_pos=(-0.03, 0.015), resolution=(1080, 2400)))

    
    touch(Template(r"tpl1749137106539.png", record_pos=(0.245, -0.419), resolution=(1080, 2400)))
    time.sleep(1)
    
    
    # Random yıl (1970-1998 arası) - rakam klavyesi ile
    random_year = str(random.randint(1970, 1998))
    safe_input_text(random_year, use_number_keyboard=True)
    
    
    touch(Template(r"tpl1749137119156.png", record_pos=(-0.304, -0.221), resolution=(1080, 2400)))
    touch(Template(r"tpl1749137126018.png", record_pos=(-0.326, 0.078), resolution=(1080, 2400)))

    touch(Template(r"tpl1749133721723.png", record_pos=(0.322, 0.877), resolution=(1080, 2400)))

    time.sleep(2)
    
    if exists(Template(r"tpl1749134263433.png", record_pos=(0.002, -0.718), resolution=(1080, 2400))):
        touch(Template(r"tpl1749134270441.png", record_pos=(-0.045, -0.062), resolution=(1080, 2400)))
        time.sleep(1)

    # Gmail username'i gerçek klavye ile yaz
    time.sleep(1)
    safe_input_text(gmail_username)
    
    touch(Template(r"tpl1749133745485.png", record_pos=(0.323, 0.059), resolution=(1080, 2400)))
    
    time.sleep(2)

    touch(Template(r"tpl1749137195333.png", record_pos=(-0.214, -0.722), resolution=(1080, 2400)))
    
    touch(Template(r"tpl1749137207406.png", record_pos=(-0.343, -0.356), resolution=(1080, 2400)))
    time.sleep(2)
    
    # Şifreyi gerçek klavye ile yaz
    safe_input_text(password)
    time.sleep(0.5)
    touch(Template(r"tpl1749137215284.png", record_pos=(0.319, 0.876), resolution=(1080, 2400)))

    time.sleep(8)
    
    if exists(Template(r"tpl1749133923497.png", record_pos=(0.001, -0.725), resolution=(1080, 2400))):
        touch(Template(r"tpl1749133906694.png", record_pos=(0.322, 0.876), resolution=(1080, 2400)))
    else:
        sys.exit(1)
        
    time.sleep(6)    
        
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])           
    
    touch(Template(r"tpl1749133980301.png", record_pos=(0.222, 0.849), resolution=(1080, 2400)))

    time.sleep(1)
    
    if exists(Template(r"tpl1747827085823.png", record_pos=(0.3, 0.401), resolution=(360, 703))):
        touch(Template(r"tpl1747827092583.png", record_pos=(0.297, 0.401), resolution=(360, 703)))

    time.sleep(7)   
    
    kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail.com"
    
    save_gmail_to_file(gmail_username, password, kurtarma, model, size_info)
    
    # İşlem başarılı - sadece dosyaya kaydet
    print(f"\n=== HESAP BAŞARIYLA OLUŞTURULDU ===")
    print(f"Gmail: {gmail_username}@gmail.com")
    print(f"Şifre: {password}")
    print("================================\n")
    
    # Sadece dosyaya kaydet
    sys.exit(0)
    
    print(f"Instance {instance_index} başarıyla tamamlandı")
    
except Exception as e:
    print(f"Instance {instance_index} Hata: {e}")
    print(f"Instance {instance_index} hata nedeniyle islemi sonlandiriliyor...")
    sys.exit(1)