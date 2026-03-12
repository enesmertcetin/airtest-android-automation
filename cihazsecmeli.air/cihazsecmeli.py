# -*- encoding=utf8 -*-
__author__ = "EMC"

import argparse
import sys
import time
import os
import json
import logging
from airtest.core.api import *
import requests
import random
import string
import re
from airtest.core.api import connect_device, G
from socket import error as SockErr, timeout as SockTimeout

# =============================================================================
# AIRTEST LOG FİLTRELEME - SADECE ÖNEMLI MESAJLARI GÖSTER
# =============================================================================
logging.getLogger("airtest").setLevel(logging.ERROR)
logging.getLogger("airtest.core.api").setLevel(logging.ERROR)
logging.getLogger("pocoui").setLevel(logging.ERROR)

# Custom logger setup
def setup_logger(instance_id, log_dir):
    """Instance bazlı logger kurulumu"""
    logger = logging.getLogger(f"gmail_creator_{instance_id}")
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    logger.handlers = []
    
    # File handler
    log_file = os.path.join(log_dir, f"instance_{instance_id}.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    
    # Console handler  
    console_handler = logging.StreamHandler()
    
    # Formatter
    formatter = logging.Formatter('[%(asctime)s][Instance-%(name)s][%(levelname)s] %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# =============================================================================
# KEYBOARD COORDINATES (ORİJİNAL)
# =============================================================================
KEYBOARD_COORDS = {
    '1': (80, 1570), '2': (180, 1570), '3': (280, 1570), '4': (380, 1570), '5': (480, 1570),
    '6': (580, 1570), '7': (680, 1570), '8': (780, 1570), '9': (908, 1570), '0': (1000, 1570),
    'q': (65, 1714), 'w': (165, 1714), 'e': (265, 1714), 'r': (380, 1714), 't': (480, 1714),
    'y': (590, 1714), 'u': (690, 1714), 'i': (790, 1714), 'o': (906, 1714), 'p': (1000, 1714),
    'a': (120, 1865), 's': (220, 1865), 'd': (320, 1865), 'f': (427, 1865), 'g': (537, 1865),
    'h': (646, 1868), 'j': (750, 1864), 'k': (850, 1860), 'l': (955, 1860),
    'z': (220, 2013), 'x': (325, 2013), 'c': (430, 2015), 'v': (530, 2015), 'b': (640, 2015),
    'n': (740, 2015), 'm': (850, 2008),
    ',': (220, 2160), '.': (850, 2160), ' ': (535, 2164)
}

NUMBER_KEYBOARD_COORDS = {
    '1': (130, 1610), '2': (400, 1610), '3': (650, 1610),
    '4': (130, 1790), '5': (400, 1790), '6': (650, 1790),
    '7': (130, 1965), '8': (400, 1965), '9': (650, 1965),
    '0': (390, 2137)
}

BACKSPACE_COORD = (1000, 2013)
DEVICE_LIST = []

# =============================================================================
# TYPING FUNCTIONS (ORİJİNAL - DEĞİŞTİRİLMEDİ)
# =============================================================================
def get_human_typing_speed():
    base_speed = random.uniform(0.05, 0.15)
    if random.random() < 0.2:
        base_speed += random.uniform(0.1, 0.3)
    return base_speed

def should_make_typo():
    return random.random() < 0.08

def make_typo_and_correct(original_char):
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
        if wrong_char in KEYBOARD_COORDS:
            touch(KEYBOARD_COORDS[wrong_char])
            time.sleep(get_human_typing_speed())
            time.sleep(random.uniform(0.2, 0.6))
            touch(BACKSPACE_COORD)
            time.sleep(random.uniform(0.1, 0.2))

def human_pause():
    pause_type = random.random()
    if pause_type < 0.1:
        time.sleep(random.uniform(0.3, 0.8))
    elif pause_type < 0.03:
        time.sleep(random.uniform(1.0, 2.5))

def type_with_number_keyboard(text):
    if not text:
        return
    
    for i, char in enumerate(text):
        if i == 0:
            time.sleep(random.uniform(0.1, 0.3))
        
        if char in NUMBER_KEYBOARD_COORDS:
            if should_make_typo() and random.random() < 0.3:
                make_typo_and_correct(char)
            
            touch(NUMBER_KEYBOARD_COORDS[char])
            
            if i < len(text) - 1:
                typing_speed = get_human_typing_speed()
                time.sleep(typing_speed)
                human_pause()

def type_with_keyboard(text):
    if not text:
        return
    
    for i, char in enumerate(text):
        if i == 0:
            time.sleep(random.uniform(0.2, 0.5))
        
        if char == '@':
            touch((90, 2160))
            time.sleep(random.uniform(0.15, 0.25))
            touch((169, 1868))
            time.sleep(random.uniform(0.15, 0.25))
            touch((90, 2160))
            time.sleep(random.uniform(0.15, 0.25))
        else:
            char_lower = char.lower()
            if char_lower in KEYBOARD_COORDS:
                if should_make_typo():
                    make_typo_and_correct(char_lower)
                
                touch(KEYBOARD_COORDS[char_lower])
                
                if i < len(text) - 1:
                    typing_speed = get_human_typing_speed()
                    time.sleep(typing_speed)
                    human_pause()

def safe_input_text_with_mistakes(value, use_number_keyboard=False, allow_major_mistakes=False):
    if not value:
        return "error"
    
    try:
        if allow_major_mistakes and random.random() < 0.5:
            mistake_point = random.randint(1, max(1, len(value) - 2))
            correct_part = value[:mistake_point]
            wrong_part = ''.join(random.choices(string.ascii_lowercase, k=len(value) - mistake_point))
            wrong_value = correct_part + wrong_part
            
            if use_number_keyboard:
                type_with_number_keyboard(wrong_value)
            else:
                type_with_keyboard(wrong_value)
            
            return "major_mistake"
        else:
            if use_number_keyboard:
                type_with_number_keyboard(value)
            else:
                type_with_keyboard(value)
            
            return "success"
            
    except Exception as e:
        return "error"

def safe_input_text(value, use_number_keyboard=False):
    result = safe_input_text_with_mistakes(value, use_number_keyboard, False)
    return result

def clear_text_field():
    for _ in range(1):
        touch(BACKSPACE_COORD)
        time.sleep(0.05)

# =============================================================================
# DEVICE MANAGEMENT FUNCTIONS (ORİJİNAL)
# =============================================================================
def load_device_list():
    global DEVICE_LIST
    try:
        with open("data.txt", "r", encoding="utf-8") as f:
            content = f.read()
            
        pattern = r'"model":\s*"([^"]+)",\s*"brand":\s*"([^"]+)"'
        matches = re.findall(pattern, content)
        
        for model, brand in matches:
            DEVICE_LIST.append({"model": model, "brand": brand})
        
        return True
        
    except Exception as e:
        DEVICE_LIST = [{"model": "SM-G990E", "brand": "Samsung"}]
        return False

def get_random_device():
    if not DEVICE_LIST:
        load_device_list()
    return random.choice(DEVICE_LIST)

def generate_fingerprint(model, brand):
    android_versions = [
        {"version": "11", "api": "30", "build": "RKQ1.210503.001"},
        {"version": "12", "api": "31", "build": "SQ3A.220705.004"},
        {"version": "13", "api": "33", "build": "TP1A.220624.014"},
        {"version": "14", "api": "34", "build": "AP2A.240705.005"}
    ]
    
    android = random.choice(android_versions)
    security_patches = [
        "2024-01-05", "2024-02-05", "2024-03-05", "2024-04-05",
        "2024-05-05", "2024-06-05", "2024-07-05", "2024-08-05",
        "2024-09-05", "2024-10-05", "2024-11-05", "2024-12-05"
    ]
    
    security_patch = random.choice(security_patches)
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
    else:
        product_name = f"generic_{model_clean.lower()[:8]}"
        build_id = f"RP1A.{random.randint(200101,220624)}.{random.randint(1,999)}"
        manufacturer = brand
        device_code = model_clean.lower()[:8]
    
    fingerprint = f"{manufacturer.lower()}/{product_name}/{device_code}:{android['version']}/{android['build']}/{build_id}:user/release-keys"
    
    return {
        "model": model, "brand": brand, "manufacturer": manufacturer,
        "product_name": product_name, "device_code": device_code,
        "android_version": android['version'], "api_level": android['api'],
        "build_id": build_id, "security_patch": security_patch,
        "fingerprint": fingerprint,
        "build_description": f"{product_name}-user {android['version']} {android['build']} {build_id} release-keys"
    }

def apply_device_properties(device_info):
    commands = [
        f'resetprop ro.product.model "{device_info["model"]}"',
        f'resetprop ro.product.brand "{device_info["brand"].lower()}"',
        f'resetprop ro.product.manufacturer "{device_info["manufacturer"]}"',
        f'resetprop ro.build.model "{device_info["model"]}"',
        f'resetprop ro.build.brand "{device_info["brand"].lower()}"',
        f'resetprop ro.build.manufacturer "{device_info["manufacturer"]}"',
        f'resetprop ro.product.device "{device_info["device_code"]}"',
        f'resetprop ro.product.name "{device_info["product_name"]}"',
        f'resetprop ro.build.fingerprint "{device_info["fingerprint"]}"',
        f'resetprop ro.build.version.release "{device_info["android_version"]}"',
        f'resetprop ro.build.version.sdk "{device_info["api_level"]}"',
        f'resetprop ro.serialno "HW{random.randint(100000000000, 999999999999)}"',
    ]
    return commands

# =============================================================================
# USER GENERATION (ORİJİNAL)
# =============================================================================
def replace_turkish_characters(text):
    char_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return text.translate(char_map)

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
        pass

    name = random.choice(names)
    surname = random.choice(surnames)
    name = replace_turkish_characters(name)
    surname = replace_turkish_characters(surname)
    random_number = ''.join(random.choices(string.digits, k=6))
    username = f"{name}{surname}a{random_number}".lower()
    password = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return name, surname, username, password

def save_gmail_to_file(gmail_username, password, kurtarma, cihaz_modeli):
    try:
        gmail_full = f"{gmail_username}@gmail.com"
        with open("gmailler.txt", "a", encoding="utf-8") as f:
            f.write(f"{gmail_full}:{password}:{kurtarma}:{cihaz_modeli}\n")
    except Exception as e:
        pass

# =============================================================================
# MAIN GMAIL CREATION FUNCTION
# =============================================================================
def create_gmail_account(args, logger):
    """
    Tek Gmail oluşturma işlemi
    Returns: 'success', 'phone_required', 'error'
    """
    
    try:
        # Device management
        load_device_list()
        selected_device = get_random_device()
        device_info = generate_fingerprint(selected_device["model"], selected_device["brand"])
        
        logger.info(f"STEP-DEVICE_SELECTION: Cihaz seçildi: {device_info['brand']} {device_info['model']}")
        
        # Full reset işlemleri
        if args.reset_mode == "full":
            logger.info("STEP-AIRPLANE_MODE: Airplane mode reset başlatılıyor...")
            device().shell("su -c 'settings put global airplane_mode_on 1'")
            device().shell("su -c 'am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true'")
            time.sleep(2)
            device().shell("su -c 'settings put global airplane_mode_on 0'")
            device().shell("su -c 'am broadcast -a android.intent.action.AIRPLANE_MODE --ez state false'")
            time.sleep(1)
            
            logger.info("STEP-TERMUX_START: Termux başlatılıyor...")
            stop_app("com.termux")
            start_app("com.termux")
            time.sleep(2)
            device().shell(f"input text 'su'")
            device().shell("input keyevent 66")
            time.sleep(1)
            
            logger.info("STEP-DEVICE_PROPERTIES: Cihaz özellikleri uygulanıyor...")
            device_commands = apply_device_properties(device_info)
            for command in device_commands:
                device().shell(f"input text '{command}'")
                device().shell("input keyevent 66")
                time.sleep(0.2)
            
            logger.info("STEP-BROWSER_CLEAR: Tarayıcı temizleniyor...")
            shell("pm clear com.vivaldi.browser")
        
        # User generation
        name, surname, username, password = generate_random_user()
        gmail_username = f"{name}{surname}{random.randint(100000,999999)}".lower()
        gmail_username = replace_turkish_characters(gmail_username)
        
        logger.info(f"STEP-USER_GENERATION: Kullanıcı oluşturuldu: {gmail_username}@gmail.com")
        
        # Browser start
        logger.info("STEP-BROWSER_START: Vivaldi başlatılıyor...")
        start_app("com.vivaldi.browser")
        time.sleep(3)

        # Vivaldi setup
        logger.info("STEP-VIVALDI_SETUP: Vivaldi ayarları yapılıyor...")
        touch(Template(r"tpl1749820113381.png", record_pos=(0.006, 0.452), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749904409494.png", record_pos=(0.001, 0.847), resolution=(1080, 2400)))
        touch(Template(r"tpl1749904416004.png", record_pos=(0.003, 0.747), resolution=(1080, 2400)))
        touch(Template(r"tpl1749904421373.png", record_pos=(0.0, 0.82), resolution=(1080, 2400)))
        touch(Template(r"tpl1749904428215.png", record_pos=(0.002, 0.812), resolution=(1080, 2400)))
        time.sleep(6)

        # Google'a git
        logger.info("STEP-GOOGLE_NAVIGATE: Google'a gidiliyor...")
        touch(Template(r"tpl1749904432766.png", record_pos=(-0.279, -0.826), resolution=(1080, 2400)))
        time.sleep(2)
        safe_input_text("google.com")
        touch(Template(r"tpl1749841878012.png", record_pos=(0.415, 0.894), resolution=(1080, 2400)))
        time.sleep(5)
        
        # Account creation
        logger.info("STEP-ACCOUNT_CREATION: Hesap oluşturma başlatılıyor...")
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

        # Form filling
        logger.info("STEP-FORM_FILLING: Form doldruluyor...")
        touch(Template(r"tpl1749904950534.png", record_pos=(-0.331, 0.037), resolution=(1080, 2400)))
        time.sleep(1)
        safe_input_text(name)
        
        touch(Template(r"tpl1749820215269.png", record_pos=(-0.32, -0.307), resolution=(1080, 2400)))
        swipe([0.5, 0.4], [0.5, 0.1])
        touch(Template(r"tpl1749820220760.png", record_pos=(-0.32, 0.133), resolution=(1080, 2400)))
        time.sleep(1)
        safe_input_text(surname)
        
        touch(Template(r"tpl1749904972892.png", record_pos=(-0.315, -0.582), resolution=(1080, 2400)))
        touch(Template(r"tpl1749820240083.png", record_pos=(0.305, 0.42), resolution=(1080, 2400)))
        time.sleep(3)

        # Birth date
        logger.info("STEP-BIRTH_DATE: Doğum tarihi giriliyor...")
        touch(Template(r"tpl1749820244946.png", record_pos=(-0.346, -0.2), resolution=(1080, 2400)))
        time.sleep(1)
        random_day = "{:02d}".format(random.randint(1, 27))
        safe_input_text(random_day, use_number_keyboard=True)
        time.sleep(1)
        
        touch(Template(r"tpl1749820250380.png", record_pos=(-0.06, -0.192), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749820264120.png", record_pos=(-0.031, -0.031), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749820269652.png", record_pos=(0.23, -0.198), resolution=(1080, 2400)))
        time.sleep(1)
        
        random_year = str(random.randint(1970, 1998))
        safe_input_text(random_year, use_number_keyboard=True)
        
        touch(Template(r"tpl1749820281691.png", record_pos=(-0.306, -0.004), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749820286644.png", record_pos=(-0.331, 0.167), resolution=(1080, 2400)))
        time.sleep(1)
        touch(Template(r"tpl1749820292229.png", record_pos=(0.307, 0.422), resolution=(1080, 2400)))
        time.sleep(2)
        
        # Gender selection
        if exists(Template(r"tpl1749823752266.png", record_pos=(-0.111, -0.2), resolution=(1080, 2400))):
            touch(Template(r"tpl1749823758705.png", record_pos=(-0.119, -0.195), resolution=(1080, 2400)))
            time.sleep(2)
            
        if exists(Template(r"tpl1750204243315.png", record_pos=(-0.396, 0.08), resolution=(1080, 2400))):
            touch(Template(r"tpl1750204249955.png", record_pos=(-0.098, 0.083), resolution=(1080, 2400)))
            touch(Template(r"tpl1750204255012.png", record_pos=(0.296, 0.767), resolution=(1080, 2400)))
            time.sleep(2)

        if exists(Template(r"tpl1749820720849.png", record_pos=(-0.003, -0.55), resolution=(1080, 2400))):
            touch(Template(r"tpl1749820725515.png", record_pos=(0.003, 0.16), resolution=(1080, 2400)))

        # Gmail username
        logger.info("STEP-USERNAME: Gmail kullanıcı adı giriliyor...")
        time.sleep(1)
        safe_input_text(gmail_username)
        swipe([0.5, 0.4], [0.5, 0.1])
        touch(Template(r"tpl1749820318182.png", record_pos=(0.301, -0.085), resolution=(1080, 2400)))
        time.sleep(5)
        
        # Password
        logger.info("STEP-PASSWORD: Şifre giriliyor...")
        safe_input_text(password)
        time.sleep(0.5)
        swipe([0.5, 0.3], [0.5, 0.1])
        touch(Template(r"tpl1749820355795.png", record_pos=(-0.318, 0.048), resolution=(1080, 2400)))
        time.sleep(1)

        # Password confirmation with intentional mistake
        logger.info("STEP-PASSWORD_CONFIRM: Şifre doğrulama (kasıtlı hata ile)...")
        result = safe_input_text_with_mistakes(password, use_number_keyboard=False, allow_major_mistakes=True)
        
        if result == "major_mistake":
            logger.info("STEP-PASSWORD_MISTAKE: Kasıtlı hata yapıldı, düzeltiliyor...")
            time.sleep(0.5)
            swipe([0.5, 0.4], [0.5, 0.1])
            touch(Template(r"tpl1749821370262.png", record_pos=(0.295, -0.452), resolution=(1080, 2400)))
            time.sleep(2)
            
            touch(Template(r"tpl1749820355795.png", record_pos=(-0.318, 0.048), resolution=(1080, 2400)))
            time.sleep(0.5)
            clear_text_field()
            time.sleep(0.3)
            safe_input_text(password)
            time.sleep(0.5)
        
        swipe([0.5, 0.4], [0.5, 0.1])
        touch(Template(r"tpl1750164310422.png", record_pos=(0.296, 0.456), resolution=(1080, 2400)))
        time.sleep(7)
        
        # Phone number check - CRITICAL POINT
        logger.info("STEP-PHONE_CHECK: Telefon numarası kontrolü...")
        if exists(Template(r"tpl1750164328784.png", record_pos=(-0.11, -0.148), resolution=(1080, 2400))):
            logger.warning("WARNING-PHONE_REQUIRED: Telefon numarası istendi!")
            
            # Save device model to blacklist
            try:
                with open("acmayan.txt", "a", encoding="utf-8") as f:
                    f.write(f"{device_info['model']}\n")
                logger.info(f"INFO-BLACKLIST: Cihaz modeli acmayan.txt'e kaydedildi: {device_info['model']}")
            except Exception as e:
                logger.error(f"ERROR-BLACKLIST: Blacklist kayıt hatası: {e}")
            
            return "phone_required"

        # Continue with recovery email if no phone required
        logger.info("STEP-RECOVERY_EMAIL: Telefon istenmedi, kurtarma emaili giriliyor...")
        kurtarma = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10)) + str(random.randint(10000, 99999)) + "@hotmail"
        safe_input_text(kurtarma)
        touch((830,2181))
        
        touch(Template(r"tpl1750112842201.png", record_pos=(-0.049, -0.424), resolution=(1080, 2400)))
        touch(Template(r"tpl1750112854959.png", record_pos=(0.231, 0.454), resolution=(1080, 2400)))
        time.sleep(2)
        
        touch(Template(r"tpl1749904897594.png", record_pos=(0.31, 0.332), resolution=(1080, 2400)))
        time.sleep(3)
        
        # Complete account creation
        for _ in range(9):
            swipe([0.5, 0.4], [0.5, 0.1])
        
        touch(Template(r"tpl1749904913837.png", record_pos=(0.23, 0.36), resolution=(1080, 2400)))
        time.sleep(8)

        # Save account
        logger.info("STEP-SAVE_ACCOUNT: Gmail hesabı kaydediliyor...")
        save_gmail_to_file(gmail_username, password, kurtarma, device_info['model'])
        
        # Delete account
        logger.info("STEP-DELETE_ACCOUNT: Hesap siliniyor...")
        touch((188,317))        
        device().shell(f"input text 'https://myaccount.google.com/deleteaccount?'")
        device().shell("input keyevent 66")
        time.sleep(3)
        
        if exists(Template(r"tpl1750692297322.png", record_pos=(-0.01, -0.123), resolution=(1080, 2400))):
            device().shell("{password}")
            device().shell("input keyevent 66")
            time.sleep(5)
            
        for _ in range(5):
            swipe([0.5, 0.4], [0.5, 0.1])
        
        touch(Template(r"tpl1750692389968.png", record_pos=(-0.406, -0.006), resolution=(1080, 2400)))
        touch(Template(r"tpl1750692389968.png", record_pos=(-0.406, -0.006), resolution=(1080, 2400)))
        touch(Template(r"tpl1750692396554.png", record_pos=(0.286, 0.552), resolution=(1080, 2400)))
        
        logger.info(f"SUCCESS: Gmail hesabı başarıyla oluşturuldu: {gmail_username}@gmail.com")
        return "success"
        
    except Exception as e:
        logger.error(f"ERROR: Gmail oluşturma hatası: {str(e)}")
        import traceback
        logger.error(f"ERROR-TRACEBACK: {traceback.format_exc()}")
        return "error"

# =============================================================================
# MAIN FUNCTION
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description='Gmail Creator - Single Instance')
    parser.add_argument('--device-id', required=True, help='ADB Device ID')
    parser.add_argument('--instance-id', required=True, help='Instance ID (1-5)')
    parser.add_argument('--reset-mode', choices=['full', 'normal'], default='full', help='Reset mode')
    parser.add_argument('--log-dir', default='./logs', help='Log directory')
    
    args = parser.parse_args()
    
    # Create log directory
    os.makedirs(args.log_dir, exist_ok=True)
    
    # Setup logger
    logger = setup_logger(args.instance_id, args.log_dir)
    
    logger.info(f"STEP-START: Gmail oluşturucu başlatıldı - Instance {args.instance_id}")
    logger.info(f"INFO-DEVICE: Cihaz ID: {args.device_id}")
    logger.info(f"INFO-MODE: Reset modu: {args.reset_mode}")
    
    try:
        # Connect to device
        connect_device(f"android:///{args.device_id}")
        logger.info(f"SUCCESS-CONNECT: Cihaza bağlanıldı: {args.device_id}")
        
        # Create gmail account
        result = create_gmail_account(args, logger)
        
        logger.info(f"RESULT: {result}")
        
        # Exit with specific codes for PHP to handle
        if result == "success":
            sys.exit(0)  # Success
        elif result == "phone_required":
            sys.exit(1)  # Phone required - needs full reset
        else:
            sys.exit(2)  # Error - needs full reset
            
    except Exception as e:
        logger.error(f"FATAL-ERROR: {str(e)}")
        sys.exit(2)  # Error

if __name__ == "__main__":
    main()