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
import json
from airtest.core.api import connect_device, G
from socket import error as SockErr, timeout as SockTimeout
import subprocess
import sys
from airtest.core.error import NoDeviceError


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

# Backspace tuşu koordinatı
BACKSPACE_COORD = (1000, 2013)

# Cihaz bilgileri listesi
DEVICE_LIST = []

def get_human_typing_speed():
    """İnsansı yazım hızı döndürür (saniye cinsinden)"""
    # 0.05-0.15 saniye arası değişken gecikme
    base_speed = random.uniform(0.05, 0.15)
    
    # %20 ihtimalle daha yavaş (düşünme anı)
    if random.random() < 0.2:
        base_speed += random.uniform(0.1, 0.3)
    
    return base_speed

def should_make_typo():
    """%8 ihtimalle hata yapılması gerekip gerekmediğini döndürür"""
    return random.random() < 0.08

def make_typo_and_correct(original_char):
    """Hata yapıp düzeltme işlemi"""
    print(f"[make_typo_and_correct] '{original_char}' için hata yapılıyor...")
    
    # Yakın klavye tuşlarından birini seç (yanlış tuş)
    wrong_chars = {
        'a': ['s', 'q', 'w'], 'b': ['v', 'g', 'h'], 'c': ['x', 'd', 'f'],
        'd': ['s', 'e', 'r'], 'e': ['w', 's', 'd'], 'f': ['d', 'r', 't'],
        'g': ['f', 't', 'y'], 'h': ['g', 'y', 'u'], 'i': ['u', 'j', 'k'],
        'j': ['h', 'u', 'i'], 'k': ['j', 'i', 'o'], 'l': ['k', 'o', 'p'],
        'm': ['n', 'j', 'k'], 'n': ['b', 'h', 'j'], 'o': ['i', 'k', 'l'],
        'p': ['o', 'l'], 'q': ['w', 'a', 's'], 'r': ['e', 'd', 'f'],
        's': ['a', 'w', 'e'], 't': ['r', 'f', 'g'], 'u': ['y', 'h', 'j'],
        'v': ['c', 'f', 'g'], 'w': ['q', 's', 'd'], 'x': ['z', 's', 'd'],
        'y': ['t', 'g', 'h'], 'z': ['x', 'a', 's']
    }
    
    char_lower = original_char.lower()
    if char_lower in wrong_chars:
        wrong_char = random.choice(wrong_chars[char_lower])
        
        # Yanlış karakteri yaz
        if wrong_char in KEYBOARD_COORDS:
            touch(KEYBOARD_COORDS[wrong_char])
            time.sleep(get_human_typing_speed())
            
            # Kısa bir duraklama (hatayı fark etme)
            time.sleep(random.uniform(0.2, 0.6))
            
            # Backspace ile sil
            touch(BACKSPACE_COORD)
            time.sleep(random.uniform(0.1, 0.2))
            
            print(f"[make_typo_and_correct] '{wrong_char}' yazıldı ve silindi")

def human_pause():
    """İnsansı duraklamalar"""
    pause_type = random.random()
    
    if pause_type < 0.1:  # %10 - kısa düşünme
        time.sleep(random.uniform(0.3, 0.8))
    elif pause_type < 0.03:  # %3 - uzun düşünme
        time.sleep(random.uniform(1.0, 2.5))

def type_with_number_keyboard(text):
    """
    Doğum tarihi girişi için özel rakam klavyesi koordinatlarını kullanır.
    İnsansı davranışlarla.
    """
    if not text:
        print("[type_with_number_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_number_keyboard] Yazılıyor: {text}")
    
    for i, char in enumerate(text):
        # İlk karakterden önce kısa bekleme
        if i == 0:
            time.sleep(random.uniform(0.1, 0.3))
        
        if char in NUMBER_KEYBOARD_COORDS:
            # Bazen hata yap (sadece harfler için değil, rakamlar için daha az)
            if should_make_typo() and random.random() < 0.3:  # Rakamlar için daha az hata
                make_typo_and_correct(char)
            
            touch(NUMBER_KEYBOARD_COORDS[char])
            
            # İnsansı gecikme
            if i < len(text) - 1:  # Son karakter değilse
                typing_speed = get_human_typing_speed()
                time.sleep(typing_speed)
                
                # Rastgele duraklamalar
                human_pause()
        else:
            print(f"[type_with_number_keyboard] Desteklenmeyen karakter: {char}")

