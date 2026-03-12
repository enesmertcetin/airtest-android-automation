# -*- encoding=utf8 -*-
"""
Ultra Modern Gmail Bot Manager
Professional-grade bot management interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import queue
import time
import sys
import os
from datetime import datetime
import json
import math

# Modern UI kütüphanesi
try:
    import ttkbootstrap as ttk_modern
    from ttkbootstrap.constants import *
    MODERN_UI = True
except ImportError:
    MODERN_UI = False

class UltraModernBotManager:
    def __init__(self):
        # Ana window
        if MODERN_UI:
            self.root = ttk_modern.Window(themename="superhero")  # Modern dark theme
        else:
            self.root = tk.Tk()
            self.setup_fallback_style()
        
        self.root.title("Gmail Bot Manager Pro 2.0")
        self.root.geometry("1800x1000")
        self.root.minsize(1400, 800)
        
        # Modern renkler
        self.colors = {
            'bg_primary': '#0D1117',      # GitHub dark
            'bg_secondary': '#161B22',    # Sidebar
            'bg_card': '#21262D',         # Cards
            'bg_input': '#0D1117',        # Input fields
            'text_primary': '#F0F6FC',    # Main text
            'text_secondary': '#7D8590',  # Secondary text
            'accent_blue': '#238636',     # Success green
            'accent_red': '#DA3633',      # Error red
            'accent_orange': '#FB8500',   # Warning orange
            'accent_purple': '#8B5CF6',   # Info purple
            'border': '#30363D',          # Borders
            'log_bg': '#0D1117',          # Log background
            'log_text': '#E6EDF3',        # Log text
            'log_timestamp': '#7D8590',   # Timestamps
            'log_success': '#238636',     # Success messages
            'log_error': '#F85149',       # Error messages
            'log_warning': '#F0883E',     # Warning messages
            'log_info': '#79C0FF'         # Info messages
        }
        
        # Veri yapıları
        self.devices = []
        self.processes = {}
        self.device_info = {}
        self.running = True
        self.current_page = 0
        self.devices_per_page = 20
        self.search_term = ""
        self.search_placeholder_active = True
        
        # İstatistikler
        self.stats = {
            'total_accounts': 0,
            'active_devices': 0,
            'errors': 0,
            'uptime': datetime.now()
        }
        
        # UI bileşenleri
        self.device_frames = {}
        self.log_texts = {}
        self.log_data = {}  # Her cihaz için log verilerini sakla
        
        # Başlat
        self.detect_devices()
        self.setup_gui()
        self.start_updates()
        
        # Kapatma olayı
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_fallback_style(self):
        """Modern UI yoksa fallback stil"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Modern renkler uygula
        style.configure('Modern.TFrame', background=self.colors['bg_primary'])
        style.configure('Modern.TLabel', 
                       background=self.colors['bg_primary'], 
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 10))
        
        self.root.configure(bg=self.colors['bg_primary'])
    
    def detect_devices(self):
        """Gelişmiş cihaz tespiti"""
        try:
            result = subprocess.run(['adb', 'devices'], capture_output=True, text=True, timeout=10)
            devices = []
            
            for line in result.stdout.split('\n')[1:]:
                if '\tdevice' in line and line.strip():
                    device_id = line.split('\t')[0].strip()
                    if device_id:
                        devices.append(device_id)
            
            self.devices = devices
            
            # Paralel cihaz bilgisi alma
            threads = []
            for device in self.devices:
                thread = threading.Thread(target=self.fetch_device_info, args=(device,))
                thread.start()
                threads.append(thread)
            
            # Tüm thread'lerin bitmesini bekle
            for thread in threads:
                thread.join(timeout=5)
            
            if len(self.devices) == 0:
                messagebox.showerror("Cihaz Bulunamadı", 
                    "❌ Hiç Android cihaz tespit edilemedi!\n\n"
                    "🔧 Kontrol Listesi:\n"
                    "• USB Debugging etkin mi?\n"
                    "• ADB driver kurulu mu?\n"
                    "• Cihazlar yetkilendirildi mi?\n"
                    "• USB kabloları çalışıyor mu?"
                )
                sys.exit(1)
                
        except Exception as e:
            messagebox.showerror("Sistem Hatası", f"❌ Cihaz tespiti başarısız:\n{e}")
            sys.exit(1)
    
    def fetch_device_info(self, device_id):
        """Tek cihaz bilgisi al (thread-safe)"""
        try:
            info = {
                'id': device_id,
                'model': 'Loading...',
                'brand': 'Loading...',
                'android': 'N/A',
                'api': 'N/A',
                'battery': 'N/A',
                'temperature': 'N/A',
                'memory': 'N/A',
                'status': 'disconnected',
                'accounts_created': 0,
                'errors': 0,
                'warnings': 0,
                'start_time': None,
                'last_activity': datetime.now()
            }
            
            # Temel bilgiler
            commands = {
                'model': ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.model'],
                'brand': ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.brand'],
                'android': ['adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.release'],
                'api': ['adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.sdk']
            }
            
            for key, cmd in commands.items():
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
                    info[key] = result.stdout.strip() or 'Unknown'
                except:
                    info[key] = 'Unknown'
            
            # Batarya seviyesi
            try:
                battery_cmd = ['adb', '-s', device_id, 'shell', 'dumpsys', 'battery']
                battery_result = subprocess.run(battery_cmd, capture_output=True, text=True, timeout=3)
                for line in battery_result.stdout.split('\n'):
                    if 'level:' in line:
                        info['battery'] = line.split(':')[1].strip() + '%'
                        break
            except:
                pass
            
            # RAM kullanımı
            try:
                mem_cmd = ['adb', '-s', device_id, 'shell', 'cat', '/proc/meminfo']
                mem_result = subprocess.run(mem_cmd, capture_output=True, text=True, timeout=3)
                for line in mem_result.stdout.split('\n'):
                    if 'MemAvailable:' in line:
                        available = int(line.split()[1]) // 1024  # MB
                        info['memory'] = f"{available}MB"
                        break
            except:
                pass
            
            info['full_name'] = f"{info['brand']} {info['model']}"
            info['display_name'] = f"{device_id[:8]}... ({info['brand']} {info['model'][:10]})"
            
            # Eksik alanları ekle
            if 'warnings' not in info:
                info['warnings'] = 0
            if 'last_activity' not in info:
                info['last_activity'] = datetime.now()
            
            self.device_info[device_id] = info
            
        except Exception as e:
            self.device_info[device_id] = {
                'id': device_id,
                'model': 'Error',
                'brand': 'Error',
                'android': 'N/A',
                'api': 'N/A',
                'battery': 'N/A',
                'temperature': 'N/A',
                'memory': 'N/A',
                'full_name': 'Connection Error',
                'display_name': f"{device_id[:8]}... (Error)",
                'status': 'error',
                'accounts_created': 0,
                'errors': 1,
                'warnings': 0,
                'start_time': None,
                'last_activity': datetime.now()
            }
    
    def setup_gui(self):
        """Ultra modern GUI setup"""
        # Ana container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True)
        
        # Sidebar
        self.setup_sidebar(main_container)
        
        # Ana içerik alanı
        self.setup_main_content(main_container)
        
        # Alt durum çubuğu
        self.setup_modern_status_bar()
    
    def setup_sidebar(self, parent):
        """Modern sidebar"""
        if MODERN_UI:
            sidebar = ttk.Frame(parent, style='secondary.TFrame', width=300)
        else:
            sidebar = tk.Frame(parent, bg=self.colors['bg_secondary'], width=300)
        sidebar.pack(side='left', fill='y', padx=0, pady=0)
        sidebar.pack_propagate(False)
        
        # Logo ve başlık
        header_frame = ttk.Frame(sidebar)
        header_frame.pack(fill='x', padx=20, pady=20)
        
        if MODERN_UI:
            title_label = ttk.Label(header_frame, 
                                  text="Gmail Bot Manager", 
                                  font=('Segoe UI', 16, 'bold'),
                                  style='inverse.TLabel')
            subtitle_label = ttk.Label(header_frame, 
                                     text="Professional Edition", 
                                     font=('Segoe UI', 9),
                                     style='secondary.TLabel')
        else:
            title_label = tk.Label(header_frame, 
                                 text="Gmail Bot Manager", 
                                 font=('Segoe UI', 16, 'bold'),
                                 bg=self.colors['bg_secondary'],
                                 fg=self.colors['text_primary'])
            subtitle_label = tk.Label(header_frame, 
                                    text="Professional Edition", 
                                    font=('Segoe UI', 9),
                                    bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_secondary'])
        
        title_label.pack(anchor='w')
        subtitle_label.pack(anchor='w')
        
        # İstatistik kartları
        self.setup_stat_cards(sidebar)
        
        # Kontrol butonları
        self.setup_control_buttons(sidebar)
        
        # Cihaz filtreleme
        self.setup_device_filter(sidebar)
    
    def setup_stat_cards(self, parent):
        """Modern istatistik kartları"""
        stats_frame = ttk.Frame(parent)
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        # Toplam hesaplar
        self.create_stat_card(stats_frame, "📧", "Toplam Hesap", "0", 0)
        
        # Aktif cihazlar
        self.create_stat_card(stats_frame, "📱", "Aktif Cihaz", "0/0", 1)
        
        # Hata sayısı
        self.create_stat_card(stats_frame, "⚠️", "Toplam Hata", "0", 2)
        
        # Çalışma süresi
        self.create_stat_card(stats_frame, "⏱️", "Çalışma Süresi", "00:00:00", 3)
    
    def create_stat_card(self, parent, icon, title, value, row):
        """Tek istatistik kartı oluştur"""
        if MODERN_UI:
            card = ttk.Frame(parent, style='dark.TFrame', padding=15)
        else:
            card = tk.Frame(parent, bg=self.colors['bg_card'], relief='flat', bd=1)
        card.pack(fill='x', pady=5)
        
        # İkon
        if MODERN_UI:
            icon_label = ttk.Label(card, text=icon, font=('Segoe UI', 20))
        else:
            icon_label = tk.Label(card, text=icon, font=('Segoe UI', 20),
                                bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        icon_label.pack(side='left', padx=(0, 10))
        
        # Metin alanı
        text_frame = ttk.Frame(card)
        text_frame.pack(side='left', fill='both', expand=True)
        
        if MODERN_UI:
            title_label = ttk.Label(text_frame, text=title, font=('Segoe UI', 9))
            value_label = ttk.Label(text_frame, text=value, font=('Segoe UI', 14, 'bold'))
        else:
            title_label = tk.Label(text_frame, text=title, font=('Segoe UI', 9),
                                 bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
            value_label = tk.Label(text_frame, text=value, font=('Segoe UI', 14, 'bold'),
                                 bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        
        title_label.pack(anchor='w')
        value_label.pack(anchor='w')
        
        # Referansları sakla
        setattr(self, f'stat_value_{row}', value_label)
    
    def setup_control_buttons(self, parent):
        """Modern kontrol butonları"""
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill='x', padx=20, pady=20)
        
        if MODERN_UI:
            ttk.Label(control_frame, text="Kontrol Paneli", 
                     font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))
        else:
            tk.Label(control_frame, text="Kontrol Paneli", 
                    font=('Segoe UI', 12, 'bold'),
                    bg=self.colors['bg_secondary'],
                    fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 10))
        
        # Başlat butonu
        if MODERN_UI:
            start_btn = ttk.Button(control_frame, text="🚀 Tümünü Başlat", 
                                 command=self.start_all_bots,
                                 style='success.TButton')
        else:
            start_btn = tk.Button(control_frame, text="🚀 Tümünü Başlat",
                                command=self.start_all_bots,
                                bg=self.colors['accent_blue'], fg='white',
                                font=('Segoe UI', 10), relief='flat', pady=8)
        start_btn.pack(fill='x', pady=2)
        
        # Durdur butonu
        if MODERN_UI:
            stop_btn = ttk.Button(control_frame, text="⏹️ Tümünü Durdur", 
                                command=self.stop_all_bots,
                                style='danger.TButton')
        else:
            stop_btn = tk.Button(control_frame, text="⏹️ Tümünü Durdur",
                               command=self.stop_all_bots,
                               bg=self.colors['accent_red'], fg='white',
                               font=('Segoe UI', 10), relief='flat', pady=8)
        stop_btn.pack(fill='x', pady=2)
        
        # Yenile butonu
        if MODERN_UI:
            refresh_btn = ttk.Button(control_frame, text="🔄 Yenile", 
                                   command=self.refresh_devices,
                                   style='info.TButton')
        else:
            refresh_btn = tk.Button(control_frame, text="🔄 Yenile",
                                  command=self.refresh_devices,
                                  bg=self.colors['accent_purple'], fg='white',
                                  font=('Segoe UI', 10), relief='flat', pady=8)
        refresh_btn.pack(fill='x', pady=2)
    
    def setup_device_filter(self, parent):
        """Cihaz filtreleme ve arama"""
        filter_frame = ttk.Frame(parent)
        filter_frame.pack(fill='x', padx=20, pady=20)
        
        if MODERN_UI:
            ttk.Label(filter_frame, text="Cihaz Filtreleme", 
                     font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))
        else:
            tk.Label(filter_frame, text="Cihaz Filtreleme", 
                    font=('Segoe UI', 12, 'bold'),
                    bg=self.colors['bg_secondary'],
                    fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 10))
        
        # Arama kutusu
        search_frame = ttk.Frame(filter_frame)
        search_frame.pack(fill='x', pady=5)
        
        if MODERN_UI:
            self.search_entry = ttk.Entry(search_frame)
            # Manual placeholder
            self.search_entry.insert(0, "Cihaz ara...")
            self.search_entry.configure(foreground='gray')
            self.search_entry.bind('<FocusIn>', self.on_entry_focus_in)
            self.search_entry.bind('<FocusOut>', self.on_entry_focus_out)
        else:
            self.search_entry = tk.Entry(search_frame, bg=self.colors['bg_input'],
                                       fg=self.colors['text_primary'], relief='flat',
                                       font=('Segoe UI', 10))
            # Manual placeholder
            self.search_entry.insert(0, "Cihaz ara...")
            self.search_entry.configure(fg='gray')
            self.search_entry.bind('<FocusIn>', self.on_entry_focus_in)
            self.search_entry.bind('<FocusOut>', self.on_entry_focus_out)
        
        self.search_entry.pack(fill='x')
        self.search_entry.bind('<KeyRelease>', self.on_search_change)
        self.search_placeholder_active = True
        
        # Sayfalama kontrolleri
        page_frame = ttk.Frame(filter_frame)
        page_frame.pack(fill='x', pady=10)
        
        if MODERN_UI:
            self.prev_btn = ttk.Button(page_frame, text="◀", command=self.prev_page,
                                     width=3, style='secondary.TButton')
            self.next_btn = ttk.Button(page_frame, text="▶", command=self.next_page,
                                     width=3, style='secondary.TButton')
            self.page_label = ttk.Label(page_frame, text="1/1")
        else:
            self.prev_btn = tk.Button(page_frame, text="◀", command=self.prev_page,
                                    width=3, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                                    relief='flat', font=('Segoe UI', 10))
            self.next_btn = tk.Button(page_frame, text="▶", command=self.next_page,
                                    width=3, bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                                    relief='flat', font=('Segoe UI', 10))
            self.page_label = tk.Label(page_frame, text="1/1",
                                     bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                                     font=('Segoe UI', 10))
        
        self.prev_btn.pack(side='left')
        self.page_label.pack(side='left', padx=10, expand=True)
        self.next_btn.pack(side='right')
    
    def setup_main_content(self, parent):
        """Ana içerik alanı"""
        if MODERN_UI:
            main_frame = ttk.Frame(parent, style='primary.TFrame')
        else:
            main_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        main_frame.pack(side='right', fill='both', expand=True)
        
        # Başlık
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', padx=30, pady=20)
        
        if MODERN_UI:
            devices_title = ttk.Label(header_frame, 
                                    text=f"Cihaz Yönetimi ({len(self.devices)} cihaz)",
                                    font=('Segoe UI', 20, 'bold'))
        else:
            devices_title = tk.Label(header_frame, 
                                   text=f"Cihaz Yönetimi ({len(self.devices)} cihaz)",
                                   font=('Segoe UI', 20, 'bold'),
                                   bg=self.colors['bg_primary'],
                                   fg=self.colors['text_primary'])
        devices_title.pack(anchor='w')
        
        # Cihaz grid alanı
        self.setup_device_grid(main_frame)
    
    def setup_device_grid(self, parent):
        """Modern cihaz grid sistemi"""
        # Scrollable frame
        canvas = tk.Canvas(parent, bg=self.colors['bg_primary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=30, pady=20)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse wheel binding
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Cihaz kartlarını oluştur
        self.create_device_cards()
    
    def create_device_cards(self):
        """Modern cihaz kartları"""
        # Mevcut kartları temizle
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Filtrelenmiş cihazlar
        filtered_devices = self.get_filtered_devices()
        
        # Sayfalama
        start_idx = self.current_page * self.devices_per_page
        end_idx = min(start_idx + self.devices_per_page, len(filtered_devices))
        page_devices = filtered_devices[start_idx:end_idx]
        
        # Grid layout (4 kolon)
        cols = 4
        for i, device_id in enumerate(page_devices):
            row = i // cols
            col = i % cols
            
            self.create_device_card(self.scrollable_frame, device_id, row, col)
        
        # Sayfa bilgisini güncelle
        total_pages = math.ceil(len(filtered_devices) / self.devices_per_page)
        self.page_label.config(text=f"{self.current_page + 1}/{max(1, total_pages)}")
        
        # Buton durumları
        self.prev_btn.config(state='normal' if self.current_page > 0 else 'disabled')
        self.next_btn.config(state='normal' if self.current_page < total_pages - 1 else 'disabled')
    
    def create_device_card(self, parent, device_id, row, col):
        """Tek cihaz kartı"""
        info = self.device_info.get(device_id, {})
        
        # Ana kart frame
        if MODERN_UI:
            card = ttk.Frame(parent, style='dark.TFrame', padding=15)
        else:
            card = tk.Frame(parent, bg=self.colors['bg_card'], relief='solid', bd=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
        
        # Grid weight
        parent.columnconfigure(col, weight=1)
        
        # Cihaz başlığı
        header_frame = ttk.Frame(card)
        header_frame.pack(fill='x', pady=(0, 10))
        
        # Durum ikonu
        status = info.get('status', 'disconnected')
        status_icons = {
            'running': '🟢',
            'starting': '🟡',
            'error': '🔴',
            'disconnected': '⚪'
        }
        
        if MODERN_UI:
            status_label = ttk.Label(header_frame, text=status_icons.get(status, '⚪'),
                                   font=('Segoe UI', 16))
            device_label = ttk.Label(header_frame, text=device_id[:12] + "...",
                                   font=('Segoe UI', 11, 'bold'))
        else:
            status_label = tk.Label(header_frame, text=status_icons.get(status, '⚪'),
                                  font=('Segoe UI', 16), bg=self.colors['bg_card'])
            device_label = tk.Label(header_frame, text=device_id[:12] + "...",
                                  font=('Segoe UI', 11, 'bold'),
                                  bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        
        status_label.pack(side='left')
        device_label.pack(side='left', padx=(5, 0))
        
        # Cihaz bilgileri
        info_frame = ttk.Frame(card)
        info_frame.pack(fill='x', pady=5)
        
        details = [
            f"📱 {info.get('brand', 'Unknown')} {info.get('model', 'Unknown')[:15]}",
            f"🤖 Android {info.get('android', 'N/A')}",
            f"🔋 {info.get('battery', 'N/A')}",
            f"💾 {info.get('memory', 'N/A')}"
        ]
        
        for detail in details:
            if MODERN_UI:
                detail_label = ttk.Label(info_frame, text=detail, font=('Segoe UI', 8))
            else:
                detail_label = tk.Label(info_frame, text=detail, font=('Segoe UI', 8),
                                      bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
            detail_label.pack(anchor='w')
        
        # İstatistikler
        stats_frame = ttk.Frame(card)
        stats_frame.pack(fill='x', pady=10)
        
        accounts = info.get('accounts_created', 0)
        errors = info.get('errors', 0)
        
        if MODERN_UI:
            accounts_label = ttk.Label(stats_frame, text=f"📧 {accounts}",
                                     font=('Segoe UI', 9, 'bold'))
            errors_label = ttk.Label(stats_frame, text=f"❌ {errors}",
                                   font=('Segoe UI', 9, 'bold'))
        else:
            accounts_label = tk.Label(stats_frame, text=f"📧 {accounts}",
                                    font=('Segoe UI', 9, 'bold'),
                                    bg=self.colors['bg_card'], fg=self.colors['accent_blue'])
            errors_label = tk.Label(stats_frame, text=f"❌ {errors}",
                                  font=('Segoe UI', 9, 'bold'),
                                  bg=self.colors['bg_card'], fg=self.colors['accent_red'])
        
        accounts_label.pack(side='left')
        errors_label.pack(side='right')
        
        # Kontrol butonları
        button_frame = ttk.Frame(card)
        button_frame.pack(fill='x', pady=(10, 0))
        
        device_index = self.devices.index(device_id)
        
        if MODERN_UI:
            start_btn = ttk.Button(button_frame, text="▶",
                                 command=lambda: self.start_single_bot(device_id, device_index),
                                 width=3, style='success.TButton')
            stop_btn = ttk.Button(button_frame, text="⏹",
                                command=lambda: self.stop_single_bot(device_id, device_index),
                                width=3, style='danger.TButton')
            log_btn = ttk.Button(button_frame, text="📋",
                               command=lambda: self.show_device_log(device_id),
                               width=3, style='info.TButton')
        else:
            start_btn = tk.Button(button_frame, text="▶",
                                command=lambda: self.start_single_bot(device_id, device_index),
                                width=3, bg=self.colors['accent_blue'], fg='white',
                                relief='flat', font=('Segoe UI', 9))
            stop_btn = tk.Button(button_frame, text="⏹",
                               command=lambda: self.stop_single_bot(device_id, device_index),
                               width=3, bg=self.colors['accent_red'], fg='white',
                               relief='flat', font=('Segoe UI', 9))
            log_btn = tk.Button(button_frame, text="📋",
                              command=lambda: self.show_device_log(device_id),
                              width=3, bg=self.colors['accent_purple'], fg='white',
                              relief='flat', font=('Segoe UI', 9))
        
        start_btn.pack(side='left', padx=2)
        stop_btn.pack(side='left', padx=2)
        log_btn.pack(side='right', padx=2)
        
        # Kartı sakla
        self.device_frames[device_id] = card
    
    def show_device_log(self, device_id):
        """Modern log penceresi"""
        log_window = tk.Toplevel(self.root)
        log_window.title(f"Device Log - {device_id}")
        log_window.geometry("900x600")
        log_window.configure(bg=self.colors['bg_primary'])
        
        # Header
        header = tk.Frame(log_window, bg=self.colors['bg_secondary'], height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        device_info = self.device_info.get(device_id, {})
        title_label = tk.Label(header, 
                             text=f"📱 {device_info.get('full_name', device_id)}",
                             font=('Segoe UI', 14, 'bold'),
                             bg=self.colors['bg_secondary'],
                             fg=self.colors['text_primary'])
        title_label.pack(pady=15)
        
        # Log area
        log_frame = tk.Frame(log_window, bg=self.colors['bg_primary'])
        log_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Modern log text
        log_text = tk.Text(log_frame,
                          bg=self.colors['log_bg'],
                          fg=self.colors['log_text'],
                          font=('JetBrains Mono', 10),
                          insertbackground=self.colors['log_text'],
                          selectbackground=self.colors['border'],
                          relief='flat',
                          padx=15,
                          pady=15)
        
        scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=log_text.yview)
        log_text.configure(yscrollcommand=scrollbar.set)
        
        log_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Log verilerini yükle
        if device_id in self.log_data and self.log_data[device_id]:
            for log_line in self.log_data[device_id]:
                log_text.insert(tk.END, log_line + '\n')
        else:
            initial_msg = f"[{datetime.now().strftime('%H:%M:%S')}] ℹ️ Cihaz bağlantısı bekleniyor..."
            log_text.insert('1.0', initial_msg + '\n')
        
        log_text.see(tk.END)
        
        # Gerçek zamanlı güncelleme için referans sakla
        self.log_texts[device_id] = log_text
        
        # Window kapatma olayını yakalamak için
        def on_log_window_close():
            if device_id in self.log_texts:
                del self.log_texts[device_id]
            log_window.destroy()
        
        log_window.protocol("WM_DELETE_WINDOW", on_log_window_close)
    
    def setup_modern_status_bar(self):
        """Modern durum çubuğu"""
        if MODERN_UI:
            status_frame = ttk.Frame(self.root, style='secondary.TFrame', height=30)
        else:
            status_frame = tk.Frame(self.root, bg=self.colors['bg_secondary'], height=30)
        status_frame.pack(side='bottom', fill='x')
        status_frame.pack_propagate(False)
        
        if MODERN_UI:
            self.status_label = ttk.Label(status_frame, text="✅ Sistem hazır")
            self.time_label = ttk.Label(status_frame, text="")
        else:
            self.status_label = tk.Label(status_frame, text="✅ Sistem hazır",
                                       bg=self.colors['bg_secondary'],
                                       fg=self.colors['text_secondary'],
                                       font=('Segoe UI', 9))
            self.time_label = tk.Label(status_frame, text="",
                                     bg=self.colors['bg_secondary'],
                                     fg=self.colors['text_secondary'],
                                     font=('Segoe UI', 9))
        
        self.status_label.pack(side='left', padx=20, pady=5)
        self.time_label.pack(side='right', padx=20, pady=5)
    
    def get_filtered_devices(self):
        """Filtrelenmiş cihaz listesi"""
        filtered = self.devices
        
        if self.search_term:
            filtered = [d for d in self.devices 
                       if self.search_term.lower() in d.lower() 
                       or self.search_term.lower() in self.device_info.get(d, {}).get('full_name', '').lower()]
        
        return filtered
    
    def on_entry_focus_in(self, event):
        """Arama kutusuna odaklanıldığında placeholder'ı kaldır"""
        if self.search_placeholder_active:
            self.search_entry.delete(0, tk.END)
            if MODERN_UI:
                self.search_entry.configure(foreground='white')
            else:
                self.search_entry.configure(fg=self.colors['text_primary'])
            self.search_placeholder_active = False
    
    def on_entry_focus_out(self, event):
        """Arama kutusundan çıkıldığında placeholder'ı geri ekle"""
        if not self.search_entry.get():
            self.search_entry.insert(0, "Cihaz ara...")
            if MODERN_UI:
                self.search_entry.configure(foreground='gray')
            else:
                self.search_entry.configure(fg='gray')
            self.search_placeholder_active = True
    
    def on_search_change(self, event):
        """Arama değiştiğinde"""
        if not self.search_placeholder_active:
            self.search_term = self.search_entry.get()
        else:
            self.search_term = ""
        self.current_page = 0
        self.create_device_cards()
    
    def prev_page(self):
        """Önceki sayfa"""
        if self.current_page > 0:
            self.current_page -= 1
            self.create_device_cards()
    
    def next_page(self):
        """Sonraki sayfa"""
        filtered_devices = self.get_filtered_devices()
        total_pages = math.ceil(len(filtered_devices) / self.devices_per_page)
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.create_device_cards()
    
    def start_updates(self):
        """Güncelleme döngüleri"""
        self.update_stats()
        self.update_time()
    
    def update_stats(self):
        """İstatistikleri güncelle"""
        total_accounts = sum(info.get('accounts_created', 0) for info in self.device_info.values())
        active_count = sum(1 for info in self.device_info.values() if info.get('status') == 'running')
        total_errors = sum(info.get('errors', 0) for info in self.device_info.values())
        
        uptime = datetime.now() - self.stats['uptime']
        uptime_str = str(uptime).split('.')[0]
        
        # Stat labels'ı güncelle
        if hasattr(self, 'stat_value_0'):
            self.stat_value_0.config(text=str(total_accounts))
        if hasattr(self, 'stat_value_1'):
            self.stat_value_1.config(text=f"{active_count}/{len(self.devices)}")
        if hasattr(self, 'stat_value_2'):
            self.stat_value_2.config(text=str(total_errors))
        if hasattr(self, 'stat_value_3'):
            self.stat_value_3.config(text=uptime_str)
        
        # Cihaz kartlarını güncelle
        self.create_device_cards()
        
        self.root.after(3000, self.update_stats)  # 3 saniyede bir
    
    def update_time(self):
        """Zamanı güncelle"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def add_log(self, device_id, message, log_type='info'):
        """Modern log ekleme"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Type icons
        type_icons = {
            'info': 'ℹ️',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌'
        }
        
        formatted_message = f"[{timestamp}] {type_icons.get(log_type, 'ℹ️')} {message}"
        
        # Log data'ya ekle
        if device_id not in self.log_data:
            self.log_data[device_id] = []
        
        self.log_data[device_id].append(formatted_message)
        
        # Maksimum 1000 satır tut
        if len(self.log_data[device_id]) > 1000:
            self.log_data[device_id] = self.log_data[device_id][-1000:]
        
        # Eğer log window açıksa güncelle
        if device_id in self.log_texts:
            log_text = self.log_texts[device_id]
            try:
                log_text.insert(tk.END, formatted_message + '\n')
                log_text.see(tk.END)
                
                # Text widget'ında da maksimum satır kontrolü
                lines = log_text.get('1.0', tk.END).split('\n')
                if len(lines) > 1000:
                    log_text.delete('1.0', f'{len(lines)-1000}.0')
            except:
                pass  # Widget silinmişse hata vermez
    
    def start_single_bot(self, device_id, index):
        """Tek bot başlat"""
        if device_id in self.processes and self.processes[device_id].poll() is None:
            self.add_log(device_id, "⚠️ Bot zaten çalışıyor!", 'warning')
            return
        
        try:
            self.add_log(device_id, f"🚀 Bot başlatılıyor... (Cihaz: {device_id})", 'info')
            self.device_info[device_id]['status'] = 'starting'
            
            # Bot process'ini başlat
            cmd = [sys.executable, "cihazsecmeli.py", "--device", device_id]
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            self.processes[device_id] = process
            self.device_info[device_id]['start_time'] = datetime.now()
            self.device_info[device_id]['status'] = 'running'
            self.add_log(device_id, f"✅ Bot başlatıldı (PID: {process.pid})", 'success')
            
            # Log okuyucu thread başlat
            thread = threading.Thread(
                target=self.read_process_output, 
                args=(process, device_id),
                daemon=True
            )
            thread.start()
            
        except Exception as e:
            self.add_log(device_id, f"❌ Bot başlatılamadı: {e}", 'error')
            self.device_info[device_id]['status'] = 'error'
            self.device_info[device_id]['errors'] += 1
    
    def stop_single_bot(self, device_id, index):
        """Tek bot durdur"""
        if device_id not in self.processes:
            self.add_log(device_id, "ℹ️ Bot zaten durdurulmuş", 'info')
            return
        
        try:
            process = self.processes[device_id]
            if process.poll() is None:
                self.add_log(device_id, "⏹️ Bot durduruluyor...", 'warning')
                process.terminate()
                
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.add_log(device_id, "🔨 Zorla durduruldu", 'warning')
                    process.kill()
                
                self.add_log(device_id, "✅ Bot durduruldu", 'success')
            else:
                self.add_log(device_id, "ℹ️ Bot zaten durmuş", 'info')
            
            self.device_info[device_id]['status'] = 'disconnected'
            del self.processes[device_id]
            
        except Exception as e:
            self.add_log(device_id, f"❌ Bot durdurulamadı: {e}", 'error')
            self.device_info[device_id]['errors'] += 1
    
    def read_process_output(self, process, device_id):
        """Process çıktısını oku"""
        try:
            while process.poll() is None and self.running:
                line = process.stdout.readline()
                if line:
                    line = line.strip()
                    if line:
                        # Gmail hesabı oluşturuldu kontrolü
                        if "HESAP BAŞARIYLA OLUŞTURULDU" in line:
                            self.device_info[device_id]['accounts_created'] += 1
                            self.root.after(0, lambda l=line: self.add_log(device_id, l, 'success'))
                        # Hata kontrolü
                        elif "HATA" in line.upper() or "ERROR" in line.upper():
                            self.device_info[device_id]['errors'] += 1
                            self.root.after(0, lambda l=line: self.add_log(device_id, l, 'error'))
                        # Uyarı kontrolü
                        elif "WARNING" in line.upper() or "UYARI" in line.upper():
                            self.device_info[device_id]['warnings'] += 1
                            self.root.after(0, lambda l=line: self.add_log(device_id, l, 'warning'))
                        else:
                            self.root.after(0, lambda l=line: self.add_log(device_id, l, 'info'))
                        
                        self.device_info[device_id]['last_activity'] = datetime.now()
                else:
                    time.sleep(0.1)
            
            # Process bitti
            if self.running:
                return_code = process.returncode
                if return_code == 0:
                    self.root.after(0, lambda: self.add_log(device_id, "✅ Bot normal şekilde sonlandı", 'success'))
                else:
                    self.root.after(0, lambda rc=return_code: self.add_log(device_id, f"❌ Bot hata ile sonlandı (kod: {rc})", 'error'))
                
                self.device_info[device_id]['status'] = 'disconnected'
                
        except Exception as e:
            self.root.after(0, lambda err=str(e): self.add_log(device_id, f"❌ Log okuma hatası: {err}", 'error'))
    
    def start_all_bots(self):
        """Tüm botları başlat"""
        for i, device_id in enumerate(self.devices):
            self.start_single_bot(device_id, i)
    
    def stop_all_bots(self):
        """Tüm botları durdur"""
        for i, device_id in enumerate(self.devices):
            self.stop_single_bot(device_id, i)
    
    def refresh_devices(self):
        """Cihazları yenile"""
        self.status_label.config(text="🔄 Cihazlar yenileniyor...")
        threading.Thread(target=self.detect_devices, daemon=True).start()
        self.root.after(2000, lambda: self.status_label.config(text="✅ Sistem hazır"))
    
    def on_closing(self):
        """Uygulama kapatma"""
        if messagebox.askokcancel("Çıkış", 
            "Uygulamayı kapatmak istiyor musunuz?\n\nTüm çalışan botlar durdurulacak."):
            self.running = False
            self.stop_all_bots()
            self.root.destroy()

def main():
    """Ana fonksiyon"""
    if not os.path.exists("cihazsecmeli.py"):
        messagebox.showerror("Dosya Bulunamadı", 
            "cihazsecmeli.py dosyası bulunamadı!\n\n"
            "Bu GUI'yi bot scripti ile aynı klasörde çalıştırın.")
        return
    
    if not MODERN_UI:
        print("⚠️ ttkbootstrap bulunamadı. Basit tema kullanılıyor.")
        print("💡 Modern görünüm için: pip install ttkbootstrap")
    
    app = UltraModernBotManager()
    app.root.mainloop()

if __name__ == "__main__":
    main()