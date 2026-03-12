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
import subprocess
import uiautomator2 as u2
from airtest.core.api import connect_device, G
from socket import error as SockErr, timeout as SockTimeout
#import mysql.connector
#from mysql.connector import Error

# =================== GERÇEK VIRTUAL KEYBOARD FONKSİYONLARI ===================

class RealKeyboardInput:
    def __init__(self):
        """
        UIAutomator2 ile gerçek klavye eventi gönderir - Yosemite gibi
        """
        device_serial = G.DEVICE.uuid if hasattr(G, 'DEVICE') and G.DEVICE else None
        try:
            if device_serial:
                self.d = u2.connect(device_serial)
            else:
                self.d = u2.connect()  # USB bağlı cihaz
            print("[RealKeyboardInput] UIAutomator2 bağlantısı başarılı")
        except Exception as e:
            print(f"[RealKeyboardInput] UIAutomator2 bağlantı hatası: {e}")
            self.d = None
    
    def real_virtual_keyboard_input(self, text, typing_speed='human'):
        """
        GERÇEK virtual keyboard events - Yosemite gibi
        UIAutomator2'nin send_keys metodu gerçek InputMethodEditor kullanır
        """
        if not text or not self.d:
            print("[real_virtual_keyboard_input] Boş değer veya bağlantı yok.")
            return False
        
        # Hız konfigürasyonları (WPM - Words Per Minute)
        speed_configs = {
            'slow': {'wpm': random.randint(1000, 3000), 'pause_chance': 0.15},
            'human': {'wpm': random.randint(1000, 3000), 'pause_chance': 0.08}, 
            'fast': {'wpm': random.randint(1000, 3000), 'pause_chance': 0.03}
        }
        
        config = speed_configs.get(typing_speed, speed_configs['human'])
        
        # Karakter başına gecikme hesapla
        chars_per_minute = config['wpm'] * 5
        base_delay = 60.0 / chars_per_minute
        
        print(f"[real_virtual_keyboard_input] GERÇEK klavye ile yazılıyor: '{text}' (Hız: {config['wpm']} WPM)")
        
        try:
            # Metni karakterlere böl ve tek tek gönder
            for i, char in enumerate(str(text)):
                # UIAutomator2'nin send_keys metodu gerçek IME kullanır
                self.d.send_keys(char, clear=False)
                
                # İnsan benzeri gecikme
                actual_delay = base_delay + random.uniform(-base_delay*0.3, base_delay*0.5)
                
                # Rastgele duraksama
                if random.random() < config['pause_chance']:
                    actual_delay += random.uniform(0.2, 0.6)
                
                # Her 8-12 karakterde bir uzun dur
                if i > 0 and i % random.randint(8, 12) == 0:
                    actual_delay += random.uniform(0.1, 0.4)
                
                time.sleep(max(0.03, actual_delay))
            
            return True
            
        except Exception as e:
            print(f"[real_virtual_keyboard_input] Hata: {e}")
            return False

# Global klavye instance
real_keyboard = None

def init_real_keyboard():
    """
    Gerçek klavye sistemini başlat
    """
    global real_keyboard
    try:
        real_keyboard = RealKeyboardInput()
        print("[init_real_keyboard] Gerçek klavye sistemi hazır")
        return True
    except Exception as e:
        print(f"[init_real_keyboard] Klavye sistemi başlatılamadı: {e}")
        return False

