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

DEVICE_LIST = []

def safe_input_text(value):
    """
    input text komutuyla uyumlu hale getirerek yazı yazar.
    Boşluk ve özel karakterleri kaçar, çökme riskini ortadan kaldırır.
    """
    if not value:
        print("[safe_input_text] Boş değer gönderildi.")
        return
    safe_value = (
        value.replace("\\", "\\\\")
             .replace(" ", "\\ ")
             .replace("&", "\\&")
             .replace("(", "\\(")
             .replace(")", "\\)")
             .replace("'", "\\'")
             .replace("\"", "\\\"")
    )
    try:
        print(f"[safe_input_text] Yazılıyor: {safe_value}")
        device().shell(f"input text {safe_value}")
    except Exception as e:
        print(f"[safe_input_text HATA] {e}")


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
            # Model bilgileri
            f'resetprop ro.product.model "{device_info["model"]}"',
            f'resetprop ro.product.brand "{device_info["brand"].lower()}"',
            f'resetprop ro.product.manufacturer "{device_info["manufacturer"]}"',
            f'resetprop ro.build.model "{device_info["model"]}"',
            f'resetprop ro.build.brand "{device_info["brand"].lower()}"',
            f'resetprop ro.build.manufacturer "{device_info["manufacturer"]}"',
            
            # Cihaz ve ürün bilgileri
            f'resetprop ro.product.device "{device_info["device_code"]}"',
            f'resetprop ro.product.name "{device_info["product_name"]}"',
            f'resetprop ro.product.board "{device_info["device_code"]}"',
            f'resetprop ro.build.product "{device_info["product_name"]}"',
            f'resetprop ro.build.device "{device_info["device_code"]}"',
            f'resetprop ro.build.board "{device_info["device_code"]}"',
            
            # Fingerprint'ler (en önemli kısım)
            f'resetprop ro.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.build.description "{device_info["build_description"]}"',
            f'resetprop ro.system.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.vendor.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.bootimage.build.fingerprint "{device_info["fingerprint"]}"',
            f'resetprop ro.odm.build.fingerprint "{device_info["fingerprint"]}"',
            
            # Android sürüm bilgileri
            f'resetprop ro.build.version.release "{device_info["android_version"]}"',
            f'resetprop ro.build.version.sdk "{device_info["api_level"]}"',
            f'resetprop ro.build.id "{device_info["build_id"]}"',
            f'resetprop ro.build.version.security_patch "{device_info["security_patch"]}"',
            f'resetprop ro.build.version.incremental "{device_info["build_id"]}"',
            
            # Ek sistem bilgileri
            f'resetprop ro.build.host "android-build"',
            f'resetprop ro.build.user "android-build"',
            f'resetprop ro.build.type "user"',
            f'resetprop ro.build.tags "release-keys"'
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

def save_gmail_to_file(gmail_username, password, kurtarma):
    """Gmail'i gmailler.txt dosyasına kaydet (mail:parola:kurtarma)"""
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}\n")
        print(f"Gmail dosyaya kaydedildi: {gmail_full}")
    except Exception as e:
        print(f"Gmail kayit hatasi: {e}")