def type_with_keyboard(text):
    """
    Gerçek klavye koordinatlarını kullanarak metin yazar.
    Sadece küçük harflerle yazar, insansı davranışlarla.
    @ simgesi için özel işlem yapar.
    """
    if not text:
        print("[type_with_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_keyboard] Yazılıyor: {text}")
    
    for i, char in enumerate(text):
        # İlk karakterden önce kısa bekleme
        if i == 0:
            time.sleep(random.uniform(0.2, 0.5))
        
        if char == '@':
            # @ simgesi için özel işlem
            print("[type_with_keyboard] @ simgesi yazılıyor...")
            # Önce özel karakter menüsüne geç
            touch((90, 2160))
            time.sleep(random.uniform(0.15, 0.25))
            # @ simgesine tıkla
            touch((169, 1868))
            time.sleep(random.uniform(0.15, 0.25))
            # Ana klavyeye geri dön
            touch((90, 2160))
            time.sleep(random.uniform(0.15, 0.25))
        else:
            char_lower = char.lower()
            if char_lower in KEYBOARD_COORDS:
                # Hata yapma ihtimali
                if should_make_typo():
                    make_typo_and_correct(char_lower)
                
                touch(KEYBOARD_COORDS[char_lower])
                
                # İnsansı gecikme (son karakter değilse)
                if i < len(text) - 1:
                    typing_speed = get_human_typing_speed()
                    time.sleep(typing_speed)
                    
                    # Rastgele duraklamalar
                    human_pause()
            else:
                print(f"[type_with_keyboard] Desteklenmeyen karakter: {char}")

def safe_input_text_with_mistakes(value, use_number_keyboard=False, allow_major_mistakes=False):
    """
    İnsansı davranışlarla yazı yazar. 
    allow_major_mistakes=True ise büyük hatalar da yapabilir (şifre doğrulama için)
    """
    if not value:
        print("[safe_input_text_with_mistakes] Boş değer gönderildi.")
        return
    
    try:
        print(f"[safe_input_text_with_mistakes] Yazılıyor: {value}")
        
        # Büyük hata yapma ihtimali (sadece izin verilirse)
        if allow_major_mistakes and random.random() < 0.5:  # %30 ihtimal
            print("[safe_input_text_with_mistakes] Kasıtlı büyük hata yapılıyor...")
            
            # Değerin bir kısmını yanlış yaz
            mistake_point = random.randint(1, max(1, len(value) - 2))
            correct_part = value[:mistake_point]
            wrong_part = ''.join(random.choices(string.ascii_lowercase, k=len(value) - mistake_point))
            wrong_value = correct_part + wrong_part
            
            print(f"[safe_input_text_with_mistakes] Yanlış değer: {wrong_value}")
            
            if use_number_keyboard:
                type_with_number_keyboard(wrong_value)
            else:
                type_with_keyboard(wrong_value)
            
            return "major_mistake"  # Büyük hata yapıldığını belirt
        else:
            # Normal yazım (küçük hatalarla)
            if use_number_keyboard:
                type_with_number_keyboard(value)
            else:
                type_with_keyboard(value)
            
            return "success"
            
    except Exception as e:
        print(f"[safe_input_text_with_mistakes HATA] {e}")
        return "error"

def safe_input_text(value, use_number_keyboard=False):
    """
    Eski fonksiyon - geriye uyumluluk için
    """
    result = safe_input_text_with_mistakes(value, use_number_keyboard, False)
    return result

def clear_text_field():
    """Metin alanını temizle (Ctrl+A + Delete benzeri)"""
    print("[clear_text_field] Metin alanı temizleniyor...")
    
    # Birkaç kez backspace bas
    for _ in range(1):  # Maksimum 20 karakter silebilir
        touch(BACKSPACE_COORD)
        time.sleep(0.05)

def load_device_list():
    """data.txt dosyasından cihaz bilgilerini yükle"""
    global DEVICE_LIST
    try:
        with open("data.txt", "r", encoding="utf-8") as f:
            content = f.read()
            
        # Regex ile model ve brand bilgisini çıkar
        pattern = r'"model":\s*"([^"]+)",\s*"brand":\s*"([^"]+)"'
        matches = re.findall(pattern, content)
        
        for model, brand in matches:
            DEVICE_LIST.append({
                "model": model,
                "brand": brand
            })
        
        print(f"Toplam {len(DEVICE_LIST)} cihaz yüklendi")
        return True
        
    except Exception as e:
        print(f"Cihaz listesi yüklenirken hata: {e}")
        # Fallback - varsayılan cihaz
        DEVICE_LIST = [{"model": "SM-G990E", "brand": "Samsung"}]
        return False

def get_random_device():
    """Rastgele cihaz bilgisi döndür"""
    if not DEVICE_LIST:
        load_device_list()
    
    device = random.choice(DEVICE_LIST)
    return device