def yosemite_like_input(text, speed='human'):
    """
    Yosemite gibi gerçek virtual keyboard input
    """
    if not text:
        print("[yosemite_like_input] Boş değer gönderildi.")
        return
    
    # İlk çalışmada klavye sistemini başlat
    if real_keyboard is None:
        init_real_keyboard()
    
    print(f"[yosemite_like_input] Gerçek klavye eventi gönderiliyor: '{text}'")
    
    # Gerçek klavye ile dene
    if real_keyboard and real_keyboard.real_virtual_keyboard_input(text, speed):
        return
    
    # Fallback: ADB (eski yöntem)
    print("[yosemite_like_input] Fallback: ADB kullanılıyor")
    device_serial = G.DEVICE.uuid if hasattr(G, 'DEVICE') and G.DEVICE else ""
    
    for char in str(text):
        try:
            if char == ' ':
                cmd = f"adb {'-s ' + device_serial if device_serial else ''} shell input keyevent KEYCODE_SPACE"
            elif char.isalpha():
                keycode = f"KEYCODE_{char.upper()}"
                cmd = f"adb {'-s ' + device_serial if device_serial else ''} shell input keyevent {keycode}"
            elif char.isdigit():
                cmd = f"adb {'-s ' + device_serial if device_serial else ''} shell input keyevent KEYCODE_{char}"
            else:
                escaped_char = char.replace("'", "\\'").replace('"', '\\"')
                cmd = f"adb {'-s ' + device_serial if device_serial else ''} shell input text '{escaped_char}'"
            
            subprocess.run(cmd, shell=True, capture_output=True)
            time.sleep(0.1)
        except Exception as e:
            print(f"[yosemite_like_input] Fallback char hatası: {e}")

# Ana kullanım fonksiyonu
def enhanced_real_input_text(value, speed='human'):
    """
    Gerçek virtual keyboard events ile text input - Yosemite gibi
    """
    if not value:
        print("[enhanced_real_input_text] Boş değer gönderildi.")
        return
    
    yosemite_like_input(str(value), speed)

# =================== ESKİ FONKSİYONLAR ===================

# Tüm instance'lar için sabit proxy yapılandırması
FIXED_PROXY = {
    'ip': '51.79.24.25',
    'port' : '5959',
    'user': 'YOUR_PROXY_USER',
    'pass': 'YOUR_PROXY_PASSWORD'
}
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


