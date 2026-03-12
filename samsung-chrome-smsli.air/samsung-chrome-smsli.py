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

# Proxy IP'leri ve port aralığı
PROXY_IPS = [
    "149.50.247.145",

]

PROXY_PORT_MIN = 10000
PROXY_PORT_MAX = 10999

SMS_API_KEY = "YOUR_SMS_API_KEY"
SMS_BASE_URL = "https://api.grizzlysms.com/stubs/handler_api.php"
COUNTRY_CODE = 33  # Kolombiya (Colombia)
SERVICE_CODE = "go"  # Gmail service code

def set_random_proxy():
    """Random proxy ayarla"""
    try:
        # Random IP ve port seç
        proxy_ip = random.choice(PROXY_IPS)
        proxy_port = random.randint(PROXY_PORT_MIN, PROXY_PORT_MAX)
        proxy_address = f"{proxy_ip}:{proxy_port}"
        
        # Device serial'ını al
        device_serial = G.DEVICE.uuid if hasattr(G, 'DEVICE') and G.DEVICE else None
        
        if device_serial:
            # Proxy ayarla
            proxy_command = f"adb -s {device_serial} shell settings put global http_proxy {proxy_address}"
            print(f"Proxy ayarlanıyor: {proxy_address}")
            
            result = os.system(proxy_command)
            if result == 0:
                print(f"Proxy başarıyla ayarlandı: {proxy_address}")
                return True
            else:
                print(f"Proxy ayarlama hatası: {result}")
                return False
        else:
            print("Device serial bulunamadı")
            return False
            
    except Exception as e:
        print(f"Proxy ayarlama hatası: {e}")
        return False

def clear_proxy():
    """Proxy ayarını temizle"""
    try:
        device_serial = G.DEVICE.uuid if hasattr(G, 'DEVICE') and G.DEVICE else None
        
        if device_serial:
            clear_command = f"adb -s {device_serial} shell settings delete global http_proxy"
            result = os.system(clear_command)
            if result == 0:
                print("Proxy ayarı temizlendi")
                return True
            else:
                print(f"Proxy temizleme hatası: {result}")
                return False
        else:
            print("Device serial bulunamadı")
            return False
            
    except Exception as e:
        print(f"Proxy temizleme hatası: {e}")
        return False

def get_grizzly_sms_number(service=SERVICE_CODE, country=COUNTRY_CODE):
    """GrizzlySMS'den telefon numarası al"""
    try:
        params = {
            'api_key': SMS_API_KEY,
            'action': 'getNumber',
            'service': service,
            'country': country
        }
        response = requests.get(SMS_BASE_URL, params=params, timeout=10)
        result = response.text
        
        print(f"GrizzlySMS API yaniti: {result}")
        
        if result.startswith('ACCESS_NUMBER'):
            parts = result.split(':')
            if len(parts) >= 3:
                activation_id = parts[1]
                phone_number = parts[2]
                print(f"Telefon numarasi alindi: {phone_number}")
                return activation_id, phone_number
        else:
            print(f"GrizzlySMS API hatasi: {result}")
            return None, None
    except Exception as e:
        print(f"GrizzlySMS API baglanti hatasi: {e}")
        return None, None

def get_grizzly_sms_code(activation_id, max_wait_minutes=1):
    """Belirtilen süre ile SMS kodu bekle"""
    print(f"SMS kodu bekleniyor... (ID: {activation_id})")
    
    max_attempts = (max_wait_minutes * 60) // 5
    
    for attempt in range(max_attempts):
        try:
            params = {
                'api_key': SMS_API_KEY,
                'action': 'getStatus',
                'id': activation_id
            }
            response = requests.get(SMS_BASE_URL, params=params, timeout=10)
            result = response.text
            
            remaining_time = max_wait_minutes - (attempt * 5 / 60)
            print(f"Deneme {attempt+1}/{max_attempts} - Durum: {result} - Kalan sure: {remaining_time:.1f} dk")
            
            if result.startswith('STATUS_OK'):
                parts = result.split(':')
                if len(parts) >= 2:
                    sms_code = parts[1]
                    print(f"SMS kodu alindi: {sms_code}")
                    return sms_code
            elif result == 'STATUS_WAIT_CODE':
                print("SMS bekleniyor... (5 saniye)")
                time.sleep(5)
                continue
            else:
                print(f"Beklenmeyen durum: {result}")
                time.sleep(5)
                
        except Exception as e:
            print(f"SMS durum kontrol hatasi: {e}")
            time.sleep(5)
    
    print(f"SMS kodu {max_wait_minutes} dakika icinde alinamadi")
    return None    
    