def generate_fingerprint(model, brand):
    """Cihaz modeline göre fingerprint oluştur"""
    
    # Android sürümleri ve API seviyeleri
    android_versions = [
        {"version": "11", "api": "30", "build": "RKQ1.210503.001"},
        {"version": "12", "api": "31", "build": "SQ3A.220705.004"},
        {"version": "13", "api": "33", "build": "TP1A.220624.014"},
        {"version": "14", "api": "34", "build": "AP2A.240705.005"}
    ]
    
    android = random.choice(android_versions)
    
    # Güvenlik patch tarihleri
    security_patches = [
        "2024-01-05", "2024-02-05", "2024-03-05", "2024-04-05",
        "2024-05-05", "2024-06-05", "2024-07-05", "2024-08-05",
        "2024-09-05", "2024-10-05", "2024-11-05", "2024-12-05"
    ]
    
    security_patch = random.choice(security_patches)
    
    # Marka bazlı özelleştirmeler
    brand_lower = brand.lower()
    model_clean = model.replace(" ", "").replace("-", "")
    
    if "samsung" in brand_lower:
        product_name = f"o1s"
        build_id = f"{model_clean}UEU{random.randint(1,9)}F{random.choice(['W','X','Y','Z'])}I{random.choice(['A','B','C'])}"
        manufacturer = "samsung"
        device_code = model.lower().replace("-", "").replace(" ", "")[:8]
        
    elif "xiaomi" in brand_lower:
        product_name = f"miui"
        build_id = f"V{random.randint(12,14)}.{random.randint(1,5)}.{random.randint(1,20)}.0.GLOBAL"
        manufacturer = "Xiaomi"
        device_code = model_clean.lower()[:8]
        
    elif "huawei" in brand_lower or "honor" in brand_lower:
        product_name = f"HUAWEI{model_clean[:8]}"
        build_id = f"{model_clean}.{random.randint(100,999)}.{random.randint(100,999)}.C432"
        manufacturer = "HUAWEI"
        device_code = model.replace("-", "").lower()[:8]
        
    elif "oppo" in brand_lower or "realme" in brand_lower:
        product_name = f"msm8998"
        build_id = f"RP1A.{random.randint(200101,220624)}.{random.randint(1,999)}"
        manufacturer = "OPPO"
        device_code = model.replace("RMX", "rmx").replace("CPH", "cph").lower()[:8]
        
    else:
        # Genel ayarlar
        product_name = f"generic_{model_clean.lower()[:8]}"
        build_id = f"RP1A.{random.randint(200101,220624)}.{random.randint(1,999)}"
        manufacturer = brand
        device_code = model_clean.lower()[:8]
    
    # Fingerprint oluştur
    fingerprint = f"{manufacturer.lower()}/{product_name}/{device_code}:{android['version']}/{android['build']}/{build_id}:user/release-keys"
    
    return {
        "model": model,
        "brand": brand,
        "manufacturer": manufacturer,
        "product_name": product_name,
        "device_code": device_code,
        "android_version": android['version'],
        "api_level": android['api'],
        "build_id": build_id,
        "security_patch": security_patch,
        "fingerprint": fingerprint,
        "build_description": f"{product_name}-user {android['version']} {android['build']} {build_id} release-keys"
    }