def generate_random_user():
    """
    Karmaşık username'ler ile kullanıcı oluşturucu - her şey bu fonksiyon içinde
    """
    names = ["Ayse", "Fatma", "Zeynep", "Elif", "Meryem", "Hatice", "Esra", "Emine", "Selin", "Gul", 
             "Busra", "Tugba", "Sibel", "Pinar", "Deniz", "Ceren", "Ece", "Melike", "Irem", "Yasemin",
             "Gamze", "Ozge", "Burcu", "Cansu", "Duygu", "Ebru", "Funda", "Gizem", "Hulya", "Ilknur"]
    surnames = ["Yilmaz", "Celik", "Demir", "Kaya", "Sahin", "Yildiz", "Ozdemir", "Kilic", "Aslan", "Kurt",
                "Ozkan", "Dogan", "Acar", "Arslan", "Polat", "Korkmaz", "Cakir", "Erdogan", "Aydin", "Karaca",
                "Koc", "Ozturk", "Sezer", "Bulut", "Aksu", "Bozkurt", "Coskun", "Duran", "Eroglu", "Kara"] 

    try:
        response = requests.get("https://randomuser.me/api/?gender=female&nat=tr", timeout=10)
        if response.status_code == 200:
            data = response.json()
            user_data = data.get("results", [{}])[0]
            first = user_data.get("name", {}).get("first", "").capitalize()
            last = user_data.get("name", {}).get("last", "").capitalize()

            if first and last:
                name = replace_turkish_characters(first)
                surname = replace_turkish_characters(last)
            else:
                name = random.choice(names)
                surname = random.choice(surnames)
                name = replace_turkish_characters(name)
                surname = replace_turkish_characters(surname)
        else:
            name = random.choice(names)
            surname = random.choice(surnames)
            name = replace_turkish_characters(name)
            surname = replace_turkish_characters(surname)
    except Exception as e:
        print(f"[generate_random_user] API hatası: {e}")
        name = random.choice(names)
        surname = random.choice(surnames)
        name = replace_turkish_characters(name)
        surname = replace_turkish_characters(surname)

    # =================== KARMAŞIK USERNAME ÜRETİCİ ===================
    
    name_clean = name.lower()
    surname_clean = surname.lower()
    
    # Random string üreticileri
    def get_random_string(length=4):
        return ''.join(random.choices(string.ascii_lowercase, k=length))
    
    def get_mixed_string(length=5):
        chars = string.ascii_lowercase + string.digits
        return ''.join(random.choices(chars, k=length))
    
    def get_complex_numbers():
        return random.choice([
            str(random.randint(100000, 999999)),      # 6 haneli
            str(random.randint(10000, 99999)),        # 5 haneli
            str(random.randint(1000, 9999)),          # 4 haneli
            f"{random.randint(100, 999)}{random.randint(100, 999)}",  # iki 3'lü
            f"{random.randint(10, 99)}{random.randint(1000, 9999)}",  # 2+4
        ])
    
    def get_scattered_mix():
        return ''.join([random.choice(string.ascii_lowercase + string.digits) for _ in range(3)])
    
    # Karmaşık pattern'ler
    patterns = [
        'name_randomstring_numbers',           # ayserandomstr847293
        'name_numbers_randomstring',           # ayse847randomstr293
        'surname_randomstring_complex',        # demirrandomstr847293
        'mixed_name_scattered_random',         # ay8r4se7randomstr293
        'name_abbreviated_random_complex',     # aysedmrandomstr847
        'randomstring_name_surname_numbers',   # randomstraysedemir847
        'numbers_name_random_surname',         # 847ayserandomdemir
        'name_fragmented_random_numbers',      # ay8r4randomse293demir
        'complex_random_name_numbers',         # randomstr847ayse293
        'surname_mixed_random_complex',        # dem8r4randomir293
        'random_numbers_name_complex',         # randomstr847ayse293blue
        'name_numbers_random_surname',         # ayse847randomdemir
        'scattered_random_name_mix',           # r8a4naysedomstr293
        'numbers_random_scattered_name',       # 84randomstr7ayse293
        'complex_random_mix_numbers',          # randomstr8ay4se293
        'name_random_surname_scattered',       # ayserandomdemix847
        'random_prefix_name_numbers',          # randomstrayse847293
        'name_suffix_random_numbers',          # ayserandomsuffix847
        'interleaved_random_complex',          # a8yrandoms4e293
        'random_numbers_interleaved_name'      # rand84ayse29str
    ]
    
    pattern = random.choice(patterns)
    random_str = get_random_string(random.randint(3, 6))
    
    # Pattern'e göre username oluştur
    if pattern == 'name_randomstring_numbers':
        numbers = get_complex_numbers()
        username = f"{name_clean}{random_str}{numbers}"
        
    elif pattern == 'name_numbers_randomstring':
        num1 = random.randint(100, 999)
        username = f"{name_clean}{num1}{random_str}{random.randint(100, 999)}"
        
    elif pattern == 'surname_randomstring_complex':
        numbers = get_complex_numbers()
        username = f"{surname_clean}{random_str}{numbers}"
        
    elif pattern == 'mixed_name_scattered_random':
        mid_point = len(name_clean) // 2
        scattered = get_scattered_mix()
        username = f"{name_clean[:mid_point]}{scattered}{name_clean[mid_point:]}{random_str}{random.randint(100, 999)}"
        
    elif pattern == 'name_abbreviated_random_complex':
        surname_abbr = surname_clean[:2] if len(surname_clean) >= 2 else surname_clean
        numbers = get_complex_numbers()
        username = f"{name_clean}{surname_abbr}{random_str}{numbers}"
        
    elif pattern == 'randomstring_name_surname_numbers':
        numbers = random.randint(100, 999)
        username = f"{random_str}{name_clean}{surname_clean}{numbers}"
        
    elif pattern == 'numbers_name_random_surname':
        numbers = random.randint(100, 999)
        username = f"{numbers}{name_clean}{random_str}{surname_clean}"
        
    elif pattern == 'name_fragmented_random_numbers':
        scattered1 = get_scattered_mix()
        scattered2 = get_scattered_mix()
        username = f"{name_clean[:2]}{scattered1}{random_str}{name_clean[2:]}{scattered2}{surname_clean}"
        
    elif pattern == 'complex_random_name_numbers':
        numbers = get_complex_numbers()
        username = f"{random_str}{numbers}{name_clean}{random.randint(100, 999)}"
        
    elif pattern == 'surname_mixed_random_complex':
        mid_point = len(surname_clean) // 2
        scattered = get_scattered_mix()
        username = f"{surname_clean[:mid_point]}{scattered}{random_str}{surname_clean[mid_point:]}{random.randint(100, 999)}"
        
    elif pattern == 'random_numbers_name_complex':
        numbers = get_complex_numbers()
        extra_random = get_random_string(3)
        username = f"{random_str}{numbers}{name_clean}{extra_random}"
        
    elif pattern == 'name_numbers_random_surname':
        numbers = random.randint(100, 999)
        username = f"{name_clean}{numbers}{random_str}{surname_clean}"
        
    elif pattern == 'scattered_random_name_mix':
        scattered1 = get_scattered_mix()
        scattered2 = get_scattered_mix()
        username = f"{random_str[:2]}{scattered1}{name_clean}{surname_clean[:2]}{random_str[2:]}{scattered2}"
        
    elif pattern == 'numbers_random_scattered_name':
        num1 = random.randint(10, 99)
        num2 = random.randint(10, 99)
        username = f"{num1}{random_str}{num2}{name_clean}{random.randint(100, 999)}"
        
    elif pattern == 'complex_random_mix_numbers':
        numbers = get_complex_numbers()
        scattered = get_scattered_mix()
        username = f"{random_str}{scattered}{name_clean[:2]}{numbers}"
        
    elif pattern == 'name_random_surname_scattered':
        scattered = get_scattered_mix()
        username = f"{name_clean}{random_str}{surname_clean[:3]}{scattered}{random.randint(100, 999)}"
        
    elif pattern == 'random_prefix_name_numbers':
        numbers = get_complex_numbers()
        username = f"{random_str}{name_clean}{numbers}"
        
    elif pattern == 'name_suffix_random_numbers':
        suffix_random = get_random_string(4)
        numbers = get_complex_numbers()
        username = f"{name_clean}{suffix_random}{numbers}"
        
    elif pattern == 'interleaved_random_complex':
        result = ""
        name_chars = list(name_clean)
        random_chars = list(random_str)
        
        max_len = max(len(name_chars), len(random_chars))
        for i in range(max_len):
            if i < len(name_chars):
                result += name_chars[i]
            if i < len(random_chars) and random.random() > 0.5:
                result += random_chars[i]
            if i % 3 == 0 and random.random() > 0.7:
                result += str(random.randint(0, 9))
        
        username = result + str(random.randint(100, 999))
        
    elif pattern == 'random_numbers_interleaved_name':
        num_start = random.randint(10, 99)
        num_mid = random.randint(10, 99)
        mid_point = len(random_str) // 2
        username = f"{random_str[:mid_point]}{num_start}{name_clean}{num_mid}{random_str[mid_point:]}"
    
    # Ekstra karmaşıklık katmanları
    if random.random() < 0.4:  # %40 ihtimalle ekstra random karakterler
        extra_chars = get_mixed_string(random.randint(2, 4))
        if random.random() > 0.5:
            username = extra_chars + username
        else:
            username = username + extra_chars
    
    # Bazen ortasına sayı serpiştirelim
    if random.random() < 0.3:  # %30 ihtimalle
        mid_point = len(username) // 2
        extra_nums = str(random.randint(10, 999))
        username = username[:mid_point] + extra_nums + username[mid_point:]
    
    # Minimum ve maksimum uzunluk kontrolü
    while len(username) < 10:
        username += get_mixed_string(2)
    
    if len(username) > 30:
        username = username[:25] + str(random.randint(10000, 99999))

    # =================== PASSWORD ÜRETİCİ ===================
    
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=random.randint(12, 16)))
    if not any(c.isupper() for c in password):
        password = password[:-1] + random.choice(string.ascii_uppercase)
    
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

