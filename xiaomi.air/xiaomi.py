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

# Ana klavyeye (harf klavyesine) dönmek için koordinat
SWITCH_TO_LETTER_KEYBOARD = (61, 1500)

# Klavye durumu takibi
current_keyboard_mode = "letter"  # "letter" veya "number"

def close_all_apps():
    """Android'deki tüm açık uygulamaları kapatır"""
    try:
        print("[close_all_apps] Tüm uygulamalar kapatılıyor...")
        
        # Ana ekrana git
        keyevent("HOME")
        time.sleep(2)
        
        # Recent apps ekranını aç
        keyevent("KEYCODE_APP_SWITCH") 
        time.sleep(3)
        
        # Clear all butonunu aramaya çalış (farklı cihazlarda farklı yerlerde olabilir)
        possible_clear_coords = [
            (359, 1434),   # Üst ortada
 
        ]
        
        for coord in possible_clear_coords:
            try:
                touch(coord)
                time.sleep(1)
                break
            except:
                continue
        
        # Alternatif: Shell komutu ile uygulamaları kapat
        try:
            # Çalışan uygulamaları al
            running_apps = device().shell("pm list packages -3").strip().split('\n')
            for app_line in running_apps:
                if 'package:' in app_line:
                    package = app_line.replace('package:', '').strip()
                    if package and package not in ['com.android.settings']:  # Settings'i kapatma
                        try:
                            device().shell(f"am force-stop {package}")
                        except:
                            pass
        except Exception as e:
            print(f"[close_all_apps] Shell komutu hatası: {e}")
        
        # Ana ekrana tekrar dön
        keyevent("HOME")
        time.sleep(2)
        
        print("[close_all_apps] Tüm uygulamalar kapatıldı")
        
    except Exception as e:
        print(f"[close_all_apps] Genel hata: {e}")
        # Hata olsa bile ana ekrana dön
        keyevent("HOME")
        time.sleep(2)

def reset_keyboard_state():
    """Klavye durumunu sıfırlar"""
    global current_keyboard_mode
    current_keyboard_mode = "letter"
    print("[reset_keyboard_state] Klavye durumu sıfırlandı")

def switch_to_number_keyboard():
    """Sayı klavyesine geçer"""
    global current_keyboard_mode
    if current_keyboard_mode != "number":
        touch(SWITCH_TO_NUMBER_KEYBOARD)
        time.sleep(0.5)
        current_keyboard_mode = "number"
        print("[Klavye] Sayı klavyesine geçildi")

