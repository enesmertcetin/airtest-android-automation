import requests
import json

def test_kaydet_php():
    """kaydet.php dosyasını test et"""
    
    # Test verileri
    test_data = {
        'mail': 'test@gmail.com',
        'parola': 'test123456',
        'kurtarma': 'testkurtarma@hotmail.com'
    }
    
    url = "http://localhost/airtest/insansi-yazan-kiwi.air/kaydet.php"
    
    print("🧪 PHP dosyası test ediliyor...")
    print(f"URL: {url}")
    print(f"Test Verileri: {test_data}")
    print("-" * 50)
    
    try:
        # POST isteği gönder
        response = requests.post(url, data=test_data, timeout=10)
        
        print(f"📡 HTTP Status Code: {response.status_code}")
        print(f"📄 Response Text: {response.text}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"📊 JSON Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                if result.get('success'):
                    print("✅ TEST BAŞARILI - Veritabanına kayıt edildi!")
                else:
                    print(f"❌ TEST BAŞARISIZ - Hata: {result.get('error')}")
            except json.JSONDecodeError:
                print("❌ JSON parse hatası - Response JSON formatında değil")
        else:
            print(f"❌ HTTP Hatası - Status Code: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ BAĞLANTI HATASI - AppServ çalışıyor mu?")
        print("   - AppServ'i başlattığınızdan emin olun")
        print("   - URL'nin doğru olduğunu kontrol edin")
        
    except requests.exceptions.Timeout:
        print("❌ TIMEOUT HATASI - İstek zaman aşımına uğradı")
        
    except Exception as e:
        print(f"❌ GENEL HATA: {e}")

def test_duplicate_mail():
    """Aynı email ile ikinci kez kayıt testi"""
    
    test_data = {
        'mail': 'test@gmail.com',  # Aynı email
        'parola': 'test789',
        'kurtarma': 'testkurtarma2@hotmail.com'
    }
    
    url = "http://localhost/airtest/insansi-yazan-kiwi.air/kaydet.php"
    
    print("\n🔄 Duplicate email testi...")
    print(f"Test Verileri: {test_data}")
    print("-" * 50)
    
    try:
        response = requests.post(url, data=test_data, timeout=10)
        result = response.json()
        
        print(f"📊 JSON Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if not result.get('success') and 'zaten kayıtlı' in result.get('error', ''):
            print("✅ DUPLICATE TEST BAŞARILI - Aynı email reddedildi!")
        else:
            print("❌ DUPLICATE TEST BAŞARISIZ")
            
    except Exception as e:
        print(f"❌ DUPLICATE TEST HATASI: {e}")

def test_invalid_data():
    """Geçersiz veri testi"""
    
    test_cases = [
        {
            'name': 'Eksik email',
            'data': {'parola': 'test123', 'kurtarma': 'test@hotmail.com'}
        },
        {
            'name': 'Geçersiz email formatı',
            'data': {'mail': 'gecersiz-email', 'parola': 'test123', 'kurtarma': 'test@hotmail.com'}
        },
        {
            'name': 'Eksik şifre',
            'data': {'mail': 'test2@gmail.com', 'kurtarma': 'test@hotmail.com'}
        }
    ]
    
    url = "http://localhost/airtest/insansi-yazan-kiwi.air/kaydet.php"
    
    print("\n🚫 Geçersiz veri testleri...")
    print("-" * 50)
    
    for test_case in test_cases:
        print(f"\n📝 Test: {test_case['name']}")
        try:
            response = requests.post(url, data=test_case['data'], timeout=10)
            result = response.json()
            
            if not result.get('success'):
                print(f"✅ {test_case['name']} - Başarıyla reddedildi: {result.get('error')}")
            else:
                print(f"❌ {test_case['name']} - Kabul edilmemeli!")
                
        except Exception as e:
            print(f"❌ {test_case['name']} test hatası: {e}")

if __name__ == "__main__":
    print("🧪 KAYDET.PHP TEST PROGRAMI")
    print("=" * 50)
    
    # Ana test
    test_kaydet_php()
    
    # Duplicate test
    test_duplicate_mail()
    
    # Geçersiz veri testleri
    test_invalid_data()
    
    print("\n✅ TÜM TESTLER TAMAMLANDI")