def cancel_grizzly_sms_number(activation_id):
    """GrizzlySMS numarasını iptal et"""
    try:
        params = {
            'api_key': SMS_API_KEY,
            'action': 'setStatus',
            'status': '-1',  # Cancel
            'id': activation_id
        }
        response = requests.get(SMS_BASE_URL, params=params, timeout=10)
        print(f"SMS iptal edildi: {response.text}")
        return True
    except Exception as e:
        print(f"SMS iptal hatasi: {e}")
        return False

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
            time.sleep(0.03)
        else:
            print(f"[type_with_number_keyboard] Desteklenmeyen karakter: {char}")

def type_with_keyboard(text):
    """
    Gerçek klavye koordinatlarını kullanarak metin yazar.
    Sadece küçük harflerle yazar.
    @ simgesi için özel işlem yapar.
    """
    if not text:
        print("[type_with_keyboard] Boş değer gönderildi.")
        return
    
    print(f"[type_with_keyboard] Yazılıyor: {text}")
    
    for char in text:
        if char == '@':
            # @ simgesi için özel işlem
            print("[type_with_keyboard] @ simgesi yazılıyor...")
            # Önce özel karakter menüsüne geç
            touch((90, 2160))
            time.sleep(0.10)
            # @ simgesine tıkla
            touch((169, 1868))
            time.sleep(0.10)
            # Ana klavyeye geri dön
            touch((90, 2160))
            time.sleep(0.10)
        else:
            char_lower = char.lower()
            if char_lower in KEYBOARD_COORDS:
                touch(KEYBOARD_COORDS[char_lower])
                time.sleep(0.03)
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

def save_gmail_to_file(gmail_username, password, kurtarma):
    """Gmail'i gmailler.txt dosyasına kaydet (mail:parola:kurtarma)"""
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}\n")
        print(f"Gmail dosyaya kaydedildi: {gmail_full}")
    except Exception as e:
        print(f"Gmail kayit hatasi: {e}")