def switch_to_letter_keyboard():
    """Harf klavyesine geçer"""
    global current_keyboard_mode
    if current_keyboard_mode != "letter" and SWITCH_TO_LETTER_KEYBOARD:
        touch(SWITCH_TO_LETTER_KEYBOARD)
        time.sleep(0.5)
        current_keyboard_mode = "letter"
        print("[Klavye] Harf klavyesine geçildi")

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
    Sayıları bir arada yazar, sonra harf klavyesine döner.
    """
    if not text:
        print("[type_with_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_keyboard] Yazılıyor: {text}")
    
    i = 0
    while i < len(text):
        char = text[i]
        char_lower = char.lower()
        
        if char.isdigit():
            # Sayı bloğu başladı - tüm ardışık sayıları topla
            number_sequence = ""
            while i < len(text) and text[i].isdigit():
                number_sequence += text[i]
                i += 1
            
            # Sayı klavyesine geç ve tüm sayıları yaz
            switch_to_number_keyboard()
            for digit in number_sequence:
                if digit in NUMBER_KEYBOARD_NORMAL:
                    touch(NUMBER_KEYBOARD_NORMAL[digit])
                    time.sleep(0.10)
            
            # Sayıları bitirdikten sonra harf klavyesine dön
            switch_to_letter_keyboard()
            
        elif char_lower in KEYBOARD_COORDS:
            # Harf yazacağız - harf klavyesinde olduğumuzu garantile
            switch_to_letter_keyboard()
            touch(KEYBOARD_COORDS[char_lower])
            time.sleep(0.10)
            i += 1
        else:
            print(f"[type_with_keyboard] Desteklenmeyen karakter: {char}")
            i += 1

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

# Debug ve exit işlemleri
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
    # Exit'i engellemek için pass - döngü devam edecek
    print(f"[UYARI] sys.exit({code}) engellendi - döngü devam ediyor")

sys.exit = logged_exit

# Cihaz bilgileri ve bağlantı
def get_device_info():
    """Cihaz bilgilerini alır"""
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
    else:
        model = "Unknown"
        size_info = "Unknown"

    return instance_index, device_serial, model, size_info

def reconnect(max_try=3):
    """Cihaz yeniden bağlantısı"""
    SERIAL = G.DEVICE.uuid
    DEVICE_URI = (
        f"Android:///{SERIAL}"
        "?cap_method=MINICAP&ori_method=ADBORI&touch_method=MAXTOUCH"
    )
    
    for i in range(max_try):
        try:
            print("[!] Baglanti koptu - yeniden baglaniliyor...")
            G.DEVICE = connect_device(DEVICE_URI)
            return True
        except Exception as e:
            print(f"    Yeniden baglanti basarisiz ({e}) - deneme {i+1}/{max_try}")
            time.sleep(2)
    
    print("Yeniden baglanti tamamen basarisiz!")
    return False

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

    # Fallback
    name = random.choice(names)
    surname = random.choice(surnames)
    name = replace_turkish_characters(name)
    surname = replace_turkish_characters(surname)
    random_number = ''.join(random.choices(string.digits, k=6))
    username = f"{name}{surname}a{random_number}".lower()
    password = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return name, surname, username, password

def save_gmail_to_file(gmail_username, password, kurtarma, device_model, screen_size):
    """Gmail'i gmailler.txt dosyasına kaydet"""
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        
        if "Physical size:" in screen_size:
            dimensions = screen_size.split("Physical size:")[-1].strip()
        else:
            dimensions = screen_size.strip()
            
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}:{device_model}:{dimensions}\n")
        print(f"Gmail dosyaya kaydedildi: {gmail_full}")
    except Exception as e:
        print(f"Gmail kayit hatasi: {e}")