# Cihaz listesini yükle
load_device_list()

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

        
        # Rastgele cihaz seç ve fingerprint oluştur
        selected_device = get_random_device()
        device_info = generate_fingerprint(selected_device["model"], selected_device["brand"])
        device_commands = apply_device_properties(device_info)
        


        device().shell(f"input text 'clearchizu@outlook.com'")
        device().shell(f"input text '13xnt3vjfpl8JVCJZSXBFC'")
        device().shell(f"input text 'https://ty.gl/uqxkg4s57mnc9'")
        
        
        #termux ayarları
        stop_app("com.termux")
        start_app("com.termux")
        time.sleep(2)
        device().shell(f"input text 'su'")
        device().shell("input keyevent 66")

        time.sleep(1)
        device().shell(f"input text '51.79.24.25'")
        
        # Cihaz özelliklerini uygula
        print("\n📱 Cihaz özellikleri uygulanıyor...")
        for command in device_commands:
            device().shell(f"input text '{command}'")
            device().shell("input keyevent 66")
            time.sleep(0.2)
        
        print("✅ Cihaz özellikleri tamamlandı!")
        

        shell("pm clear com.kiwibrowser.browser")
        
        
        shell("pm clear com.sec.android.app.sbrowser")

        # Yandex Browser  
        shell("pm clear com.yandex.browser")

        # Vivaldi Browser
        shell("pm clear com.vivaldi.browser")

        # Mi Tarayıcı
        shell("pm clear com.mi.globalbrowser")

        # Firefox
        shell("pm clear org.mozilla.firefox")

        # Opera
        shell("pm clear com.opera.browser")

        start_app("com.vivaldi.browser")

        
        
        time.sleep(3)
        
        touch(Template(r"tpl1749820113381.png", record_pos=(0.006, 0.452), resolution=(1080, 2400)))
        
        time.sleep(2)
        
        touch(Template(r"tpl1749904409494.png", record_pos=(0.001, 0.847), resolution=(1080, 2400)))

        
        touch(Template(r"tpl1749904416004.png", record_pos=(0.003, 0.747), resolution=(1080, 2400)))
        touch(Template(r"tpl1749904421373.png", record_pos=(0.0, 0.82), resolution=(1080, 2400)))
        
        touch(Template(r"tpl1749904428215.png", record_pos=(0.002, 0.812), resolution=(1080, 2400)))


        touch(Template(r"tpl1749904432766.png", record_pos=(-0.279, -0.826), resolution=(1080, 2400)))


    
        time.sleep(2)
        
        
        safe_input_text("google.com")
        
        touch(Template(r"tpl1749841878012.png", record_pos=(0.415, 0.894), resolution=(1080, 2400)))

        time.sleep(3)
        touch(Template(r"tpl1749841950350.png", record_pos=(0.304, -0.809), resolution=(1080, 2400)))


        time.sleep(3)


        
        touch(Template(r"tpl1749820172089.png", record_pos=(-0.286, 0.418), resolution=(1080, 2400)))
        time.sleep(1)

        
        if exists(Template(r"tpl1749820180487.png", record_pos=(-0.24, 0.005), resolution=(1080, 2400))):
            touch(Template(r"tpl1749820188992.png", record_pos=(-0.234, 0.003), resolution=(1080, 2400)))



        time.sleep(2)

        touch(Template(r"tpl1749820199286.png", record_pos=(-0.355, -0.092), resolution=(1080, 2400)))
        time.sleep(1)

        # Gerçek klavye ile ad yaz (insansı davranışlarla)
        safe_input_text(name)
        
        touch(Template(r"tpl1749820215269.png", record_pos=(-0.32, -0.307), resolution=(1080, 2400)))
        
        swipe([0.5, 0.4], [0.5, 0.1])


        touch(Template(r"tpl1749820220760.png", record_pos=(-0.32, 0.133), resolution=(1080, 2400)))
        time.sleep(1)

        
        # Gerçek klavye ile soyad yaz (insansı davranışlarla)
        safe_input_text(surname)

        touch(Template(r"tpl1749820240083.png", record_pos=(0.305, 0.42), resolution=(1080, 2400)))

        time.sleep(3)

        touch(Template(r"tpl1749820244946.png", record_pos=(-0.346, -0.2), resolution=(1080, 2400)))
        time.sleep(1)

        # Random gün (1-27 arası) - rakam klavyesi ile (insansı davranışlarla)
        random_day = "{:02d}".format(random.randint(1, 27))
        
        safe_input_text(random_day)
        time.sleep(1)
        
        touch(Template(r"tpl1749820250380.png", record_pos=(-0.06, -0.192), resolution=(1080, 2400)))
        time.sleep(1)


        touch(Template(r"tpl1749820264120.png", record_pos=(-0.031, -0.031), resolution=(1080, 2400)))
        time.sleep(1)
        

        touch(Template(r"tpl1749820269652.png", record_pos=(0.23, -0.198), resolution=(1080, 2400)))
        time.sleep(1)

        
        # Random yıl (1970-1998 arası) - rakam klavyesi ile (insansı davranışlarla)
        random_year = str(random.randint(1970, 1998))
        safe_input_text(random_year)
        
        touch(Template(r"tpl1749820281691.png", record_pos=(-0.306, -0.004), resolution=(1080, 2400)))
        time.sleep(1)

        touch(Template(r"tpl1749820286644.png", record_pos=(-0.331, 0.167), resolution=(1080, 2400)))
        time.sleep(1)
        
        touch(Template(r"tpl1749820292229.png", record_pos=(0.307, 0.422), resolution=(1080, 2400)))
        time.sleep(2)

        
        if exists(Template(r"tpl1749823752266.png", record_pos=(-0.111, -0.2), resolution=(1080, 2400))):
            touch(Template(r"tpl1749823758705.png", record_pos=(-0.119, -0.195), resolution=(1080, 2400)))
            time.sleep(2)



        if exists(Template(r"tpl1749820720849.png", record_pos=(-0.003, -0.55), resolution=(1080, 2400))):
            touch(Template(r"tpl1749820725515.png", record_pos=(0.003, 0.16), resolution=(1080, 2400)))


        # Gmail username'i gerçek klavye ile yaz (insansı davranışlarla)
        time.sleep(1)
        safe_input_text(gmail_username)
        
        touch(Template(r"tpl1749820318182.png", record_pos=(0.301, -0.085), resolution=(1080, 2400)))
        time.sleep(2)


        time.sleep(1)

        
        # Şifreyi gerçek klavye ile yaz (insansı davranışlarla)
        safe_input_text(password)
        time.sleep(0.5)

        touch(Template(r"tpl1749820355795.png", record_pos=(-0.318, 0.048), resolution=(1080, 2400)))
        time.sleep(1)

        safe_input_text(password)
        
        
        swipe([0.5, 0.4], [0.5, 0.1])
        touch(Template(r"tpl1749821370262.png", record_pos=(0.295, -0.452), resolution=(1080, 2400)))

        if exists(Template(r"tpl1749820411252.png", record_pos=(-0.108, -0.271), resolution=(1080, 2400))):
            sys.exit(1)

        
        kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail"
        
        # Kurtarma emaili de insansı davranışlarla yaz
        safe_input_text(kurtarma)
        touch((830,2181))

        touch(Template(r"tpl1749821411807.png", record_pos=(0.229, -0.149), resolution=(1080, 2400)))


        touch(Template(r"tpl1749821417320.png", record_pos=(0.294, 0.204), resolution=(1080, 2400)))

        time.sleep(3)
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])      
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])  
        swipe([0.5, 0.4], [0.5, 0.1])       
        
        touch(Template(r"tpl1749821438490.png", record_pos=(0.224, 0.494), resolution=(1080, 2400)))

        time.sleep(2)
        

        save_gmail_to_file(gmail_username, password, kurtarma)

        
        # İşlem başarılı - sadece dosyaya kaydet
        print(f"\n=== HESAP BAŞARIYLA OLUŞTURULDU ===")
        print(f"Gmail: {gmail_username}@gmail.com")
        print(f"Şifre: {password}")
        print(f"Kullanılan Cihaz: {device_info['brand']} {device_info['model']}")
        print("================================\n")

        
        print(f"Instance {instance_index} başarıyla tamamlandı")
        
        # Başarılı olduktan sonra döngüyü devam ettir (continue yerine pass)
        print("Yeni hesap oluşturmak için döngü devam ediyor...")
        time.sleep(5)  # Kısa bir bekleme
        
    except Exception as e:
        print(f"Instance {instance_index} Hata: {e}")
        print(f"Instance {instance_index} hata nedeniyle en başa dönüyor...")
        

        # Döngüyü devam ettir (hata durumunda da en başa dön)
        time.sleep(5)  # Hata sonrası kısa bekleme
        continue