# SONSUZ DÖNGÜ - ANA KOD
while True:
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
        
        # Random proxy ayarla
        if set_random_proxy():
            print("Proxy başarıyla ayarlandı")
        else:
            print("Proxy ayarlanamadı, proxy olmadan devam ediliyor")
        
        time.sleep(2)  # Proxy ayarının etkili olması için bekle
        
        shell("pm clear com.android.chrome")

        start_app("com.android.chrome")
        time.sleep(3)
        
        
        touch(Template(r"tpl1749209471815.png", record_pos=(0.006, 0.656), resolution=(1080, 2400)))
        time.sleep(1)
        
        
        if exists(Template(r"tpl1749469472973.png", record_pos=(-0.082, 0.528), resolution=(1080, 2400))):
            touch(Template(r"tpl1749469480781.png", record_pos=(-0.087, 0.533), resolution=(1080, 2400)))

        if exists(Template(r"tpl1749772803267.png", record_pos=(0.23, 0.919), resolution=(1080, 2340))):
            touch(Template(r"tpl1749772809035.png", record_pos=(0.22, 0.916), resolution=(1080, 2340)))



            
        
        touch(Template(r"tpl1749772815177.png", record_pos=(-0.294, -0.581), resolution=(1080, 2340)))


        time.sleep(1)

        safe_input_text("gmail.com")
        
        touch(Template(r"tpl1749209552491.png", record_pos=(0.415, 0.891), resolution=(1080, 2400)))
        time.sleep(10)
        
        if exists(Template(r"tpl1749209559644.png", record_pos=(0.006, 0.863), resolution=(1080, 2400))):
            touch(Template(r"tpl1749209559644.png", record_pos=(0.006, 0.863), resolution=(1080, 2400)))

        
        

        
        time.sleep(3)
        
        touch(Template(r"tpl1747497420852.png", record_pos=(-0.233, 0.84), resolution=(360, 703)))
        time.sleep(1)
        

        try:
            pos = wait(Template(r"tpl1749209586246.png", record_pos=(-0.373, 0.004), resolution=(1080, 2400)), timeout=3)
            touch(pos)
        except TargetNotFoundError:
            print("Görsel bulunamadı: tpl1749209586246.png")

        
        time.sleep(2)

        touch(Template(r"tpl1749209592218.png", record_pos=(-0.362, -0.09), resolution=(1080, 2400)))

        
        time.sleep(1)
        # Gerçek klavye ile ad yaz
        safe_input_text(name)
        
        touch(Template(r"tpl1749210232141.png", record_pos=(-0.319, -0.311), resolution=(1080, 2400)))

        time.sleep(0.6)

        touch(Template(r"tpl1749209600579.png", record_pos=(-0.321, 0.134), resolution=(1080, 2400)))

        time.sleep(1)
        
        
        # Gerçek klavye ile soyad yaz
        safe_input_text(surname)
        
        touch(Template(r"tpl1749772954153.png", record_pos=(-0.247, -0.585), resolution=(1080, 2340)))

        touch(Template(r"tpl1749209611763.png", record_pos=(0.298, -0.081), resolution=(1080, 2400)))
        
        time.sleep(3)

        touch(Template(r"tpl1749209618033.png", record_pos=(-0.344, -0.2), resolution=(1080, 2400)))

        time.sleep(1)
        # Random gün (1-27 arası) - rakam klavyesi ile
        random_day = "{:02d}".format(random.randint(1, 27))
        
        
        safe_input_text(random_day, use_number_keyboard=True)
        time.sleep(1)
        
        touch(Template(r"tpl1749209626097.png", record_pos=(-0.06, -0.203), resolution=(1080, 2400)))
        time.sleep(1)

        
        touch(Template(r"tpl1749209632417.png", record_pos=(-0.03, 0.235), resolution=(1080, 2400)))

        
        touch(Template(r"tpl1749209638040.png", record_pos=(0.245, -0.2), resolution=(1080, 2400)))

        time.sleep(1)
        
        
        # Random yıl (1970-1998 arası) - rakam klavyesi ile
        random_year = str(random.randint(1970, 1998))
        safe_input_text(random_year, use_number_keyboard=True)
        
        
        touch(Template(r"tpl1749209649958.png", record_pos=(-0.306, -0.003), resolution=(1080, 2400)))

        touch(Template(r"tpl1749209656147.png", record_pos=(-0.336, 0.169), resolution=(1080, 2400)))

        touch(Template(r"tpl1749209662068.png", record_pos=(0.301, 0.423), resolution=(1080, 2400)))

        time.sleep(3)
        
        if exists(Template(r"tpl1749134263433.png", record_pos=(0.002, -0.718), resolution=(1080, 2400))):
            touch(Template(r"tpl1749210777095.png", record_pos=(-0.002, 0.16), resolution=(1080, 2400)))

            time.sleep(1)

        # Gmail username'i gerçek klavye ile yaz
        time.sleep(1)
        safe_input_text(gmail_username)
        
        touch(Template(r"tpl1749209678474.png", record_pos=(0.296, -0.088), resolution=(1080, 2400)))

        
        time.sleep(2)

        touch(Template(r"tpl1749209689451.png", record_pos=(-0.383, -0.717), resolution=(1080, 2400)))
        time.sleep(1)

        
        touch(Template(r"tpl1749212877405.png", record_pos=(-0.33, -0.022), resolution=(1080, 2400)))

        time.sleep(2)
        
        
        
        # Şifreyi gerçek klavye ile yaz
        safe_input_text(password)
        time.sleep(0.5)
        touch(Template(r"tpl1749209689451.png", record_pos=(-0.383, -0.717), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749209714453.png", record_pos=(-0.32, -0.201), resolution=(1080, 2400)))
        time.sleep(1)
        safe_input_text(password)
        time.sleep(0.5)    

        touch(Template(r"tpl1749209728576.png", record_pos=(0.411, 0.887), resolution=(1080, 2400)))

        time.sleep(8)
        
        

        try:
            #sys.exit(1) #burada tel doğrulama başlıyor
            touch(Template(r"tpl1749209752161.png", record_pos=(0.02, -0.112), resolution=(1080, 2400)))

        except TargetNotFoundError:
            print("Görsel bulunamadı: tpl1747497702274.png")
        

        # Telefon numarası işlemleri - 5 numara denenecek
        activation_id = None
        phone_number = None
        sms_code = None
        phone_attempts = 0
        max_phone_attempts = 6

        while phone_attempts < max_phone_attempts:
            phone_attempts += 1
            print(f"\n=== TELEFON NUMARASI DENEMESI {phone_attempts}/{max_phone_attempts} ===")

            # Yeni numara al
            activation_id, phone_number = get_grizzly_sms_number()

            if activation_id and phone_number:
                print(f"Numara alindi: {phone_number}")

                # Telefon numarasını gir
                safe_input_text(phone_number, use_number_keyboard=True)
                
                touch(Template(r"tpl1749209840749.png", record_pos=(0.364, 0.544), resolution=(1080, 2400)))

                time.sleep(3)

                # Numaranın kabul edilip edilmediğini kontrol et

                if exists(Template(r"tpl1749210667992.png", record_pos=(-0.096, -0.003), resolution=(1080, 2400))):

                    print(f"Numara kabul edilmedi.")

                    # Numarayı temizle
                    for _ in range(13):
                        touch(Template(r"tpl1749210325214.png", record_pos=(0.368, 0.38), resolution=(1080, 2400)))

                    # Numarayı iptal et
                    cancel_grizzly_sms_number(activation_id)

                    # Eğer son deneme değilse devam et
                    if phone_attempts < max_phone_attempts:
                        print("Yeni numara denenecek...")
                        time.sleep(1)
                        continue
                    else:
                        print("Maksimum numara denemesi asildi")
                        raise Exception("10 numara denendi, hepsi reddedildi")
                else:
                    print(f"Numara kabul edildi: {phone_number}")
                    break
            else:
                print("Numara alinamadi")
                if phone_attempts < max_phone_attempts:
                    print("Yeni numara denenecek...")
                    time.sleep(2)
                    continue
                else:
                    raise Exception("Numara alinamadi - 10 deneme basarisiz")                    

        # SMS bekleme

        time.sleep(1)

        # SMS kodunu bekle
        sms_code = get_grizzly_sms_code(activation_id, max_wait_minutes=1)

        if not sms_code:
            print("SMS kodu gelmedi, yeniden deneniyor...")

            # "Verify later" butonuna bas
            
            touch(Template(r"tpl1749210390036.png", record_pos=(-0.233, -0.556), resolution=(1080, 2400)))

            touch(Template(r"tpl1749210413943.png", record_pos=(-0.328, 0.121), resolution=(1080, 2400)))
            time.sleep(1)

            # Eski numarayı iptal et
            cancel_grizzly_sms_number(activation_id)

            # Yeni numara için döngü
            phone_attempts = 0
            while phone_attempts < max_phone_attempts:
                phone_attempts += 1
                print(f"\n=== IKINCI TELEFON NUMARASI DENEMESI {phone_attempts}/{max_phone_attempts} ===")

                # Telefon input alanına git

                touch((741, 1082))
                


                # Eski numarayı temizle
                for _ in range(13):
                    touch(Template(r"tpl1749210482036.png", record_pos=(0.369, 0.384), resolution=(1080, 2400)))

                # Yeni numara al
                activation_id, phone_number = get_grizzly_sms_number()

                if activation_id and phone_number:
                    print(f"Yeni numara alindi: {phone_number}")

                    # Telefon numarasını gir
                    safe_input_text(phone_number, use_number_keyboard=True)
                    touch(Template(r"tpl1749210510047.png", record_pos=(0.366, 0.55), resolution=(1080, 2400)))

                    time.sleep(5)                

                    # Numaranın kabul edilip edilmediğini kontrol et
                    if exists(Template(r"tpl1749210667992.png", record_pos=(-0.096, -0.003), resolution=(1080, 2400))):

                        print(f"Numara kabul edilmedi: {phone_number}")
                        cancel_grizzly_sms_number(activation_id)
                        if phone_attempts >= max_phone_attempts:
                            raise Exception("Tum numaralar reddedildi")
                        continue
                    else:
                        print(f"Numara kabul edildi: {phone_number}")
                        break
                else:
                    print("Numara alinamadi")
                    if phone_attempts >= max_phone_attempts:
                        raise Exception("Numara alinamadi")

            # Ikinci SMS bekleme
            sms_code = get_grizzly_sms_code(activation_id, max_wait_minutes=1)

            if not sms_code:
                print("Ikinci numara icin de SMS gelmedi")
                cancel_grizzly_sms_number(activation_id)
                raise Exception("SMS kodu alinamadi")

        # SMS kodunu gir
        time.sleep(2)

        touch(Template(r"tpl1749209908939.png", record_pos=(-0.232, -0.547), resolution=(1080, 2400)))

        try:
            pos = wait(Template(r"tpl1749209948543.png", record_pos=(-0.165, -0.165), resolution=(1080, 2400)), timeout=2)
            touch(pos)
        except TargetNotFoundError:
            print("Görsel bulunamadı.")

        time.sleep(1)

        safe_input_text(sms_code, use_number_keyboard=True)
        time.sleep(1)

        touch(Template(r"tpl1749209989613.png", record_pos=(0.368, 0.546), resolution=(1080, 2400)))

        time.sleep(6)
        
        kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail"
        
        
        safe_input_text(kurtarma)
        touch(Template(r"tpl1749211666334.png", record_pos=(0.289, 0.896), resolution=(1080, 2400)))
        

        
        touch(Template(r"tpl1749210062332.png", record_pos=(0.226, -0.144), resolution=(1080, 2400)))
        time.sleep(3)
        

        
        touch(Template(r"tpl1749210067790.png", record_pos=(0.297, 0.2), resolution=(1080, 2400)))
        
        time.sleep(3)
        
        if exists(Template(r"tpl1749213268368.png", record_pos=(-0.152, -0.019), resolution=(1080, 2400))):
            touch(Template(r"tpl1749213275206.png", record_pos=(-0.155, -0.026), resolution=(1080, 2400)))
            touch(Template(r"tpl1749213280298.png", record_pos=(0.331, 0.885), resolution=(1080, 2400)))
            time.sleep(2)
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])      
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            touch(Template(r"tpl1749213327531.png", record_pos=(0.006, 0.312), resolution=(1080, 2400)))
            time.sleep(1)
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            swipe([0.5, 0.4], [0.5, 0.1])  
            touch(Template(r"tpl1749213354373.png", record_pos=(0.226, 0.498), resolution=(1080, 2400)))
            time.sleep(2)

        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])    
        
        
        touch(Template(r"tpl1749210085312.png", record_pos=(0.22, 0.494), resolution=(1080, 2400)))
        
        time.sleep(2)
        
        if exists(Template(r"tpl1749214407193.png", record_pos=(0.279, 0.393), resolution=(1080, 2400))):
            touch(Template(r"tpl1749214413117.png", record_pos=(0.279, 0.39), resolution=(1080, 2400)))

        time.sleep(8)   
        
             
        save_gmail_to_file(gmail_username, password, kurtarma)
        
        
        
        #touch(Template(r"tpl1749215162438.png", record_pos=(-0.109, -0.956), resolution=(1080, 2400)))