def create_gmail_account(instance_index, model, size_info):
    """Gmail hesabı oluşturma ana fonksiyonu"""
    try:
        print(f"\n=== Instance {instance_index} Gmail Oluşturma Başlıyor ===")
        
        # Kullanıcı bilgileri oluştur
        name, surname, username, password = generate_random_user()
        gmail_username = f"{name}{surname}{random.randint(100000,999999)}".lower()
        gmail_username = replace_turkish_characters(gmail_username)
        
        print(f"Gmail Username: {gmail_username}")
        print(f"Full Gmail: {gmail_username}@gmail.com")
        print(f"Sifre: {password}")
        
        # Ana Gmail oluşturma işlemi
        keyevent("HOME")
        time.sleep(2)
        touch(Template(r"tpl1749761827481.png", record_pos=(0.367, 0.204), resolution=(720, 1650)))
        time.sleep(7)
        
        touch(Template(r"tpl1749761842161.png", record_pos=(0.419, -0.637), resolution=(720, 1650)))
        
        time.sleep(10)
        if exists(Template(r"tpl1749761860823.png", record_pos=(0.435, -0.637), resolution=(720, 1650))):
            time.sleep(1)
        else:
            raise Exception("Beklenen ekran görünmedi")

        start_app("com.android.settings")

        # Settings işlemleri
        for _ in range(8):
            swipe([0.5, 0.4], [0.5, 0.1])
        
        touch(Template(r"tpl1749758209718.png", record_pos=(-0.212, 0.328), resolution=(720, 1650)))
        time.sleep(1)
        
        touch(Template(r"tpl1749758235183.png", record_pos=(-0.293, 0.247), resolution=(720, 1650)))
        time.sleep(1)
        
        touch(Template(r"tpl1749758241307.png", record_pos=(-0.147, -0.275), resolution=(720, 1650)))
        time.sleep(15)
        
        touch(Template(r"tpl1749758261727.png", record_pos=(-0.279, 0.139), resolution=(720, 1650)))
        time.sleep(1)

        if exists(Template(r"tpl1749758269202.png", record_pos=(-0.347, 0.278), resolution=(720, 1650))):
            touch(Template(r"tpl1749758273429.png", record_pos=(-0.343, 0.281), resolution=(720, 1650)))

        time.sleep(5)

        # Ad girişi
        touch(Template(r"tpl1749758281700.png", record_pos=(-0.365, -0.467), resolution=(720, 1650)))
        time.sleep(1)
        safe_input_text(name)
        time.sleep(0.6)

        # Soyad girişi
        touch(Template(r"tpl1749758287133.png", record_pos=(-0.319, -0.246), resolution=(720, 1650)))
        time.sleep(1)
        safe_input_text(surname)
        
        if exists(Template(r"tpl1749762450681.png", record_pos=(-0.36, -0.469), resolution=(720, 1650))):
            touch(Template(r"tpl1749762459869.png", record_pos=(-0.36, -0.471), resolution=(720, 1650)))
            safe_input_text(name)
            


        touch(Template(r"tpl1749758300946.png", record_pos=(0.324, 0.197), resolution=(720, 1650)))
        time.sleep(2)

        # Doğum tarihi
        touch(Template(r"tpl1749758310345.png", record_pos=(-0.347, -0.465), resolution=(720, 1650)))
        time.sleep(1)
        
        random_day = "{:02d}".format(random.randint(1, 27))
        safe_input_text(random_day, use_number_keyboard=True)
        
        touch(Template(r"tpl1749758323568.png", record_pos=(-0.058, -0.471), resolution=(720, 1650)))
        touch(Template(r"tpl1749758328430.png", record_pos=(-0.032, -0.042), resolution=(720, 1650)))
        touch(Template(r"tpl1749758333765.png", record_pos=(0.253, -0.468), resolution=(720, 1650)))
        time.sleep(1)
        
        random_year = str(random.randint(1970, 1998))
        safe_input_text(random_year, use_number_keyboard=True)
        
        touch(Template(r"tpl1749758342280.png", record_pos=(-0.308, -0.269), resolution=(720, 1650)))
        touch(Template(r"tpl1749758347695.png", record_pos=(-0.332, 0.025), resolution=(720, 1650)))
        touch(Template(r"tpl1749758351328.png", record_pos=(0.332, 0.911), resolution=(720, 1650)))
        time.sleep(4)
        
        if exists(Template(r"tpl1749134263433.png", record_pos=(0.002, -0.718), resolution=(1080, 2400))):
            touch(Template(r"tpl1749134270441.png", record_pos=(-0.045, -0.062), resolution=(1080, 2400)))
            time.sleep(1)

        # Gmail username girişi
        time.sleep(1)
        safe_input_text(gmail_username)
        touch(Template(r"tpl1749758376004.png", record_pos=(0.321, 0.197), resolution=(720, 1650)))
        time.sleep(2)

        # Şifre girişi
        touch(Template(r"tpl1749758387229.png", record_pos=(-0.219, -0.769), resolution=(720, 1650)))
        touch(Template(r"tpl1749758393720.png", record_pos=(-0.34, -0.404), resolution=(720, 1650)))
        time.sleep(2)
        
        safe_input_text(password)
        time.sleep(0.5)
        touch(Template(r"tpl1749758404804.png", record_pos=(0.326, 0.201), resolution=(720, 1650)))
        time.sleep(8)

        # Telefon doğrulama kontrolü
        if exists(Template(r"tpl1749758425645.png", record_pos=(0.001, -0.769), resolution=(720, 1650))):
            for _ in range(7):
                swipe([0.5, 0.4], [0.5, 0.1])
            touch(Template(r"tpl1749758452352.png", record_pos=(-0.397, 0.885), resolution=(720, 1650)))
            time.sleep(2)
            touch(Template(r"tpl1749758474618.png", record_pos=(0.321, 0.914), resolution=(720, 1650)))

        # Hata kontrolü
        if exists(Template(r"tpl1749760909131.png", record_pos=(0.004, -0.724), resolution=(720, 1650))):
            raise Exception("Hesap oluşturma hatası tespit edildi")

        # Devam et
        for _ in range(7):
            swipe([0.5, 0.4], [0.5, 0.1])
        
        touch(Template(r"tpl1749133980301.png", record_pos=(0.222, 0.849), resolution=(1080, 2400)))
        time.sleep(1)
        
        if exists(Template(r"tpl1747827085823.png", record_pos=(0.3, 0.401), resolution=(360, 703))):
            touch(Template(r"tpl1747827092583.png", record_pos=(0.297, 0.401), resolution=(360, 703)))

        time.sleep(7)

        # Kurtarma email'i oluştur ve kaydet
        kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail.com"
        save_gmail_to_file(gmail_username, password, kurtarma, model, size_info)

        # Final işlemler
        start_app("com.android.settings")
        time.sleep(2)
        touch(Template(r"tpl1749760705741.png", record_pos=(-0.217, 0.329), resolution=(720, 1650)))
        touch(Template(r"tpl1749758626128.png", record_pos=(-0.192, 0.688), resolution=(720, 1650)))
        touch(Template(r"tpl1749758639780.png", record_pos=(0.004, 0.938), resolution=(720, 1650)))
        time.sleep(1)
        touch(Template(r"tpl1749758644982.png", record_pos=(-0.267, 0.668), resolution=(720, 1650)))
        time.sleep(1)
        touch(Template(r"tpl1749758650960.png", record_pos=(0.226, 0.868), resolution=(720, 1650)))
        time.sleep(1)

        print(f"\n=== HESAP BAŞARIYLA OLUŞTURULDU ===")
        print(f"Gmail: {gmail_username}@gmail.com")
        print(f"Şifre: {password}")
        print("================================\n")
        
        return True

    except Exception as e:
        print(f"Gmail oluşturma hatası: {e}")
        debug_log(f"Gmail oluşturma hatası: {e}", "ERROR")
        return False

