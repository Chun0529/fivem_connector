import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import webbrowser
import socket
import threading
import time
import requests
import json

class FiveMConnector:
    def __init__(self, root):
        self.root = root
        self.root.title("VirtualCityRP連接器")
        self.root.geometry("900x700")
        self.root.configure(bg='#1e1e1e')
        
        # 伺服器連接資訊
        self.server_ip = tk.StringVar(value="183.179.77.178")  # 預設伺服器地址
        self.server_port = tk.StringVar(value="30120")    # 預設FiveM端口
        self.is_connected = False
        self.server_status = "離線"
        
        # Discord 設定
        self.discord_webhook_url = ""  # 用戶可以設置自己的webhook
        self.discord_notifications = tk.BooleanVar(value=True)
        
        # 創建樣式
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TNotebook', background='#1e1e1e')
        self.style.configure('TNotebook.Tab', background='#2d2d2d', foreground='white')
        self.style.map('TNotebook.Tab', background=[('selected', '#0078d4')])
        
        self.create_widgets()
        
    def create_widgets(self):
        # 創建頂部標題和連接區域
        title_frame = tk.Frame(self.root, bg='#1e1e1e')
        title_frame.pack(fill='x', padx=10, pady=10)
        
        # 標題
        title_label = tk.Label(title_frame, text="VirtualCityRP", 
                              font=('Arial', 16, 'bold'), fg='#0078d4', bg='#1e1e1e')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text="DC : https://discord.gg/7JfxjJECqU", 
                                 font=('Arial', 10), fg='#cccccc', bg='#1e1e1e')
        subtitle_label.pack()
        
        # Discord 按鈕
        discord_button = tk.Button(title_frame, text="加入 Discord", command=self.join_discord,
                                 bg='#5865F2', fg='white', font=('Arial', 9))
        discord_button.pack(pady=5)
        
        # 伺服器連接輸入區域
        connection_frame = tk.Frame(self.root, bg='#2d2d2d', relief='raised', bd=1)
        connection_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(connection_frame, text="伺服器地址:", bg='#2d2d2d', fg='white').grid(row=0, column=0, padx=10, pady=10, sticky='w')
        
        ip_entry = tk.Entry(connection_frame, textvariable=self.server_ip, bg='#1e1e1e', fg='white', width=20)
        ip_entry.grid(row=0, column=1, padx=5, pady=10)
        
        tk.Label(connection_frame, text="端口:", bg='#2d2d2d', fg='white').grid(row=0, column=2, padx=(20,5), pady=10)
        
        port_entry = tk.Entry(connection_frame, textvariable=self.server_port, bg='#1e1e1e', fg='white', width=8)
        port_entry.grid(row=0, column=3, padx=5, pady=10)
        
        # 連接按鈕
        self.connect_btn = tk.Button(connection_frame, text="連接伺服器", command=self.connect_to_server,
                                   bg='#28a745', fg='white', font=('Arial', 10, 'bold'))
        self.connect_btn.grid(row=0, column=4, padx=20, pady=10)
        
        # 快速連接按鈕
        quick_connect_btn = tk.Button(connection_frame, text="快速連接", command=self.quick_connect,
                                    bg='#17a2b8', fg='white')
        quick_connect_btn.grid(row=0, column=5, padx=5, pady=10)
        
        # Discord Webhook 設置
        webhook_frame = tk.Frame(self.root, bg='#2d2d2d', relief='raised', bd=1)
        webhook_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(webhook_frame, text="Discord Webhook:", bg='#2d2d2d', fg='white').grid(row=0, column=0, padx=10, pady=5, sticky='w')
        
        self.webhook_entry = tk.Entry(webhook_frame, bg='#1e1e1e', fg='white', width=50)
        self.webhook_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Button(webhook_frame, text="測試", command=self.test_webhook,
                bg='#5865F2', fg='white').grid(row=0, column=2, padx=5, pady=5)
        
        # 創建選項卡
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 創建各個頁面
        self.create_server_status_tab()
        self.create_players_tab()
        self.create_rules_tab()
        self.create_sponsor_tab()
        self.create_team_tab()
        self.create_updates_tab()
        self.create_discord_tab()  # 新增 Discord 選項卡
        
        # 狀態欄
        self.status_bar = tk.Label(self.root, text="伺服器狀態: 離線 | 等待連接...", 
                                  relief='sunken', anchor='w', bg='#2d2d2d', fg='white')
        self.status_bar.pack(fill='x', side='bottom')
    
    def join_discord(self):
        """打開 Discord 邀請鏈接"""
        webbrowser.open("https://discord.gg/7JfxjJECqU")
    
    def send_discord_message(self, message):
        """發送 Discord 消息"""
        webhook_url = self.webhook_entry.get().strip()
        if not webhook_url:
            return False
        
        try:
            data = {
                "content": message,
                "username": "VirtualCityRP 連接器",
                "embeds": []
            }
            
            response = requests.post(webhook_url, json=data, timeout=10)
            return response.status_code == 204
        except Exception as e:
            print(f"Discord 消息發送失敗: {e}")
            return False
    
    def test_webhook(self):
        """測試 Discord Webhook"""
        webhook_url = self.webhook_entry.get().strip()
        if not webhook_url:
            messagebox.showwarning("警告", "請輸入 Discord Webhook URL！")
            return
        
        if self.send_discord_message("🔧 VirtualCityRP 連接器測試消息 - Webhook 設置成功！"):
            messagebox.showinfo("成功", "Discord Webhook 測試成功！")
        else:
            messagebox.showerror("錯誤", "Discord Webhook 測試失敗，請檢查 URL 是否正確！")
    
    def connect_to_server(self):
        """連接到FiveM伺服器"""
        ip = self.server_ip.get().strip()
        port = self.server_port.get().strip()
        
        if not ip:
            messagebox.showerror("錯誤", "請輸入伺服器IP地址或域名！")
            return
        
        # 更新連接狀態
        self.connect_btn.config(text="連接中...", bg='#ffc107', state='disabled')
        self.status_bar.config(text=f"正在連接伺服器 {ip}:{port}...")
        
        # 在新線程中執行連接檢查
        threading.Thread(target=self.check_server_connection, args=(ip, port), daemon=True).start()
    
    def quick_connect(self):
        """快速連接到預設伺服器"""
        self.server_ip.set("183.179.77.178")
        self.server_port.set("30120")
        self.connect_to_server()
    
    def check_server_connection(self, ip, port):
        """檢查伺服器連接狀態"""
        try:
            # 嘗試連接伺服器（這裏簡化處理，實際應該使用FiveM的查詢協議）
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((ip, int(port)))
            sock.close()
            
            # 更新UI需要在主線程中執行
            self.root.after(0, self.update_connection_status, result == 0, ip, port)
            
        except Exception as e:
            self.root.after(0, self.connection_failed, f"連接錯誤: {str(e)}")
    
    def update_connection_status(self, is_success, ip, port):
        """更新連接狀態"""
        if is_success:
            self.is_connected = True
            self.server_status = "在線"
            self.connect_btn.config(text="已連接", bg='#dc3545', state='normal')
            self.status_bar.config(text=f"✓ 已成功連接到伺服器 {ip}:{port} | 狀態: 在線")
            
            # 發送 Discord 通知
            if self.discord_notifications.get():
                self.send_discord_message(f"🎮 玩家已連接到 VirtualCityRP 伺服器！\nIP: {ip}:{port}")
            
            messagebox.showinfo("連接成功", f"已成功連接到伺服器!\n\nIP: {ip}\n端口: {port}")
        else:
            self.connection_failed("伺服器未響應或端口未開放")
    
    def connection_failed(self, error_msg):
        """連接失敗處理"""
        self.is_connected = False
        self.server_status = "離線"
        self.connect_btn.config(text="連接伺服器", bg='#28a745', state='normal')
        self.status_bar.config(text=f"✗ 連接失敗 | 狀態: 離線")
        messagebox.showerror("連接失敗", error_msg)
    
    def create_server_status_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="伺服器狀態")
        
        # 警告資訊
        warning_frame = tk.Frame(frame, bg='#ff6b6b', padx=10, pady=5)
        warning_frame.pack(fill='x', padx=10, pady=5)
        
        warning_label = tk.Label(warning_frame, text="歡迎來到 VirtualCityRP！請遵守伺服器規則。", 
                                font=('Arial', 12, 'bold'), bg='#ff6b6b', fg='white')
        warning_label.pack()
        
        # 伺服器資訊卡片
        info_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        info_frame.pack(fill='x', padx=10, pady=10)
        
        # 伺服器基本資訊
        server_info_text = """
伺服器名稱: VirtualCityRP伺服器
遊戲模式: 角色扮演 (Roleplay)
地圖: San Andreas
最大玩家: 64人
OneSync: 已啟用
反作弊: 已啟用
Discord: https://discord.gg/7JfxjJECqU
        """
        
        info_label = tk.Label(info_frame, text=server_info_text, font=('Arial', 10),
                             bg='#2d2d2d', fg='white', justify='left')
        info_label.pack(anchor='w', padx=10, pady=10)
        
        # 連接方式
        connect_frame = tk.LabelFrame(frame, text="開始遊戲", bg='#2d2d2d', fg='white', padx=10, pady=10)
        connect_frame.pack(fill='x', padx=10, pady=10)
        
        # Discord 通知選項
        discord_notify_check = tk.Checkbutton(connect_frame, text="啟用 Discord 通知", 
                                            variable=self.discord_notifications,
                                            bg='#2d2d2d', fg='white', selectcolor='#1e1e1e')
        discord_notify_check.pack(anchor='w')
        
        # Discord 加入按鈕
        discord_btn = tk.Button(connect_frame, text="加入 Discord 社群", 
                              command=self.join_discord, bg='#5865F2', fg='white')
        discord_btn.pack(anchor='w', pady=5)
        
        # 在線玩家資訊
        online_frame = tk.LabelFrame(frame, text="在線玩家", bg='#2d2d2d', fg='white', padx=10, pady=10)
        online_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(online_frame, text="0/64", font=('Arial', 14, 'bold'), 
                bg='#2d2d2d', fg='#0078d4').pack()
        
        # 伺服器公告
        news_frame = tk.LabelFrame(frame, text="伺服器公告", bg='#2d2d2d', fg='white', padx=10, pady=10)
        news_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        news_text = tk.Text(news_frame, height=8, bg='#1e1e1e', fg='white', wrap='word')
        news_text.pack(fill='both', expand=True)
        
        news_content = """[最新] VirtualCityRP 正式開服！
歡迎來到我們的角色扮演伺服器！

[重要] Discord 社群
加入我們的 Discord 獲取最新資訊和支援：
https://discord.gg/7JfxjJECqU

[活動] 開服慶典活動
新玩家可獲得啟動資金和歡迎禮包！"""
        
        news_text.insert('1.0', news_content)
        news_text.config(state='disabled')
        
    def create_discord_tab(self):
        """創建 Discord 設置選項卡"""
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="Discord 設置")
        
        # Discord 介紹
        intro_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        intro_frame.pack(fill='x', padx=10, pady=10)
        
        intro_text = """
VirtualCityRP Discord 社群

歡迎加入我們的 Discord 社群！
在這裡你可以：
• 與其他玩家交流
• 獲取伺服器最新消息
• 報告問題和建議
• 參與社群活動
• 查看遊戲指南和教學
        """
        
        intro_label = tk.Label(intro_frame, text=intro_text, font=('Arial', 10),
                             bg='#2d2d2d', fg='white', justify='left')
        intro_label.pack(anchor='w', padx=10, pady=10)
        
        # 加入 Discord 按鈕
        join_btn = tk.Button(intro_frame, text="立即加入 Discord", 
                           command=self.join_discord, bg='#5865F2', fg='white',
                           font=('Arial', 12, 'bold'))
        join_btn.pack(pady=10)
        
        # Webhook 設置
        webhook_frame = tk.LabelFrame(frame, text="Discord Webhook 設置", 
                                    bg='#2d2d2d', fg='white', padx=10, pady=10)
        webhook_frame.pack(fill='x', padx=10, pady=10)
        
        webhook_help = """
Webhook 可用於接收連接通知：
1. 在 Discord 頻道設置中創建 Webhook
2. 複製 Webhook URL 到下方
3. 測試連接後啟用通知功能
        """
        
        help_label = tk.Label(webhook_frame, text=webhook_help, font=('Arial', 9),
                            bg='#2d2d2d', fg='#cccccc', justify='left')
        help_label.pack(anchor='w', pady=5)
        
        # 通知設置
        notify_frame = tk.Frame(webhook_frame, bg='#2d2d2d')
        notify_frame.pack(fill='x', pady=10)
        
        tk.Checkbutton(notify_frame, text="啟用 Discord 連接通知", 
                     variable=self.discord_notifications,
                     bg='#2d2d2d', fg='white', selectcolor='#1e1e1e').pack(anchor='w')
        
    def create_players_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="玩家列表")
        
        # 搜索框
        search_frame = tk.Frame(frame, bg='#1e1e1e')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="搜索玩家:", bg='#1e1e1e', fg='white').pack(side='left')
        search_entry = tk.Entry(search_frame, bg='#2d2d2d', fg='white', width=30)
        search_entry.pack(side='left', padx=5)
        
        # 刷新按鈕
        refresh_btn = tk.Button(search_frame, text="刷新列表", command=self.refresh_player_list,
                              bg='#17a2b8', fg='white')
        refresh_btn.pack(side='left', padx=10)
        
        # Discord 通知按鈕
        discord_btn = tk.Button(search_frame, text="Discord 在線通知", 
                              command=self.send_online_notification,
                              bg='#5865F2', fg='white')
        discord_btn.pack(side='left', padx=10)
        
        # 連接狀態
        status_frame = tk.Frame(frame, bg='#1e1e1e')
        status_frame.pack(fill='x', padx=10, pady=5)
        
        self.online_count_label = tk.Label(status_frame, text="在線玩家: 0", bg='#1e1e1e', fg='white')
        self.online_count_label.pack(side='left')
        
        self.ping_label = tk.Label(status_frame, text="平均延遲: 0ms", bg='#1e1e1e', fg='white')
        self.ping_label.pack(side='left', padx=20)
        
        self.network_label = tk.Label(status_frame, text="網絡狀態: 未知", bg='#1e1e1e', fg='white')
        self.network_label.pack(side='left')
        
        # 玩家列表
        columns = ('ID', '玩家名稱', '狀態', '延遲')
        self.player_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.player_tree.heading(col, text=col)
            if col == 'ID':
                self.player_tree.column(col, width=50)
            elif col == '玩家名稱':
                self.player_tree.column(col, width=150)
            else:
                self.player_tree.column(col, width=100)
        
        self.player_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 添加空數據
        self.player_tree.insert('', 'end', values=('暫無', '在線玩家', '離線', ''))
        
        # 分頁控件
        page_frame = tk.Frame(frame, bg='#1e1e1e')
        page_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(page_frame, text="< 上一頁", bg='#2d2d2d', fg='white').pack(side='left')
        tk.Label(page_frame, text="1", bg='#1e1e1e', fg='white').pack(side='left', padx=10)
        tk.Button(page_frame, text="下一頁 >", bg='#2d2d2d', fg='white').pack(side='left')
        
    def send_online_notification(self):
        """發送在線玩家通知到 Discord"""
        if not self.is_connected:
            messagebox.showwarning("警告", "請先連接到伺服器！")
            return
        
        if self.send_discord_message("👥 目前伺服器在線玩家資訊已更新！"):
            messagebox.showinfo("成功", "Discord 通知發送成功！")
        else:
            messagebox.showwarning("警告", "請先設置 Discord Webhook！")
        
    def refresh_player_list(self):
        """刷新玩家列表"""
        if not self.is_connected:
            messagebox.showwarning("警告", "請先連接到伺服器！")
            return
        
        # 清空現有列表
        for item in self.player_tree.get_children():
            self.player_tree.delete(item)
        
        # 模擬獲取玩家數據（實際應該從伺服器API獲取）
        # 這裏只是演示，添加一些示例數據
        example_players = [
            ('1', '月光', '在線', '25ms'),
            ('2', '戀曲', '在線', '32ms'),
            ('3', '劉華強', '遊戲中', '45ms')
        ]
        
        for player in example_players:
            self.player_tree.insert('', 'end', values=player)
        
        self.online_count_label.config(text=f"在線玩家: {len(example_players)}")
        self.ping_label.config(text="平均延遲: 34ms")
        self.network_label.config(text="網絡狀態: 良好")
        
    def create_rules_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="遊戲規則")
        
        # 重要提示
        tip_frame = tk.Frame(frame, bg='#ffa500', padx=10, pady=5)
        tip_frame.pack(fill='x', padx=10, pady=5)
        
        tip_text = "所有玩家必須遵守伺服器規則。違規行為將受到相應處罰，嚴重者將被永久封禁。加入遊戲即表示您已同意並接受這些規則。"
        tk.Label(tip_frame, text=tip_text, wraplength=800, justify='left',
                bg='#ffa500', fg='black', font=('Arial', 10)).pack()
        
        # 規則內容
        rules_text = tk.Text(frame, bg='#1e1e1e', fg='white', wrap='word', padx=10, pady=10)
        rules_text.pack(fill='both', expand=True)
        
        rules_content = """
公平遊戲規則 (2條規則)
1. 禁止利用遊戲BUG獲利（刷錢、複製物品等）
2. 嚴禁使用任何外掛、修改或刪除本卡。

行為規則 (1條規則)
1. 嚴禁無任何理由地攻擊或殺害其他玩家。

行為規則 (2條規則)
1. 像真實生活一樣珍惜角色生命，不進行無謂的冒險或自殺式行為。
2. 禁止故意用車撞人（有合理追車RP除外）。

安全區域規則 (1條規則)
1. 絕對安全區：在市政廳、醫院、警察局等指定區域，禁止任何犯罪和暴力行為。

交流規則 (2條規則)
1. 禁止垃圾信息，禁止刷屏、廣告、人身攻擊或歧視性言論。

角色扮演規則 (4條規則)
1. 角色死亡後，必須遭受關於此次死亡的所有記憶，不得報復。

Discord 規則 (2條規則)
1. 請在 Discord 中使用適當的頻道進行交流
2. 尊重其他成員，禁止騷擾或仇恨言論
"""
        rules_text.insert('1.0', rules_content)
        rules_text.config(state='disabled')
        
    def create_sponsor_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="贊助商城")
        
        # 創建贊助類型的子選項卡
        sponsor_notebook = ttk.Notebook(frame)
        sponsor_notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 車輛贊助
        vehicle_frame = self.create_vehicle_sponsor()
        sponsor_notebook.add(vehicle_frame, text="車輛贊助")
        
        # 武器贊助
        weapon_frame = self.create_weapon_sponsor()
        sponsor_notebook.add(weapon_frame, text="武器贊助")
        
        # 道具贊助
        item_frame = self.create_item_sponsor()
        sponsor_notebook.add(item_frame, text="道具贊助")
        
        # 產業贊助
        business_frame = self.create_business_sponsor()
        sponsor_notebook.add(business_frame, text="產業贊助")
        
    def create_vehicle_sponsor(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        
        vehicles = [
            ("奧迪雙鑽", "我的夥伴！", "¥200.00", "¥999.00"),
            ("19款 寶馬M5", "MS病毒 M5~", "¥999.00", "¥999.00"),
            ("18款 邁巴赫5650", "這尼瑪也太帥了", "¥999.00", "¥999.00"),
            ("18款 奧迪RS7", "", "¥999.00", "¥999.00"),
            ("17款 寶馬M7601", "", "¥999.00", "¥999.00"),
            ("15款 大眾帕薩特", "", "¥999.00", "¥999.00")
        ]
        
        for i, (name, desc, price, orig_price) in enumerate(vehicles):
            item_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
            item_frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(item_frame, text=name, font=('Arial', 12, 'bold'), 
                    bg='#2d2d2d', fg='white').pack(anchor='w', padx=10, pady=(10,0))
            
            if desc:
                tk.Label(item_frame, text=desc, bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10)
            
            price_frame = tk.Frame(item_frame, bg='#2d2d2d')
            price_frame.pack(fill='x', padx=10, pady=10)
            
            tk.Label(price_frame, text=price, font=('Arial', 11, 'bold'), 
                    bg='#2d2d2d', fg='#ff6b6b').pack(side='left')
            
            if price != orig_price:
                tk.Label(price_frame, text=orig_price, font=('Arial', 9), 
                        bg='#2d2d2d', fg='#999999', strikethrough=True).pack(side='left', padx=5)
            
            tk.Button(price_frame, text="購買", bg='#0078d4', fg='white').pack(side='right')
        
        return frame
        
    def create_weapon_sponsor(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        
        weapons = [
            ("NEWX.xxv炫彩武器", "我們閃耀你們的狗眼", "¥99.00", "¥999.00"),
            ("噴子", "不是哥們 就你叫劉華強啊！", "¥99.00", "¥999.00"),
            ("74sup", "我也不知道這叫啥捏！", "¥99.00", "¥999.00")
        ]
        
        for name, desc, price, orig_price in weapons:
            item_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
            item_frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(item_frame, text=name, font=('Arial', 12, 'bold'), 
                    bg='#2d2d2d', fg='white').pack(anchor='w', padx=10, pady=(10,0))
            
            tk.Label(item_frame, text=desc, bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10)
            
            price_frame = tk.Frame(item_frame, bg='#2d2d2d')
            price_frame.pack(fill='x', padx=10, pady=10)
            
            tk.Label(price_frame, text=price, font=('Arial', 11, 'bold'), 
                    bg='#2d2d2d', fg='#ff6b6b').pack(side='left')
            
            tk.Label(price_frame, text=orig_price, font=('Arial', 9), 
                    bg='#2d2d2d', fg='#999999', strikethrough=True).pack(side='left', padx=5)
            
            tk.Button(price_frame, text="購買", bg='#0078d4', fg='white').pack(side='right')
        
        return frame
        
    def create_item_sponsor(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        
        items = [
            ("月光的pang", "沒錢吃飯了，行行好吧", "¥99.00", "¥99.00"),
            ("無故望遠鏡", "偷看美女洗澡一瓶", "¥99.00", "¥99.00")
        ]
        
        for name, desc, price, orig_price in items:
            item_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
            item_frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(item_frame, text=name, font=('Arial', 12, 'bold'), 
                    bg='#2d2d2d', fg='white').pack(anchor='w', padx=10, pady=(10,0))
            
            tk.Label(item_frame, text=desc, bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10)
            
            price_frame = tk.Frame(item_frame, bg='#2d2d2d')
            price_frame.pack(fill='x', padx=10, pady=10)
            
            tk.Label(price_frame, text=price, font=('Arial', 11, 'bold'), 
                    bg='#2d2d2d', fg='#ff6b6b').pack(side='left')
            
            if price != orig_price:
                tk.Label(price_frame, text=orig_price, font=('Arial', 9), 
                        bg='#2d2d2d', fg='#999999', strikethrough=True).pack(side='left', padx=5)
            
            tk.Button(price_frame, text="購買", bg='#0078d4', fg='white').pack(side='right')
        
        return frame
        
    def create_business_sponsor(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        
        item_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        item_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(item_frame, text="途虎汽車", font=('Arial', 14, 'bold'), 
                bg='#2d2d2d', fg='white').pack(anchor='w', padx=10, pady=(10,0))
        
        tk.Label(item_frame, text="整個途虎都是你的哥們！", bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10)
        
        price_frame = tk.Frame(item_frame, bg='#2d2d2d')
        price_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(price_frame, text="¥9999.00", font=('Arial', 12, 'bold'), 
                bg='#2d2d2d', fg='#ff6b6b').pack(side='left')
        
        tk.Label(price_frame, text="¥9999.00", font=('Arial', 10), 
                bg='#2d2d2d', fg='#999999').pack(side='left', padx=5)
        
        tk.Button(price_frame, text="購買", bg='#0078d4', fg='white').pack(side='right')
        
        return frame
        
    def create_team_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="團隊成員")
        
        # 月光
        moon_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        moon_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(moon_frame, text="月光", font=('Arial', 14, 'bold'), 
                bg='#2d2d2d', fg='#0078d4').pack(anchor='w', padx=10, pady=(10,0))
        
        tk.Label(moon_frame, text="管理員", font=('Arial', 11), 
                bg='#2d2d2d', fg='#ff6b6b').pack(anchor='w', padx=10)
        
        tk.Label(moon_frame, text="簡簡單單一個帥字，卻貫穿了我平凡的一生", 
                bg='#2d2d2d', fg='white', wraplength=800, justify='left').pack(anchor='w', padx=10, pady=5)
        
        tk.Label(moon_frame, text="Discord: moonlight", bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10, pady=(0,10))
        
        # 戀曲
        love_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        love_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(love_frame, text="戀曲", font=('Arial', 14, 'bold'), 
                bg='#2d2d2d', fg='#0078d4').pack(anchor='w', padx=10, pady=(10,0))
        
        tk.Label(love_frame, text="管理員", font=('Arial', 11), 
                bg='#2d2d2d', fg='#ff6b6b').pack(anchor='w', padx=10)
        
        tk.Label(love_frame, text="戀曲最愛吃月光的雞雞~", 
                bg='#2d2d2d', fg='white').pack(anchor='w', padx=10, pady=5)
        
        tk.Label(love_frame, text="Discord: love_song", bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10, pady=(0,10))
        
    def create_updates_tab(self):
        frame = tk.Frame(self.notebook, bg='#1e1e1e')
        self.notebook.add(frame, text="更新日誌")
        
        update_frame = tk.Frame(frame, bg='#2d2d2d', relief='raised', bd=1)
        update_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(update_frame, text="開服大更新", font=('Arial', 14, 'bold'), 
                bg='#2d2d2d', fg='#0078d4').pack(anchor='w', padx=10, pady=(10,0))
        
        tk.Label(update_frame, text="修改優化 1.0.0", font=('Arial', 11), 
                bg='#2d2d2d', fg='#ff6b6b').pack(anchor='w', padx=10)
        
        tk.Label(update_frame, text="2025/10/10", bg='#2d2d2d', fg='#cccccc').pack(anchor='w', padx=10)
        
        update_text = tk.Text(update_frame, height=10, bg='#1e1e1e', fg='white', wrap='word')
        update_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        update_content = """增加了更多的通用用來概念
修復了玩家不充錢也能玩的BUG
修復充值系統每次最小只能充9999的BUG

新增功能：
• Discord 整合通知系統
• 改進的伺服器連接檢測
• 玩家列表刷新功能
• Webhook 設置界面"""
        
        update_text.insert('1.0', update_content)
        update_text.config(state='disabled')

def main():
    root = tk.Tk()
    app = FiveMConnector(root)
    root.mainloop()

if __name__ == "__main__":
    main()