#
        #safe_input_text("https://myaccount.google.com/deleteaccount")
        #touch(Template(r"tpl1749215812837.png", record_pos=(0.417, 0.896), resolution=(1080, 2400)))
        #
        #time.sleep(5)
        #swipe([0.5, 0.4], [0.5, 0.1])  
        #swipe([0.5, 0.4], [0.5, 0.1])  
        #
        #touch(Template(r"tpl1749215842338.png", record_pos=(-0.41, 0.124), resolution=(1080, 2400)))
        #touch(Template(r"tpl1749215850540.png", record_pos=(-0.411, 0.399), resolution=(1080, 2400)))
        #
        #touch(Template(r"tpl1749215861720.png", record_pos=(0.284, 0.686), resolution=(1080, 2400)))
        #time.sleep(3)

        
        # İşlem başarılı - sadece dosyaya kaydet
        print(f"\n=== HESAP BAŞARIYLA OLUŞTURULDU ===")
        print(f"Gmail: {gmail_username}@gmail.com")
        print(f"Şifre: {password}")
        print("================================\n")
        
        # Proxy ayarını temizle
        clear_proxy()
        
        print(f"Instance {instance_index} başarıyla tamamlandı")
        
        # Başarılı olduktan sonra döngüyü devam ettir (continue yerine pass)
        print("Yeni hesap oluşturmak için döngü devam ediyor...")
        time.sleep(5)  # Kısa bir bekleme
        
    except Exception as e:
        print(f"Instance {instance_index} Hata: {e}")
        print(f"Instance {instance_index} hata nedeniyle en başa dönüyor...")
        
        # Hata durumunda da proxy'yi temizle
        clear_proxy()
        
        # Döngüyü devam ettir (hata durumunda da en başa dön)
        time.sleep(5)  # Hata sonrası kısa bekleme
        continue