# ANA DÖNGÜ
def main():
    print("=== Gmail Oluşturucu Sürekli Döngü Başlatılıyor ===")
    
    cycle_count = 0
    
    while True:
        cycle_count += 1
        print(f"\n{'='*50}")
        print(f"DÖNGÜ {cycle_count} BAŞLIYOR")
        print(f"{'='*50}")
        
        try:
            # Tüm uygulamaları kapat
            close_all_apps()
            time.sleep(3)
            
            # Klavye durumunu sıfırla
            reset_keyboard_state()
            
            # Cihaz bilgilerini al
            instance_index, device_serial, model, size_info = get_device_info()
            
            print(f"Kullanilan instance index: {instance_index}")
            
            # Gmail hesabı oluştur
            success = create_gmail_account(instance_index, model, size_info)
            
            if success:
                print(f"✅ DÖNGÜ {cycle_count} BAŞARILI!")
            else:
                print(f"❌ DÖNGÜ {cycle_count} BAŞARISIZ - Tekrar deneniyor...")
                
        except Exception as e:
            print(f"❌ DÖNGÜ {cycle_count} GENEL HATA: {e}")
            debug_log(f"Döngü {cycle_count} genel hata: {e}", "ERROR")
            
            # Bağlantı problemi varsa yeniden bağlan
            try:
                if not reconnect():
                    print("Bağlantı yenilenemedikten sonra devam ediliyor...")
            except:
                pass
        
        print(f"\n🕐 10 dakika bekleniyor... (Döngü {cycle_count} tamamlandı)")
        print(f"Sonraki çalışma: {time.strftime('%H:%M:%S', time.localtime(time.time() + 600))}")
        
        # 10 dakika bekle (600 saniye)
        time.sleep(600)

# Script başlatma
if __name__ == "__main__":
    main()