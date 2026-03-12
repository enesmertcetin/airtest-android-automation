# -*- encoding=utf8 -*-
"""
Gmail Bot Ana Kontrol Scripti
Tüm bağlı Android cihazları tespit eder ve seçilen cihazlarda botu çalıştırır
"""

import subprocess
import sys
import os
import time
import threading
from datetime import datetime

class DeviceManager:
    def __init__(self):
        self.connected_devices = []
        self.running_processes = {}
        self.bot_script = "cihazsecmeli.py"  # Senin bot scriptinin adı
        
    def get_connected_devices(self):
        """ADB ile bağlı cihazları tespit et"""
        try:
            result = subprocess.run(['adb', 'devices'], capture_output=True, text=True, timeout=10)
            devices = []
            
            for line in result.stdout.split('\n')[1:]:
                if '\tdevice' in line and line.strip():
                    device_id = line.split('\t')[0].strip()
                    if device_id:
                        devices.append(device_id)
            
            return devices
        except Exception as e:
            print(f"❌ ADB cihaz listesi alınamadı: {e}")
            return []
    
    def get_device_info(self, device_id):
        """Cihaz bilgilerini al"""
        try:
            # Model bilgisi
            model_cmd = ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.model']
            model = subprocess.run(model_cmd, capture_output=True, text=True, timeout=5).stdout.strip()
            
            # Marka bilgisi
            brand_cmd = ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.brand']
            brand = subprocess.run(brand_cmd, capture_output=True, text=True, timeout=5).stdout.strip()
            
            # Android sürümü
            version_cmd = ['adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.release']
            android_version = subprocess.run(version_cmd, capture_output=True, text=True, timeout=5).stdout.strip()
            
            return {
                'model': model or 'Bilinmiyor',
                'brand': brand or 'Bilinmiyor', 
                'android': android_version or 'Bilinmiyor'
            }
        except:
            return {'model': 'Bilinmiyor', 'brand': 'Bilinmiyor', 'android': 'Bilinmiyor'}
    
    def show_devices(self):
        """Bağlı cihazları listele"""
        self.connected_devices = self.get_connected_devices()
        
        if not self.connected_devices:
            print("❌ Hiç bağlı Android cihaz bulunamadı!")
            print("🔧 Kontrol edilecekler:")
            print("   • USB Debugging açık mı?")
            print("   • ADB kurulu mu?")
            print("   • Cihaz tanınıyor mu? (adb devices)")
            return False
        
        print(f"\n📱 BAĞLI CİHAZLAR ({len(self.connected_devices)} adet)")
        print("=" * 60)
        
        for i, device in enumerate(self.connected_devices):
            info = self.get_device_info(device)
            status = "🟢 Çalışıyor" if device in self.running_processes else "⚪ Beklemede"
            
            print(f"{i+1:2d}. {device}")
            print(f"     📱 {info['brand']} {info['model']}")
            print(f"     🤖 Android {info['android']}")
            print(f"     📊 {status}")
            print()
        
        return True
    
    def show_menu(self):
        """Ana menüyü göster"""
        print("\n" + "="*60)
        print("🤖 GMAIL BOT KONTROL PANELİ")
        print("="*60)
        print("1. 📱 Tüm cihazlarda çalıştır")
        print("2. 🎯 Seçilen cihazlarda çalıştır") 
        print("3. 🔄 Cihaz listesini yenile")
        print("4. 📊 Çalışan process'leri göster")
        print("5. ⏹️  Tüm bot'ları durdur")
        print("6. 🔧 Tek cihazı durdur")
        print("7. 📋 Log dosyalarını göster")
        print("0. ❌ Çıkış")
        print("="*60)
    
    def run_bot_on_device(self, device_id):
        """Belirtilen cihazda botu çalıştır"""
        if not os.path.exists(self.bot_script):
            print(f"❌ {self.bot_script} dosyası bulunamadı!")
            return None
        
        try:
            log_file = f"bot_log_{device_id.replace(':', '_')}.txt"
            
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(f"Bot başlatıldı: {datetime.now()}\n")
                f.write(f"Cihaz: {device_id}\n")
                f.write("-" * 50 + "\n")
            
            # Process'i başlat
            cmd = [sys.executable, self.bot_script, '--device', device_id]
            process = subprocess.Popen(
                cmd,
                stdout=open(log_file, 'a', encoding='utf-8'),
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            self.running_processes[device_id] = {
                'process': process,
                'log_file': log_file,
                'start_time': datetime.now()
            }
            
            print(f"✅ {device_id} için bot başlatıldı (PID: {process.pid})")
            print(f"📝 Log dosyası: {log_file}")
            return process
            
        except Exception as e:
            print(f"❌ {device_id} için bot başlatılamadı: {e}")
            return None
    
    def run_all_devices(self):
        """Tüm cihazlarda botu çalıştır"""
        if not self.connected_devices:
            print("❌ Bağlı cihaz bulunamadı!")
            return
        
        print(f"\n🚀 {len(self.connected_devices)} cihazda bot başlatılıyor...")
        
        for device in self.connected_devices:
            if device not in self.running_processes:
                self.run_bot_on_device(device)
                time.sleep(2)  # Cihazlar arası kısa bekleme
            else:
                print(f"⚠️  {device} zaten çalışıyor")
    
    def run_selected_devices(self):
        """Seçilen cihazlarda botu çalıştır"""
        if not self.connected_devices:
            print("❌ Bağlı cihaz bulunamadı!")
            return
        
        print("\n🎯 HANGİ CİHAZLARDA ÇALIŞTIRMAK İSTİYORSUNUZ?")
        print("Örnek: 1,2 veya 'all' (tümü için)")
        print("Mevcut cihazlar:")
        
        for i, device in enumerate(self.connected_devices):
            status = "🟢" if device in self.running_processes else "⚪"
            info = self.get_device_info(device)
            print(f"  {i+1}. {status} {device} ({info['brand']} {info['model']})")
        
        try:
            selection = input("\nSeçiminiz: ").strip()
            
            if selection.lower() == 'all':
                self.run_all_devices()
                return
            
            # Virgülle ayrılmış seçimleri işle
            selected_indices = [int(x.strip()) - 1 for x in selection.split(',')]
            
            for index in selected_indices:
                if 0 <= index < len(self.connected_devices):
                    device = self.connected_devices[index]
                    if device not in self.running_processes:
                        self.run_bot_on_device(device)
                        time.sleep(2)
                    else:
                        print(f"⚠️  {device} zaten çalışıyor")
                else:
                    print(f"❌ Geçersiz seçim: {index + 1}")
                    
        except ValueError:
            print("❌ Geçersiz format! Örnek: 1,2")
    
    def show_running_processes(self):
        """Çalışan process'leri göster"""
        if not self.running_processes:
            print("\n📊 Çalışan bot bulunamadı.")
            return
        
        print(f"\n📊 ÇALIŞAN BOTLAR ({len(self.running_processes)} adet)")
        print("=" * 70)
        
        for device_id, info in self.running_processes.items():
            process = info['process']
            start_time = info['start_time']
            running_time = datetime.now() - start_time
            
            # Process'in hala çalışıp çalışmadığını kontrol et
            if process.poll() is None:
                status = "🟢 Çalışıyor"
            else:
                status = f"🔴 Durdu (Exit: {process.returncode})"
            
            device_info = self.get_device_info(device_id)
            
            print(f"📱 {device_id}")
            print(f"   📞 {device_info['brand']} {device_info['model']}")
            print(f"   📊 {status}")
            print(f"   🕐 Çalışma süresi: {str(running_time).split('.')[0]}")
            print(f"   🆔 PID: {process.pid}")
            print(f"   📝 Log: {info['log_file']}")
            print()
    
    def stop_all_bots(self):
        """Tüm bot'ları durdur"""
        if not self.running_processes:
            print("📊 Çalışan bot bulunamadı.")
            return
        
        print(f"\n⏹️  {len(self.running_processes)} bot durduruluyor...")
        
        for device_id, info in list(self.running_processes.items()):
            try:
                process = info['process']
                if process.poll() is None:  # Hala çalışıyorsa
                    process.terminate()
                    process.wait(timeout=5)
                    print(f"✅ {device_id} botu durduruldu")
                else:
                    print(f"ℹ️  {device_id} botu zaten durmuş")
                    
            except Exception as e:
                print(f"❌ {device_id} durdurulamadı: {e}")
                try:
                    process.kill()  # Zorla durdur
                except:
                    pass
            
            finally:
                del self.running_processes[device_id]
        
        print("✅ Tüm botlar durduruldu!")
    
    def stop_single_bot(self):
        """Tek bir botu durdur"""
        if not self.running_processes:
            print("📊 Çalışan bot bulunamadı.")
            return
        
        print("\n🔧 HANGİ BOTU DURDURMAK İSTİYORSUNUZ?")
        devices = list(self.running_processes.keys())
        
        for i, device in enumerate(devices):
            info = self.get_device_info(device)
            print(f"  {i+1}. {device} ({info['brand']} {info['model']})")
        
        try:
            choice = int(input("Seçiminiz (numara): ")) - 1
            if 0 <= choice < len(devices):
                device_id = devices[choice]
                info = self.running_processes[device_id]
                
                try:
                    process = info['process']
                    if process.poll() is None:
                        process.terminate()
                        process.wait(timeout=5)
                        print(f"✅ {device_id} botu durduruldu")
                    else:
                        print(f"ℹ️  {device_id} botu zaten durmuş")
                        
                except Exception as e:
                    print(f"❌ {device_id} durdurulamadı: {e}")
                    try:
                        process.kill()
                    except:
                        pass
                
                finally:
                    del self.running_processes[device_id]
            else:
                print("❌ Geçersiz seçim!")
                
        except ValueError:
            print("❌ Geçersiz numara!")
    
    def show_logs(self):
        """Log dosyalarını göster"""
        log_files = [f for f in os.listdir('.') if f.startswith('bot_log_') and f.endswith('.txt')]
        
        if not log_files:
            print("📋 Log dosyası bulunamadı.")
            return
        
        print(f"\n📋 LOG DOSYALARI ({len(log_files)} adet)")
        print("=" * 50)
        
        for i, log_file in enumerate(log_files):
            try:
                stat = os.stat(log_file)
                size = stat.st_size
                mod_time = datetime.fromtimestamp(stat.st_mtime)
                
                print(f"{i+1:2d}. {log_file}")
                print(f"     📊 Boyut: {size:,} byte")
                print(f"     🕐 Güncelleme: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
                print()
            except:
                print(f"{i+1:2d}. {log_file} (bilgi alınamadı)")
        
        try:
            choice = input("Hangi log'u görmek istiyorsunuz? (numara veya Enter): ").strip()
            if choice:
                index = int(choice) - 1
                if 0 <= index < len(log_files):
                    self.show_log_content(log_files[index])
        except ValueError:
            pass
    
    def show_log_content(self, log_file):
        """Log dosyası içeriğini göster"""
        try:
            print(f"\n📄 {log_file} İÇERİĞİ:")
            print("=" * 60)
            
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # Son 30 satırı göster
            recent_lines = lines[-30:] if len(lines) > 30 else lines
            
            for line in recent_lines:
                print(line.rstrip())
                
            if len(lines) > 30:
                print(f"\n... (toplam {len(lines)} satır, son 30 gösteriliyor)")
                
        except Exception as e:
            print(f"❌ Log okunamadı: {e}")
    
    def cleanup_dead_processes(self):
        """Ölü process'leri temizle"""
        dead_processes = []
        
        for device_id, info in self.running_processes.items():
            if info['process'].poll() is not None:  # Process öldü
                dead_processes.append(device_id)
        
        for device_id in dead_processes:
            del self.running_processes[device_id]
    
    def run(self):
        """Ana döngü"""
        print("🤖 Gmail Bot Kontrol Paneli Başlatılıyor...")
        print("📱 Bağlı cihazlar tespit ediliyor...")
        
        while True:
            try:
                # Ölü process'leri temizle
                self.cleanup_dead_processes()
                
                # Cihazları göster
                if not self.show_devices():
                    input("\nPress Enter to retry...")
                    continue
                
                # Menüyü göster
                self.show_menu()
                
                choice = input("\nSeçiminiz: ").strip()
                
                if choice == '1':
                    self.run_all_devices()
                elif choice == '2':
                    self.run_selected_devices()
                elif choice == '3':
                    print("🔄 Cihaz listesi yenileniyor...")
                elif choice == '4':
                    self.show_running_processes()
                elif choice == '5':
                    self.stop_all_bots()
                elif choice == '6':
                    self.stop_single_bot()
                elif choice == '7':
                    self.show_logs()
                elif choice == '0':
                    print("\n👋 Çıkış yapılıyor...")
                    self.stop_all_bots()
                    break
                else:
                    print("❌ Geçersiz seçim!")
                
                if choice != '3':  # Yenileme dışında kısa bekleme
                    input("\nPress Enter to continue...")
                    
            except KeyboardInterrupt:
                print("\n\n⚠️  Ctrl+C tespit edildi!")
                print("🛑 Tüm botlar durduruluyor...")
                self.stop_all_bots()
                break
            except Exception as e:
                print(f"❌ Beklenmeyen hata: {e}")
                input("Press Enter to continue...")

if __name__ == "__main__":
    # Bot script dosyasının varlığını kontrol et
    if not os.path.exists("cihazsecmeli.py"):
        print("❌ cihazsecmeli.py dosyası bulunamadı!")
        print("🔧 Bu scripti cihazsecmeli.py ile aynı klasörde çalıştırın.")
        input("Press Enter to exit...")
        sys.exit(1)
    
    manager = DeviceManager()
    manager.run()