def apply_device_properties(device_info):
    """Cihaz özelliklerini uygula"""
    try:
        print(f"\n=== CİHAZ BİLGİLERİ UYGULANACAK ===")
        print(f"Model: {device_info['model']}")
        print(f"Marka: {device_info['brand']}")
        print(f"Üretici: {device_info['manufacturer']}")
        print(f"Android: {device_info['android_version']}")
        print(f"Fingerprint: {device_info['fingerprint'][:50]}...")
        print("=====================================\n")
        
        commands = [
            # === TEMEL MODEL BİLGİLERİ (GÜVENLİ) ===
            f'resetprop ro.product.model "{device_info["model"]}"',
            f'resetprop ro.product.brand "{device_info["brand"].lower()}"',
            f'resetprop ro.product.manufacturer "{device_info["manufacturer"]}"',
            f'resetprop ro.build.model "{device_info["model"]}"',
            f'resetprop ro.build.brand "{device_info["brand"].lower()}"',
            f'resetprop ro.build.manufacturer "{device_info["manufacturer"]}"',
            
            # === CİHAZ VE ÜRÜN BİLGİLERİ (GÜVENLİ) ===
            f'resetprop ro.product.device "{device_info["device_code"]}"',
            f'resetprop ro.product.name "{device_info["product_name"]}"',
            f'resetprop ro.product.board "{device_info["device_code"]}"',
            f'resetprop ro.build.product "{device_info["product_name"]}"',
            f'resetprop ro.build.device "{device_info["device_code"]}"',
            f'resetprop ro.build.board "{device_info["device_code"]}"',
            
            # === FINGERPRINT'LER (EN ÖNEMLİ - GÜVENLİ) ===
            f'resetprop ro.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.build.description "{device_info["build_description"]}"',
            f'resetprop ro.system.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.vendor.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.bootimage.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.odm.build.fingerprint "{device_info["fingerprint"]}"',
            
            # === ANDROID SÜRÜM BİLGİLERİ (GÜVENLİ) ===
            f'resetprop ro.build.version.release "{device_info["android_version"]}"',
            f'resetprop ro.build.version.sdk "{device_info["api_level"]}"',
            f'resetprop ro.build.id "{device_info["build_id"]}"',
            f'resetprop ro.build.version.security_patch "{device_info["security_patch"]}"',
            f'resetprop ro.build.version.incremental "{device_info["build_id"]}"',
#
            
            # === CPU VE DONANIM BİLGİLERİ (GÜVENLİ) ===
           #f'resetprop ro.product.cpu.abi "arm64-v8a"',
           #f'resetprop ro.product.cpu.abilist "arm64-v8a,armeabi-v7a,armeabi"',
           #f'resetprop ro.product.cpu.abilist32 "armeabi-v7a,armeabi"',
           #f'resetprop ro.product.cpu.abilist64 "arm64-v8a"',
           # 
           # # === HARDWARE BİLGİLERİ (GÜVENLİ) ===
           #f'resetprop ro.hardware "{device_info["device_code"]}"',
           #f'resetprop ro.hardware.chipname "{device_info["device_code"]}"',
           # 
           # # === VENDOR BİLGİLERİ (GÜVENLİ) ===
           #f'resetprop ro.vendor.product.device "{device_info["device_code"]}"',
           #f'resetprop ro.vendor.product.model "{device_info["model"]}"',
           #f'resetprop ro.vendor.product.brand "{device_info["brand"].lower()}"',
           #f'resetprop ro.vendor.product.name "{device_info["product_name"]}"',
           # 
           # # === SYSTEM BİLGİLERİ (GÜVENLİ) ===
           #f'resetprop ro.system.product.device "{device_info["device_code"]}"',
           #f'resetprop ro.system.product.model "{device_info["model"]}"',
           #f'resetprop ro.system.product.brand "{device_info["brand"].lower()}"',
           #f'resetprop ro.system.product.name "{device_info["product_name"]}"',
           #
           ## === BOOTIMAGE BİLGİLERİ (GÜVENLİ) ===
           #f'resetprop ro.bootimage.build.version.release "{device_info["android_version"]}"',
           #f'resetprop ro.bootimage.build.version.sdk "{device_info["api_level"]}"',
            
            # === GOOGLE PLAY SERVİSLERİ İÇİN (GÜVENLİ) ===
            #f'resetprop ro.com.google.gmsversion "{device_info["api_level"]}_202312"',
            
            # === SERİ NUMARALAR (GÜVENLİ - RASTGELE) ===
            f'resetprop ro.serialno "HW{random.randint(100000000000, 999999999999)}"',
            f'resetprop ro.boot.serialno "HW{random.randint(100000000000, 999999999999)}"',
        ]
        
        return commands
        
    except Exception as e:
        print(f"Cihaz özellikleri uygulanırken hata: {e}")
        return []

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

def save_gmail_to_file(gmail_username, password, kurtarma, cihaz_modeli):
    """Gmail'i gmailler.txt dosyasına kaydet ve veritabanına gönder"""
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        
        # Dosyaya kaydetme (mevcut kod)
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}:{cihaz_modeli}\n")
        print(f"Gmail dosyaya kaydedildi: {gmail_full}")
        
        # *** BU SATIRI EKLEYİN ***
        save_to_database(gmail_full, password, kurtarma)
        
    except Exception as e:
        print(f"Gmail kayit hatasi: {e}")

        
def save_to_database(gmail, password, kurtarma):
    """Veritabanına HTTP POST ile kaydet"""
    try:
        url = "http://localhost/airtest/insansi-yazan-kiwi.air/kaydet.php"  # URL güncellendi
        
        data = {
            'mail': gmail,
            'parola': password,
            'kurtarma': kurtarma
        }
        
        response = requests.post(url, data=data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"✅ Veritabanına kaydedildi: {gmail}")
            else:
                print(f"❌ Veritabanı hatası: {result.get('error', 'Bilinmeyen hata')}")
        else:
            print(f"❌ HTTP hatası: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Veritabanı bağlantı hatası: {e}")
    except Exception as e:
        print(f"❌ Veritabanı kayıt hatası: {e}")    
        
        
        
        
        