# =================== ANA KOD ===================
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
    print(f"Proxy: {FIXED_PROXY['ip']}:{FIXED_PROXY['port']}")
    print("===============================\n")
    

    # DEĞIŞIKLIK: text("t") yerine gerçek klavye
    enhanced_real_input_text("t", 'fast')
    time.sleep(1)
    enhanced_real_input_text("t", 'fast')
    
    # Güvenli snapshot denemesi
    try:
        G.DEVICE.snapshot()
    except (SockErr, SockTimeout, ConnectionAbortedError):
        reconnect()    
    
    time.sleep(1)
    start_app("com.android.vending")
    
    touch(Template(r"tpl1749061498144.png", record_pos=(-0.001, 0.453), resolution=(393, 676))) or touch(Template(r"tpl1749077056226.png", record_pos=(-0.022, 0.495), resolution=(320, 565)))


    time.sleep(13)
    
    touch(Template(r"tpl1747497420852.png", record_pos=(-0.233, 0.84), resolution=(360, 703)))
 
    touch(Template(r"tpl1749067364705.png", record_pos=(-0.184, 0.392), resolution=(393, 736)))
    
    time.sleep(3)

    touch(Template(r"tpl1747497438755.png", record_pos=(-0.314, -0.024), resolution=(360, 703)))
    time.sleep(1)
   
    # DEĞIŞIKLIK: text(name) yerine gerçek klavye
    enhanced_real_input_text(name, 'human')

    time.sleep(0.6)

    touch(Template(r"tpl1747497481642.png", record_pos=(-0.292, 0.257), resolution=(360, 703)))
    time.sleep(1)
    
    # DEĞIŞIKLIK: text(surname) yerine gerçek klavye
    enhanced_real_input_text(surname, 'human')
    keyevent("KEYCODE_ENTER")
    
    time.sleep(5) 

    touch(Template(r"tpl1748965723265.png", record_pos=(-0.172, -0.432), resolution=(360, 703)))

    touch(Template(r"tpl1749067400355.png", record_pos=(-0.34, -0.242), resolution=(393, 736)))

    # Random gün (1-27 arası)
    random_day = "{:02d}".format(random.randint(1, 27))
    
    time.sleep(1)
    # DEĞIŞIKLIK: text(random_day) yerine gerçek klavye
    enhanced_real_input_text(random_day, 'human')
    time.sleep(1)
    keyevent("KEYCODE_TAB")
    time.sleep(1)
    keyevent("KEYCODE_ENTER")
    time.sleep(1)
    keyevent("KEYCODE_DPAD_DOWN")
    keyevent("KEYCODE_DPAD_DOWN")
    keyevent("KEYCODE_ENTER")
    
    keyevent("KEYCODE_TAB")
    time.sleep(1)
    
    # Random yıl (1970-1998 arası)
    random_year = str(random.randint(1970, 1998))
    
    # DEĞIŞIKLIK: text(random_year) yerine gerçek klavye
    enhanced_real_input_text(random_year, 'human')
    time.sleep(1)
    touch(Template(r"tpl1749067448244.png", record_pos=(-0.302, -0.033), resolution=(393, 736)))

    time.sleep(1)    
    keyevent("KEYCODE_ENTER") 
    keyevent("KEYCODE_TAB")

    keyevent("KEYCODE_ENTER") 

    time.sleep(3)

    if exists(Template(r"tpl1747497586878.png", record_pos=(-0.039, 0.326), resolution=(360, 703))) or exists(Template(r"tpl1747501215686.png", record_pos=(-0.017, -0.562), resolution=(360, 703))):
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        touch(Template(r"tpl1747593315164.png", record_pos=(-0.05, 0.054), resolution=(360, 703)))
        time.sleep(1)

    else:
        time.sleep(0.1) 

    # DEĞIŞIKLIK: text(gmail_username) yerine gerçek klavye
    enhanced_real_input_text(gmail_username, 'slow')  # Gmail username için yavaş yazma

    keyevent("KEYCODE_TAB")
    time.sleep(1)
    
    keyevent("KEYCODE_ENTER") 
    
    time.sleep(2)
    
    if exists(Template(r"tpl1747500962486.png", record_pos=(-0.189, 0.324), resolution=(360, 703))):
        touch(Template(r"tpl1747500969861.png", record_pos=(0.017, 0.179), resolution=(360, 703)))
        time.sleep(0.4)
        enhanced_real_input_text(gmail_username, 'human')
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")        
        touch(Template(r"tpl1747499037679.png", record_pos=(0.244, 0.821), resolution=(360, 703)))


        

    
    try:
        touch(Template(r"tpl1747501775699.png", record_pos=(-0.311, -0.143), resolution=(360, 703)))
    except Exception as e:
        print(f"Hata oluştu: {e}")        

    time.sleep(1)        
    try:
        touch(Template(r"tpl1747501775699.png", record_pos=(-0.311, -0.143), resolution=(360, 703)))
    except Exception as e:
        print(f"Hata oluştu: {e}")                
        
    # DEĞIŞIKLIK: text(password) yerine gerçek klavye
    enhanced_real_input_text(password, 'human')
    time.sleep(0.5)
    keyevent("KEYCODE_ENTER")

    time.sleep(8)
    
    if exists(Template(r"tpl1747501814595.png", record_pos=(-0.269, -0.021), resolution=(360, 703))):
        enhanced_real_input_text(password, 'human')
        time.sleep(0.5)
        touch(Template(r"tpl1747497686242.png", record_pos=(0.253, 0.826), resolution=(360, 703)))
        time.sleep(8)

    if exists(Template(r"tpl1747499463527.png", record_pos=(-0.008, -0.457), resolution=(360, 703))) or exists(Template(r"tpl1748019711165.png", record_pos=(0.0, -0.601), resolution=(360, 703))):

        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_ENTER")

        try:
            touch(Template(r"tpl1748019727442.png", record_pos=(0.294, 0.849), resolution=(360, 703)))
        except Exception as e:
            print(f"İki touch da başarısız oldu: {e}")

        time.sleep(4)

    else:   
        # Telefon doğrulama isteniyor - çık
        print("Telefon doğrulama isteniyor - işlem sonlandırılıyor")
        sys.exit(1)

    if exists(Template(r"tpl1748349278786.png", record_pos=(0.0, -0.607), resolution=(360, 703))):
        
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")
        keyevent("KEYCODE_TAB")   
        touch(Template(r"tpl1748349434416.png", record_pos=(-0.403, 0.849), resolution=(360, 703)))

        time.sleep(3)

    keyevent("KEYCODE_TAB")
    keyevent("KEYCODE_TAB")   
        
    if exists(Template(r"tpl1747827060080.png", record_pos=(0.297, 0.849), resolution=(360, 703))):
        touch(Template(r"tpl1747827060080.png", record_pos=(0.297, 0.849), resolution=(360, 703)))
        time.sleep(3)

    if exists(Template(r"tpl1747827060080.png", record_pos=(0.297, 0.849), resolution=(360, 703))):
        touch(Template(r"tpl1747827060080.png", record_pos=(0.297, 0.849), resolution=(360, 703)))
        time.sleep(3)
        
    time.sleep(6)    
        
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])  
    swipe([0.5, 0.4], [0.5, 0.1])      
    swipe([0.5, 0.4], [0.5, 0.1])  
    touch(Template(r"tpl1747827072142.png", record_pos=(0.219, 0.851), resolution=(360, 703)))

    time.sleep(1)
    
    if exists(Template(r"tpl1747827085823.png", record_pos=(0.3, 0.401), resolution=(360, 703))):
        touch(Template(r"tpl1747827092583.png", record_pos=(0.297, 0.401), resolution=(360, 703)))

    time.sleep(7)   
    
    kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail.com"
    
    save_gmail_to_file(gmail_username, password, kurtarma, model, size_info)
    
    print(f"Instance {instance_index} başarıyla tamamlandı")
    sys.exit(0)  # Başarılı çıkış
    
except Exception as e:
    print(f"Instance {instance_index} Hata: {e}")
    
    print(f"Instance {instance_index} hata nedeniyle islemi sonlandiriliyor...")
    sys.exit(1)