# Cihaz listesini yükle
load_device_list()

# SONSUZ DÖNGÜ - ANA KOD
while True:
    try:
        #print("🔄 Proxy yenileniyor...")
        #response = requests.get("https://saglamproxy.com/changeip.php?order_id=6918&t=ynYEf1uzbeqWP035MwLvJxHpKZ4N7Flka2R", timeout=5)
        #print(f"🔁 IP yenileme isteği sonucu: {response.status_code}")
        print(f"Instance {instance_index} isleme basliyor")
        
        # *** HESAP SAYACI EKLENDİ ***
        account_count = 0  # Her ana döngü başında sıfırla
        max_accounts_per_reset = 2  # 2 hesap açtıktan sonra tam reset
        
        # Rastgele cihaz seç ve fingerprint oluştur
        selected_device = get_random_device()
        device_info = generate_fingerprint(selected_device["model"], selected_device["brand"])
        device_commands = apply_device_properties(device_info)
                
        device().shell("su -c 'settings put global airplane_mode_on 1'")
        device().shell("su -c 'am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true'")
        time.sleep(2)
        device().shell("su -c 'settings put global airplane_mode_on 0'")
        device().shell("su -c 'am broadcast -a android.intent.action.AIRPLANE_MODE --ez state false'")  

        time.sleep(1)
        #termux ayarları
        stop_app("com.termux")
        start_app("com.termux")
        time.sleep(3)
        device().shell(f"input text 'su'")
        device().shell("input keyevent 66")

        time.sleep(1)
        
        # Cihaz özelliklerini uygula
        print("\n📱 Cihaz özellikleri uygulanıyor...")
        for command in device_commands:
            device().shell(f"input text '{command}'")
            device().shell("input keyevent 66")
            time.sleep(0.2)
        
        print("✅ Cihaz özellikleri tamamlandı!")

        shell("pm clear org.mozilla.firefox")
        shell("pm clear com.vivaldi.browser")
        #shell("pm clear com.kiwibrowser.browser") 
        #shell("pm clear mark.via.gp")
        #shell("pm clear com.opera.browser")
        #shell("pm clear com.yandex.browser")
        #shell("pm clear com.mi.globalbrowser")
        #shell("pm clear com.sec.android.app.sbrowser")
        #shell("pm clear com.brave.browser")
        #shell("pm clear com.duckduckgo.mobile.android")
        #shell("pm clear org.mozilla.fenix")            
        #
        
        time.sleep(88888)
        

        browsers = [
            "com.vivaldi.browser",    # Vivaldi
            #"com.opera.browser",      # Opera
            # "com.example.browser3"  # 3. tarayıcı buraya ekleyebilirsiniz
        ]        

        selected_browser = random.choice(browsers)

        # Tarayıcı adını belirle
        if selected_browser == "com.vivaldi.browser":
            browser_name = "Vivaldi"
        if selected_browser == "com.opera.browser":
            browser_name = "Opera"

        # *** İÇ DÖNGÜ - TELEFON GELENE KADAR VEYA 2 HESAP AÇANA KADAR ***
        while True:
            try:
                # Kullanıcı bilgileri oluştur
                name, surname, username, password = generate_random_user()
                gmail_username = f"{name}{surname}{random.randint(100000,999999)}".lower()  # @gmail.com olmayan kısım
                gmail_username = replace_turkish_characters(gmail_username)
                
                print(f"\n=== Instance {instance_index} HESAP BILGILERI ({account_count + 1}. hesap) ===")
                print(f"Gmail Username: {gmail_username}")
                print(f"Full Gmail: {gmail_username}@gmail.com")
                print(f"Sifre: {password}")
                print("===============================\n")

                start_app(selected_browser)  
                time.sleep(3)

                # Vivaldi için işlemler
                if selected_browser == "com.vivaldi.browser":
                    touch(Template(r"tpl1749820113381.png", record_pos=(0.006, 0.452), resolution=(1080, 2400)))
                    time.sleep(1)

                    touch(Template(r"tpl1749904409494.png", record_pos=(0.001, 0.847), resolution=(1080, 2400)))
                    touch(Template(r"tpl1749904416004.png", record_pos=(0.003, 0.747), resolution=(1080, 2400)))
                    touch(Template(r"tpl1749904421373.png", record_pos=(0.0, 0.82), resolution=(1080, 2400)))
                    touch(Template(r"tpl1749904428215.png", record_pos=(0.002, 0.812), resolution=(1080, 2400)))
                    time.sleep(6)

                    touch(Template(r"tpl1749904432766.png", record_pos=(-0.279, -0.826), resolution=(1080, 2400)))
                    time.sleep(2)
                    safe_input_text("google.com")
                    touch(Template(r"tpl1749841878012.png", record_pos=(0.415, 0.894), resolution=(1080, 2400)))
                    
                    time.sleep(9999)

                # Opera için işlemler
                if selected_browser == "com.opera.browser":
                    print("🎭 Opera açılıyor, ayarlar yapılıyor...")
                    time.sleep(5)
            
                    touch(Template(r"tpl1750530876675.png", record_pos=(0.002, 0.861), resolution=(1080, 2400)))

                    touch(Template(r"tpl1750530883211.png", record_pos=(0.389, -0.942), resolution=(1080, 2400)))
                    time.sleep(1)
                    touch(Template(r"tpl1750530888785.png", record_pos=(0.395, -0.942), resolution=(1080, 2400)))
                    touch(Template(r"tpl1750530893362.png", record_pos=(0.226, 0.866), resolution=(1080, 2400)))
                    time.sleep(5)
                    
                    touch(Template(r"tpl1750530903227.png", record_pos=(0.429, -0.036), resolution=(1080, 2400)))
                    time.sleep(1)
                    touch((324,632))
                    touch((324,632))
                    touch((324,632))
                    time.sleep(3)
                    touch((576,609))

                time.sleep(5)
                
                if exists(Template(r"tpl1750166621542.png", record_pos=(0.237, -0.574), resolution=(1080, 2400))):
                    touch(Template(r"tpl1750166628050.png", record_pos=(0.233, -0.574), resolution=(1080, 2400)))
                else:
                    touch(Template(r"tpl1749905180804.png", record_pos=(0.315, -0.684), resolution=(1080, 2400)))

                time.sleep(7)

                touch(Template(r"tpl1749820172089.png", record_pos=(-0.286, 0.418), resolution=(1080, 2400)))
                time.sleep(1)
                
                if exists(Template(r"tpl1749820180487.png", record_pos=(-0.24, 0.005), resolution=(1080, 2400))):
                    touch(Template(r"tpl1749820188992.png", record_pos=(-0.234, 0.003), resolution=(1080, 2400)))

                time.sleep(2)

                touch(Template(r"tpl1749904950534.png", record_pos=(-0.331, 0.037), resolution=(1080, 2400)))
                time.sleep(1)

                # Gerçek klavye ile ad yaz (insansı davranışlarla)
                safe_input_text(name)
                
                touch(Template(r"tpl1749820215269.png", record_pos=(-0.32, -0.307), resolution=(1080, 2400)))
                
                swipe([0.5, 0.4], [0.5, 0.1])

                touch(Template(r"tpl1749820220760.png", record_pos=(-0.32, 0.133), resolution=(1080, 2400)))
                time.sleep(1)
                
                # Gerçek klavye ile soyad yaz (insansı davranışlarla)
                safe_input_text(surname)
                
                touch(Template(r"tpl1749904972892.png", record_pos=(-0.315, -0.582), resolution=(1080, 2400)))

                touch(Template(r"tpl1749820240083.png", record_pos=(0.305, 0.42), resolution=(1080, 2400)))
                time.sleep(3)

                touch(Template(r"tpl1749820244946.png", record_pos=(-0.346, -0.2), resolution=(1080, 2400)))
                time.sleep(1)

                # Random gün (1-27 arası) - rakam klavyesi ile (insansı davranışlarla)
                random_day = "{:02d}".format(random.randint(1, 27))
                
                safe_input_text(random_day, use_number_keyboard=True)
                time.sleep(1)
                
                touch(Template(r"tpl1749820250380.png", record_pos=(-0.06, -0.192), resolution=(1080, 2400)))
                time.sleep(1)

                touch(Template(r"tpl1749820264120.png", record_pos=(-0.031, -0.031), resolution=(1080, 2400)))
                time.sleep(1)
                
                touch(Template(r"tpl1749820269652.png", record_pos=(0.23, -0.198), resolution=(1080, 2400)))
                time.sleep(1)
                
                # Random yıl (1970-1998 arası) - rakam klavyesi ile (insansı davranışlarla)
                random_year = str(random.randint(1970, 1998))
                safe_input_text(random_year, use_number_keyboard=True)
                
                touch(Template(r"tpl1749820281691.png", record_pos=(-0.306, -0.004), resolution=(1080, 2400)))
                time.sleep(1)

                touch(Template(r"tpl1749820286644.png", record_pos=(-0.331, 0.167), resolution=(1080, 2400)))
                time.sleep(1)
                
                touch(Template(r"tpl1749820292229.png", record_pos=(0.307, 0.422), resolution=(1080, 2400)))
                time.sleep(2)
                
                if exists(Template(r"tpl1749823752266.png", record_pos=(-0.111, -0.2), resolution=(1080, 2400))):
                    touch(Template(r"tpl1749823758705.png", record_pos=(-0.119, -0.195), resolution=(1080, 2400)))
                    time.sleep(2)
                    
                if exists(Template(r"tpl1750204243315.png", record_pos=(-0.396, 0.08), resolution=(1080, 2400))):
                    touch(Template(r"tpl1750204249955.png", record_pos=(-0.098, 0.083), resolution=(1080, 2400)))
                    touch(Template(r"tpl1750204255012.png", record_pos=(0.296, 0.767), resolution=(1080, 2400)))
                    time.sleep(2)

                if exists(Template(r"tpl1749820720849.png", record_pos=(-0.003, -0.55), resolution=(1080, 2400))):
                    touch(Template(r"tpl1749820725515.png", record_pos=(0.003, 0.16), resolution=(1080, 2400)))

                # Gmail username'i gerçek klavye ile yaz (insansı davranışlarla)
                time.sleep(1)
                safe_input_text(gmail_username)
                
                swipe([0.5, 0.4], [0.5, 0.1])
                
                touch(Template(r"tpl1749820318182.png", record_pos=(0.301, -0.085), resolution=(1080, 2400)))
                time.sleep(5)
                
                # Şifreyi gerçek klavye ile yaz (insansı davranışlarla)
                safe_input_text(password)
                time.sleep(0.5)
                
                swipe([0.5, 0.3], [0.5, 0.1])

                touch(Template(r"tpl1749820355795.png", record_pos=(-0.318, 0.048), resolution=(1080, 2400)))
                time.sleep(1)

                # *** ŞİFRE DOĞRULAMA KISMI - KASITLI HATA YAPMA ***
                print("🎭 Şifre doğrulama kısmında kasıtlı hata yapılacak...")
                
                # İlk deneme - kasıtlı hata yap
                result = safe_input_text_with_mistakes(password, use_number_keyboard=False, allow_major_mistakes=True)
                
                if result == "major_mistake":
                    print("✅ Kasıtlı hata yapıldı, devam butonuna basılıyor...")
                    time.sleep(0.5)
                    
                    swipe([0.5, 0.4], [0.5, 0.1])
                    touch(Template(r"tpl1749821370262.png", record_pos=(0.295, -0.452), resolution=(1080, 2400)))
                    
                    # Hata mesajı bekleniyor...
                    time.sleep(2)
                    
                    print("⚠️ Hata mesajı geldi, şifre alanını temizleyip doğru şifreyi yazacak...")
                    
                    # Şifre doğrulama alanına tekrar tıkla
                    touch(Template(r"tpl1749820355795.png", record_pos=(-0.318, 0.048), resolution=(1080, 2400)))
                    time.sleep(0.5)
                    
                    # Alanı temizle
                    clear_text_field()
                    time.sleep(0.3)
                    
                    # Bu sefer doğru şifreyi yaz
                    print("✍️ Doğru şifre yazılıyor...")
                    safe_input_text(password)
                    time.sleep(0.5)
                else:
                    print("ℹ️ Kasıtlı hata yapılmadı, normal devam...")
                    time.sleep(0.5)
                
                swipe([0.5, 0.4], [0.5, 0.1])
                
                touch(Template(r"tpl1750164310422.png", record_pos=(0.296, 0.456), resolution=(1080, 2400)))
                
                time.sleep(7)
                
                # *** TELEFON KONTROLÜ ***
                if exists(Template(r"tpl1750164328784.png", record_pos=(-0.11, -0.148), resolution=(1080, 2400))):
                    # TELEFON İSTENDİ - açmayan telefon modelini dosyaya kaydet
                    try:
                        with open("acmayan.txt", "a", encoding="utf-8") as f:
                            f.write(f"{device_info['model']}\n")
                        print(f"Açmayan telefon modeli kaydedildi: {device_info['model']}")
                    except Exception as e:
                        print(f"Açmayan telefon modeli kayıt hatası: {e}")

                    print("📱 TELEFON NUMARASI İSTENDİ - TAM RESET YAPILACAK!")
                    break  # İç döngüden çık, ana döngünün başına dön

                # TELEFON İSTENMEDİ - DEVAM ET
                kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail"
                
                # Kurtarma emaili de insansı davranışlarla yaz
                safe_input_text(kurtarma)
                touch((830,2181))
                
                touch(Template(r"tpl1750112842201.png", record_pos=(-0.049, -0.424), resolution=(1080, 2400)))
                
                touch(Template(r"tpl1750112854959.png", record_pos=(0.231, 0.454), resolution=(1080, 2400)))
                time.sleep(2)
                
                touch(Template(r"tpl1749904897594.png", record_pos=(0.31, 0.332), resolution=(1080, 2400)))
                time.sleep(3)
                
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1])      
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1])  
                swipe([0.5, 0.4], [0.5, 0.1]) 
                swipe([0.5, 0.4], [0.5, 0.1]) 
                
                touch(Template(r"tpl1749904913837.png", record_pos=(0.23, 0.36), resolution=(1080, 2400)))
                time.sleep(8)

                save_gmail_to_file(gmail_username, password, kurtarma, device_info['model'])
                
                #touch((188,317))       
                #time.sleep(1)
                #
                #device().shell(f"input text 'https://myaccount.google.com/deleteaccount?'")
                #device().shell("input keyevent 66")
                #time.sleep(3)
                #
                #if exists(Template(r"tpl1750692297322.png", record_pos=(-0.01, -0.123), resolution=(1080, 2400))):
                #    device().shell("{password}")
                #    device().shell("input keyevent 66")
                #    time.sleep(5)
                #    
                #swipe([0.5, 0.4], [0.5, 0.1])  
                #swipe([0.5, 0.4], [0.5, 0.1])  
                #swipe([0.5, 0.4], [0.5, 0.1])      
                #swipe([0.5, 0.4], [0.5, 0.1])  
                #swipe([0.5, 0.4], [0.5, 0.1])  
                #
                #touch(Template(r"tpl1750692389968.png", record_pos=(-0.406, -0.006), resolution=(1080, 2400)))
                touch(Template(r"tpl1750692389968.png", record_pos=(-0.406, -0.006), resolution=(1080, 2400)))
                touch(Template(r"tpl1750692396554.png", record_pos=(0.286, 0.552), resolution=(1080, 2400)))
                
                # *** HESAP SAYACINI ARTIR ***
                account_count += 1
                print(f"✅ {account_count}. hesap başarıyla oluşturuldu!")
                
                # İşlem başarılı
                print(f"\n=== HESAP BAŞARIYLA OLUŞTURULDU ===")
                print(f"Gmail: {gmail_username}@gmail.com")
                print(f"Şifre: {password}")
                print(f"Kullanılan Cihaz: {device_info['brand']} {device_info['model']}")
                print(f"Toplam Hesap: {account_count}/{max_accounts_per_reset}")
                print("================================\n")
                
                # *** 2 HESAP KONTROLÜ ***
                if account_count >= max_accounts_per_reset:
                    print(f"🔄 {max_accounts_per_reset} HESAP TAMAMLANDI - TAM RESET YAPILACAK!")
                    print("🔁 Yeni cihaz/IP ile devam edilecek...")
                    break  # İç döngüden çık, ana döngünün başına dön
                
                # Henüz 2 hesap olmadı, sadece Vivaldi'yi temizle ve devam et
                print(f"🔄 TELEFON İSTENMEDİ ({account_count}/{max_accounts_per_reset}) - SADECE VİVALDİ TEMİZLENİYOR...")
                time.sleep(3)
                
                # Sadece Vivaldi'yi temizle
                shell("pm clear com.vivaldi.browser")
                time.sleep(2)
                
                print(f"✅ Vivaldi temizlendi, {account_count + 1}. hesap için devam ediliyor...")
                # İç döngüye devam et (continue)
                
            except Exception as e:
                print(f"İç döngüde hata: {e}")
                print("İç döngüde hata - Vivaldi temizleyip devam ediliyor...")
                shell("pm clear com.vivaldi.browser")
                time.sleep(2)
                continue  # İç döngüye devam et

        # Buraya telefon istendiğinde VEYA 2 hesap tamamlandığında ulaşılır
        print("🔄 Ana döngünün başına dönülüyor (tam reset)...")
        continue  # Ana döngünün başına dön
        
    except Exception as e:
        print(f"Instance {instance_index} Ana döngüde hata: {e}")
        print(f"Instance {instance_index} hata nedeniyle en başa dönüyor...")
        time.sleep(5)  # Hata sonrası kısa bekleme
        continue  # Ana döngünün başına dön
