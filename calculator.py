import tkinter as tk
from tkinter import ttk
import requests
import pygame
import os
import json
import math

class SoundCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("带音效的计算器")
        self.root.geometry("400x600")
        self.root.configure(bg="#2c3e50")
        
        # 配置文件路径
        self.config_file = "calculator_config.json"
        
        # 加载配置
        self.config = self.load_config()
        
        # 初始化pygame音频
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # 音量和静音状态
        self.saved_volume = self.config.get('volume', 70)  # 记忆的音量
        self.is_muted = self.config.get('is_muted', False)  # 记忆的静音状态
        
        # 音效文件路径字典
        self.sound_files = {
            # 数字按键音效
            '0': 'sounds/number_0.wav',
            '1': 'sounds/number_1.wav',
            '2': 'sounds/number_2.wav',
            '3': 'sounds/number_3.wav',
            '4': 'sounds/number_4.wav',
            '5': 'sounds/number_5.wav',
            '6': 'sounds/number_6.wav',
            '7': 'sounds/number_7.wav',
            '8': 'sounds/number_8.wav',
            '9': 'sounds/number_9.wav',
            
            # 运算符音效
            '+': 'sounds/operator_plus.wav',
            '-': 'sounds/operator_minus.wav',
            '×': 'sounds/operator_multiply.wav',
            '÷': 'sounds/operator_divide.wav',
            '=': 'sounds/operator_equals.wav',
            
            # 功能键音效
            'C': 'sounds/function_clear.wav',
            '.': 'sounds/function_dot.wav',
            '±': 'sounds/function_sign.wav',
            '%': 'sounds/function_percent.wav',
            'sin': 'sounds/function_sin.wav',
            'cos': 'sounds/function_cos.wav',
            'tan': 'sounds/function_tan.wav',
            'DEG': 'sounds/function_mode.wav',
            'RAD': 'sounds/function_mode.wav',
            
            # 默认音效（如果特定音效不存在）
            'default': 'sounds/default_click.wav'
        }
        
        # 预加载所有音效
        self.sounds = {}
        self.load_sounds()
        
        # 计算相关变量
        self.current = "0"
        self.previous = ""
        self.operator = ""
        self.should_reset = False
        self.angle_mode = "DEG"  # 角度模式：DEG(度) 或 RAD(弧度)
        
        # 创建主程序
        self.setup_calculator()
        
        # 应用保存的音量设置
        self.apply_saved_volume()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    print(f"已加载配置: {config}")
                    return config
            else:
                print("配置文件不存在，使用默认配置")
                return {}
        except Exception as e:
            print(f"加载配置失败: {e}")
            return {}
    
    def save_config(self):
        """保存配置到文件"""
        try:
            config = {
                'volume': self.saved_volume,
                'is_muted': self.is_muted
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
                print(f"已保存配置: {config}")
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def load_sounds(self):
        """预加载所有音效文件"""
        for key, file_path in self.sound_files.items():
            try:
                if os.path.exists(file_path):
                    self.sounds[key] = pygame.mixer.Sound(file_path)
                    print(f"已加载音效: {key} -> {file_path}")
                else:
                    print(f"音效文件不存在: {file_path}")
            except Exception as e:
                print(f"加载音效失败 {key}: {e}")
    
    def play_sound(self, key):
        """播放指定按键的音效"""
        try:
            if key in self.sounds:
                self.sounds[key].play()
            elif 'default' in self.sounds:
                self.sounds['default'].play()
            else:
                # 如果没有音效文件，可以使用系统提示音
                self.root.bell()
        except Exception as e:
            print(f"播放音效失败: {e}")
    
    def setup_calculator(self):
        # 创建笔记本选项卡
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 创建计算器选项卡
        self.calc_frame = tk.Frame(self.notebook, bg="#34495e")
        self.notebook.add(self.calc_frame, text="计算器")
        
        # 创建汇率转换选项卡
        self.currency_frame = tk.Frame(self.notebook, bg="#34495e")
        self.notebook.add(self.currency_frame, text="汇率转换")
        
        # 设置计算器界面
        self.setup_calculator_tab()
        
        # 设置汇率转换界面
        self.setup_currency_converter()
    
    def create_button(self, row, col, text, bg_color, fg_color, button_config):
        """创建按钮的辅助方法，确保一致性"""
        btn = tk.Button(
            self.calc_frame,
            text=text,
            command=lambda t=text: self.button_click_with_sound(t),
            bg=bg_color,
            fg=fg_color,
            activebackground="#34495e",
            activeforeground="white",
            **button_config
        )
        btn.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)
        return btn
        
    def setup_calculator_tab(self):
        # 创建显示屏
        self.display = tk.Entry(
            self.calc_frame, 
            font=("Arial", 20), 
            justify="right",
            bg="#ecf0f1",
            fg="#2c3e50",
            bd=0,
            relief="flat"
        )
        self.display.grid(row=0, column=0, columnspan=5, padx=10, pady=10, sticky="ew", ipady=10)
        self.display.insert(0, "0")
        
        # 角度模式切换按钮
        self.mode_btn = tk.Button(
            self.calc_frame,
            text="DEG",
            command=self.toggle_angle_mode,
            font=("Arial", 10, "bold"),
            bg="#9b59b6",
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2"
        )
        self.mode_btn.grid(row=0, column=4, padx=5, pady=5, sticky="ne")
        
        # 按钮配置 - 增加按钮大小并确保足够空间
        button_config = {
            'font': ("Arial", 12, "bold"),
            'bd': 0,
            'relief': "flat",
            'cursor': "hand2",
            'width': 5,  # 增加按钮宽度
            'height': 2  # 增加按钮高度
        }
        
        # 创建科学计算器布局 - 重新设计为6行5列，避免复杂的rowspan和columnspan
        # 第一行：科学函数
        self.create_button(1, 0, 'sin', "#9b59b6", "white", button_config)
        self.create_button(1, 1, 'cos', "#9b59b6", "white", button_config)
        self.create_button(1, 2, 'tan', "#9b59b6", "white", button_config)
        self.create_button(1, 3, '(', "#9b59b6", "white", button_config)
        self.create_button(1, 4, ')', "#9b59b6", "white", button_config)
        
        # 第二行：功能键和运算符
        self.create_button(2, 0, 'C', "#95a5a6", "white", button_config)
        self.create_button(2, 1, '±', "#95a5a6", "white", button_config)
        self.create_button(2, 2, '%', "#95a5a6", "white", button_config)
        self.create_button(2, 3, '÷', "#e74c3c", "white", button_config)
        self.create_button(2, 4, '√', "#9b59b6", "white", button_config)
        
        # 第三行：数字和运算符
        self.create_button(3, 0, '7', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(3, 1, '8', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(3, 2, '9', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(3, 3, '×', "#e74c3c", "white", button_config)
        self.create_button(3, 4, 'x²', "#9b59b6", "white", button_config)
        
        # 第四行：数字和运算符
        self.create_button(4, 0, '4', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(4, 1, '5', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(4, 2, '6', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(4, 3, '-', "#e74c3c", "white", button_config)
        self.create_button(4, 4, '1/x', "#9b59b6", "white", button_config)
        
        # 第五行：数字和运算符
        self.create_button(5, 0, '1', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(5, 1, '2', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(5, 2, '3', "#bdc3c7", "#2c3e50", button_config)
        self.create_button(5, 3, '+', "#e74c3c", "white", button_config)
        self.create_button(5, 4, 'π', "#9b59b6", "white", button_config)
        
        # 第六行：数字、小数点、等号和科学常数
        # 0按钮占两列，但不与其他按钮重叠
        btn_0 = tk.Button(
            self.calc_frame,
            text='0',
            command=lambda t='0': self.button_click_with_sound(t),
            bg="#bdc3c7",
            fg="#2c3e50",
            activebackground="#34495e",
            activeforeground="white",
            **button_config
        )
        btn_0.grid(row=6, column=0, columnspan=2, sticky="nsew", padx=4, pady=4)
        
        # 小数点按钮 - 确保与0按钮不重叠
        self.create_button(6, 2, '.', "#bdc3c7", "#2c3e50", button_config)
        
        # 等号按钮 - 单独一行一列，不跨越多行
        self.create_button(6, 3, '=', "#e74c3c", "white", button_config)
        
        # e常数按钮
        self.create_button(6, 4, 'e', "#9b59b6", "white", button_config)
        
        # 配置网格权重
        for i in range(8):
            self.calc_frame.grid_rowconfigure(i, weight=1)
        for j in range(5):
            self.calc_frame.grid_columnconfigure(j, weight=1)
        
        # 添加音量控制到计算器选项卡
        self.add_volume_control()
        
        # 绑定键盘事件
        self.bind_keyboard_events()
    
    def setup_currency_converter(self):
        # 标题
        title = tk.Label(
            self.currency_frame, 
            text="汇率转换器", 
            font=("Arial", 16, "bold"),
            bg="#34495e",
            fg="white"
        )
        title.pack(pady=10)
        
        # 金额输入
        amount_frame = tk.Frame(self.currency_frame, bg="#34495e")
        amount_frame.pack(pady=10)
        
        tk.Label(amount_frame, text="金额:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.amount_entry = tk.Entry(amount_frame, font=("Arial", 12), width=15)
        self.amount_entry.pack(side=tk.LEFT, padx=5)
        
        # 源货币选择
        from_frame = tk.Frame(self.currency_frame, bg="#34495e")
        from_frame.pack(pady=10)
        
        tk.Label(from_frame, text="从:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.from_currency = ttk.Combobox(
            from_frame, 
            values=[
                "USD - 美元", "EUR - 欧元", "CNY - 人民币", "JPY - 日元", 
                "GBP - 英镑", "AUD - 澳元", "CAD - 加元", "CHF - 瑞士法郎"
            ],
            font=("Arial", 10),
            width=18
        )
        self.from_currency.pack(side=tk.LEFT, padx=5)
        self.from_currency.set("USD - 美元")
        
        # 目标货币选择
        to_frame = tk.Frame(self.currency_frame, bg="#34495e")
        to_frame.pack(pady=10)
        
        tk.Label(to_frame, text="到:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.to_currency = ttk.Combobox(
            to_frame,
            values=[
                "USD - 美元", "EUR - 欧元", "CNY - 人民币", "JPY - 日元", 
                "GBP - 英镑", "AUD - 澳元", "CAD - 加元", "CHF - 瑞士法郎"
            ],
            font=("Arial", 10),
            width=18
        )
        self.to_currency.pack(side=tk.LEFT, padx=5)
        self.to_currency.set("CNY - 人民币")
        
        # 转换按钮
        convert_btn = tk.Button(
            self.currency_frame,
            text="转换",
            command=self.convert_currency,
            font=("Arial", 12, "bold"),
            bg="#27ae60",
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2"
        )
        convert_btn.pack(pady=20, ipady=10, ipadx=20)
        
        # 结果显示
        self.result_label = tk.Label(
            self.currency_frame,
            text="输入金额并选择货币进行转换",
            font=("Arial", 14),
            bg="#34495e",
            fg="#ecf0f1",
            wraplength=300
        )
        self.result_label.pack(pady=20)
        
        # 汇率信息显示
        self.rate_label = tk.Label(
            self.currency_frame,
            text="",
            font=("Arial", 10),
            bg="#34495e",
            fg="#bdc3c7"
        )
        self.rate_label.pack(pady=5)
    
    def convert_currency(self):
        try:
            amount = float(self.amount_entry.get())
            # 从选择的文本中提取货币代码
            from_curr = self.from_currency.get().split(" - ")[0]
            to_curr = self.to_currency.get().split(" - ")[0]
            
            if from_curr == to_curr:
                self.result_label.config(text=f"{amount} {from_curr}")
                self.rate_label.config(text="")
                return
            
            # 获取汇率数据
            self.result_label.config(text="正在获取汇率数据...")
            self.root.update()
            
            # 使用免费的汇率API
            url = f"https://api.exchangerate-api.com/v4/latest/{from_curr}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if to_curr in data['rates']:
                    rate = data['rates'][to_curr]
                    result = amount * rate
                    
                    # 获取货币中文名
                    from_name = self.from_currency.get()
                    to_name = self.to_currency.get()
                    
                    self.result_label.config(
                        text=f"{amount} {from_name} = {result:.2f} {to_name}"
                    )
                    self.rate_label.config(
                        text=f"汇率: 1 {from_name} = {rate:.4f} {to_name}"
                    )
                    
                    # 语音播报结果
                    if self.voice_enabled:
                        self.speak_result(str(round(result, 2)))
                else:
                    self.result_label.config(text="不支持的货币类型")
                    self.rate_label.config(text="")
            else:
                self.result_label.config(text="网络连接失败，请检查网络")
                self.rate_label.config(text="")
                
        except ValueError:
            self.result_label.config(text="请输入有效的数字")
            self.rate_label.config(text="")
        except requests.RequestException:
            self.result_label.config(text="网络连接超时，请稍后重试")
            self.rate_label.config(text="")
        except Exception as e:
            self.result_label.config(text="转换失败，请稍后重试")
            self.rate_label.config(text="")
    
    def setup_unit_converter(self):
        """设置单位换算界面"""
        # 标题
        title = tk.Label(
            self.unit_frame, 
            text="单位换算", 
            font=("Arial", 16, "bold"),
            bg="#34495e",
            fg="white"
        )
        title.pack(pady=10)
        
        # 换算类型选择
        type_frame = tk.Frame(self.unit_frame, bg="#34495e")
        type_frame.pack(pady=10)
        
        tk.Label(type_frame, text="换算类型:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.unit_type = ttk.Combobox(
            type_frame,
            values=[
                "长度", "重量", "面积", "体积", 
                "温度", "速度", "时间", "数据存储"
            ],
            font=("Arial", 10),
            width=12
        )
        self.unit_type.pack(side=tk.LEFT, padx=5)
        self.unit_type.set("长度")
        self.unit_type.bind("<<ComboboxSelected>>", self.on_unit_type_change)
        
        # 数值输入
        amount_frame = tk.Frame(self.unit_frame, bg="#34495e")
        amount_frame.pack(pady=10)
        
        tk.Label(amount_frame, text="数值:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.unit_amount_entry = tk.Entry(amount_frame, font=("Arial", 12), width=15)
        self.unit_amount_entry.pack(side=tk.LEFT, padx=5)
        
        # 源单位选择
        from_frame = tk.Frame(self.unit_frame, bg="#34495e")
        from_frame.pack(pady=10)
        
        tk.Label(from_frame, text="从:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.from_unit = ttk.Combobox(
            from_frame,
            font=("Arial", 10),
            width=15
        )
        self.from_unit.pack(side=tk.LEFT, padx=5)
        
        # 目标单位选择
        to_frame = tk.Frame(self.unit_frame, bg="#34495e")
        to_frame.pack(pady=10)
        
        tk.Label(to_frame, text="到:", font=("Arial", 12), bg="#34495e", fg="white").pack(side=tk.LEFT)
        self.to_unit = ttk.Combobox(
            to_frame,
            font=("Arial", 10),
            width=15
        )
        self.to_unit.pack(side=tk.LEFT, padx=5)
        
        # 转换按钮
        convert_btn = tk.Button(
            self.unit_frame,
            text="转换",
            command=self.convert_unit,
            font=("Arial", 12, "bold"),
            bg="#27ae60",
            fg="white",
            bd=0,
            relief="flat",
            cursor="hand2"
        )
        convert_btn.pack(pady=20, ipady=10, ipadx=20)
        
        # 结果显示
        self.unit_result_label = tk.Label(
            self.unit_frame,
            text="输入数值并选择单位进行转换",
            font=("Arial", 14),
            bg="#34495e",
            fg="#ecf0f1",
            wraplength=300
        )
        self.unit_result_label.pack(pady=20)
        
        # 初始化单位选项
        self.update_unit_options()
    
    def on_unit_type_change(self, event=None):
        """当换算类型改变时更新单位选项"""
        self.update_unit_options()
    
    def update_unit_options(self):
        """根据换算类型更新单位选项"""
        unit_type = self.unit_type.get()
        
        # 定义不同类型的单位
        units = {
            "长度": ["毫米", "厘米", "米", "千米", "英寸", "英尺", "码", "英里"],
            "重量": ["克", "千克", "吨", "盎司", "磅"],
            "面积": ["平方毫米", "平方厘米", "平方米", "平方千米", "公顷", "平方英寸", "平方英尺", "平方码", "英亩", "平方英里"],
            "体积": ["毫升", "升", "立方米", "立方厘米", "立方英寸", "加仑(美)", "加仑(英)", "品脱(美)", "品脱(英)"],
            "温度": ["摄氏度", "华氏度", "开尔文"],
            "速度": ["米/秒", "千米/小时", "英里/小时", "节"],
            "时间": ["毫秒", "秒", "分钟", "小时", "天", "周", "月", "年"],
            "数据存储": ["字节(B)", "千字节(KB)", "兆字节(MB)", "吉字节(GB)", "太字节(TB)"]
        }
        
        if unit_type in units:
            self.from_unit['values'] = units[unit_type]
            self.to_unit['values'] = units[unit_type]
            # 设置默认单位
            if units[unit_type]:
                self.from_unit.set(units[unit_type][0])
                if len(units[unit_type]) > 1:
                    self.to_unit.set(units[unit_type][1])
                else:
                    self.to_unit.set(units[unit_type][0])
    
    def convert_unit(self):
        """执行单位换算"""
        try:
            amount = float(self.unit_amount_entry.get())
            unit_type = self.unit_type.get()
            from_unit = self.from_unit.get()
            to_unit = self.to_unit.get()
            
            if from_unit == to_unit:
                self.unit_result_label.config(text=f"{amount} {from_unit}")
                return
            
            # 转换逻辑
            result = self.perform_conversion(amount, unit_type, from_unit, to_unit)
            
            # 显示结果
            self.unit_result_label.config(
                text=f"{amount} {from_unit} = {result:.6f} {to_unit}"
            )
            
            # 语音播报结果
            if self.voice_enabled:
                self.speak_result(str(round(result, 6)))
                
        except ValueError:
            self.unit_result_label.config(text="请输入有效的数字")
        except Exception as e:
            self.unit_result_label.config(text="转换失败，请稍后重试")
    
    def perform_conversion(self, amount, unit_type, from_unit, to_unit):
        """执行具体的单位换算"""
        # 长度转换（以米为中间单位）
        if unit_type == "长度":
            # 转换为米
            to_meter = {
                "毫米": 0.001,
                "厘米": 0.01,
                "米": 1.0,
                "千米": 1000.0,
                "英寸": 0.0254,
                "英尺": 0.3048,
                "码": 0.9144,
                "英里": 1609.344
            }
            # 从米转换
            from_meter = {
                "毫米": 1000.0,
                "厘米": 100.0,
                "米": 1.0,
                "千米": 0.001,
                "英寸": 39.3701,
                "英尺": 3.28084,
                "码": 1.09361,
                "英里": 0.000621371
            }
            return amount * to_meter[from_unit] * from_meter[to_unit]
        
        # 重量转换（以克为中间单位）
        elif unit_type == "重量":
            # 转换为克
            to_gram = {
                "克": 1.0,
                "千克": 1000.0,
                "吨": 1000000.0,
                "盎司": 28.3495,
                "磅": 453.592
            }
            # 从克转换
            from_gram = {
                "克": 1.0,
                "千克": 0.001,
                "吨": 0.000001,
                "盎司": 0.035274,
                "磅": 0.00220462
            }
            return amount * to_gram[from_unit] * from_gram[to_unit]
        
        # 温度转换
        elif unit_type == "温度":
            if from_unit == "摄氏度" and to_unit == "华氏度":
                return (amount * 9/5) + 32
            elif from_unit == "摄氏度" and to_unit == "开尔文":
                return amount + 273.15
            elif from_unit == "华氏度" and to_unit == "摄氏度":
                return (amount - 32) * 5/9
            elif from_unit == "华氏度" and to_unit == "开尔文":
                return (amount - 32) * 5/9 + 273.15
            elif from_unit == "开尔文" and to_unit == "摄氏度":
                return amount - 273.15
            elif from_unit == "开尔文" and to_unit == "华氏度":
                return (amount - 273.15) * 9/5 + 32
        
        # 数据存储转换（以字节为中间单位）
        elif unit_type == "数据存储":
            # 转换为字节
            to_byte = {
                "字节(B)": 1.0,
                "千字节(KB)": 1024.0,
                "兆字节(MB)": 1024.0 * 1024.0,
                "吉字节(GB)": 1024.0 * 1024.0 * 1024.0,
                "太字节(TB)": 1024.0 * 1024.0 * 1024.0 * 1024.0
            }
            # 从字节转换
            from_byte = {
                "字节(B)": 1.0,
                "千字节(KB)": 1.0 / 1024.0,
                "兆字节(MB)": 1.0 / (1024.0 * 1024.0),
                "吉字节(GB)": 1.0 / (1024.0 * 1024.0 * 1024.0),
                "太字节(TB)": 1.0 / (1024.0 * 1024.0 * 1024.0 * 1024.0)
            }
            return amount * to_byte[from_unit] * from_byte[to_unit]
        
        # 简单的速度转换（以米/秒为中间单位）
        elif unit_type == "速度":
            # 转换为米/秒
            to_mps = {
                "米/秒": 1.0,
                "千米/小时": 0.277778,
                "英里/小时": 0.44704,
                "节": 0.514444
            }
            # 从米/秒转换
            from_mps = {
                "米/秒": 1.0,
                "千米/小时": 3.6,
                "英里/小时": 2.23694,
                "节": 1.94384
            }
            return amount * to_mps[from_unit] * from_mps[to_unit]
        
        # 默认返回原值
        return amount
    
    def add_volume_control(self):
        """添加音量控制组件"""
        # 创建音量控制框架，将其添加到计算器选项卡内而不是notebook上
        vol_frame = tk.Frame(self.calc_frame, bg="#34495e")
        vol_frame.grid(row=7, column=0, columnspan=5, pady=10, padx=10, sticky="ew")
        
        # 添加音量滑块
        tk.Label(vol_frame, text="音量控制:", font=("SimHei", 12), bg="#34495e", fg="white").pack(side=tk.LEFT, padx=5)
        
        self.volume_var = tk.DoubleVar(value=self.saved_volume)
        self.volume_scale = tk.Scale(vol_frame, from_=0, to=100, resolution=1, 
                               orient=tk.HORIZONTAL, length=200, 
                               variable=self.volume_var, 
                               command=self.change_volume)
        self.volume_scale.pack(side=tk.LEFT, padx=5)
        
        # 添加静音按钮
        self.mute_btn = tk.Button(vol_frame, text="🔊", command=self.toggle_mute)
        self.mute_btn.pack(side=tk.LEFT, padx=5)
        
        # 添加语音开关按钮
        self.voice_enabled = tk.BooleanVar(value=False)
        voice_checkbox = tk.Checkbutton(vol_frame, text="开启语音播报", 
                                       variable=self.voice_enabled, 
                                       onvalue=True, offvalue=False, bg="#34495e", fg="white")
        voice_checkbox.pack(side=tk.LEFT, padx=5)
    
    def toggle_voice(self):
        """切换语音播报状态"""
        current_value = self.voice_enabled.get()
        self.voice_enabled.set(not current_value)
        print(f"语音播报: {'开启' if not current_value else '关闭'}")
        self.save_config()  # 保存设置
        
    def speak_result(self, text):
        """语音播报结果"""
        if not hasattr(self, 'voice_enabled') or not self.voice_enabled.get():
            return
        
        try:
            # 这里使用pyttsx3进行语音合成
            import pyttsx3
            engine = pyttsx3.init()
            # 设置中文语音
            voices = engine.getProperty('voices')
            for voice in voices:
                if 'chinese' in voice.id.lower() or 'china' in voice.id.lower():
                    engine.setProperty('voice', voice.id)
                    break
            # 设置语速
            engine.setProperty('rate', 150)
            # 播报文本
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"语音播报失败: {e}")
    
    def toggle_angle_mode(self):
        """切换角度模式"""
        if self.angle_mode == "DEG":
            self.angle_mode = "RAD"
            self.mode_btn.config(text="RAD", bg="#e67e22")
        else:
            self.angle_mode = "DEG"
            self.mode_btn.config(text="DEG", bg="#9b59b6")
        
        # 播放模式切换音效
        self.play_sound(self.angle_mode)
    
    def change_volume(self, value):
        """调整音量"""
        # 滑块范围已改为0-100，所以直接转换为浮点数
        volume_value = float(value)
        volume = volume_value / 100  # 转换为0-1范围用于pygame
        
        # 如果不是静音状态，保存当前音量设置
        if not self.is_muted:
            self.saved_volume = int(volume_value)
            self.save_config()  # 实时保存配置
        
        # 应用音量到所有音效
        for sound in self.sounds.values():
            sound.set_volume(volume)
    
    def toggle_mute(self):
        """切换静音状态"""
        if self.is_muted:
            # 取消静音：恢复到保存的音量
            self.volume_scale.set(self.saved_volume)
            self.mute_btn.config(text="🔊")
            self.is_muted = False
            print(f"取消静音，恢复音量到: {self.saved_volume}%")
        else:
            # 静音：设置为0但不保存这个值
            self.volume_scale.set(0)
            self.mute_btn.config(text="🔇")
            self.is_muted = True
            print(f"静音，保存的音量: {self.saved_volume}%")
        
        # 保存静音状态
        self.save_config()
    
    def apply_saved_volume(self):
        """应用保存的音量设置"""
        # 确保volume_var存在
        if hasattr(self, 'volume_var'):
            self.volume_var.set(self.saved_volume)
        print(f"应用保存的音量: {self.saved_volume}")
        
        # 应用音量到所有音效
        for sound in self.sounds.values():
            sound.set_volume(self.saved_volume / 100)
    
    def on_closing(self):
        """窗口关闭时保存配置"""
        self.save_config()
        self.root.destroy()
    
    def bind_keyboard_events(self):
        """绑定键盘事件"""
        self.root.bind('<Key>', self.on_key_press)
        self.root.focus_set()  # 确保窗口能接收键盘事件
    
    def on_key_press(self, event):
        """处理键盘按键事件"""
        key_map = {
            '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
            '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',
            '+': '+', '-': '-', '*': '×', '/': '÷',
            'Return': '=', 'KP_Enter': '=', 'equal': '=',
            '.': '.', 'period': '.',
            'Escape': 'C', 'Delete': 'C', 'BackSpace': 'C',
            'parenleft': '(', 'parenright': ')'
        }
        
        key = event.keysym
        if key in key_map:
            self.button_click_with_sound(key_map[key])
    
    def button_click_with_sound(self, char):
        """带音效的按钮点击处理"""
        # 先播放音效
        self.play_sound(char)
        
        # 再执行计算逻辑
        self.button_click(char)
    
    def button_click(self, char):
        """计算器逻辑（扩展支持科学函数）"""
        if char in '0123456789':
            self.number_click(char)
        elif char == '.':
            self.decimal_click()
        elif char in '+-×÷':
            self.operator_click(char)
        elif char == '=':
            self.equals_click()
        elif char == 'C':
            self.clear_click()
        elif char == '±':
            self.sign_click()
        elif char == '%':
            self.percent_click()
        elif char in ['sin', 'cos', 'tan']:
            self.trig_function(char)
        elif char == '√':
            self.sqrt_function()
        elif char == 'x²':
            self.square_function()
        elif char == '1/x':
            self.reciprocal_function()
        elif char == 'π':
            self.pi_function()
        elif char == 'e':
            self.e_function()
        elif char in ['(', ')']:
            self.parentheses_click(char)
    
    def number_click(self, number):
        if self.should_reset:
            self.current = "0"
            self.should_reset = False
        
        if self.current == "0":
            self.current = number
        else:
            self.current += number
        
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
    
    def decimal_click(self):
        if self.should_reset:
            self.current = "0"
            self.should_reset = False
        
        if '.' not in self.current:
            self.current += '.'
        
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
    
    def operator_click(self, op):
        if self.previous and not self.should_reset:
            self.calculate()
        
        self.previous = self.current
        self.operator = op
        self.should_reset = True
    
    def equals_click(self):
        self.calculate()
        self.operator = ""
        self.previous = ""
        self.should_reset = True
        
        # 语音播报结果
        if self.voice_enabled and self.current != "错误":
            self.speak_result(self.current)
    
    def calculate(self):
        if not self.previous or not self.operator:
            return
        
        try:
            prev_num = float(self.previous)
            curr_num = float(self.current)
            
            if self.operator == '+':
                result = prev_num + curr_num
            elif self.operator == '-':
                result = prev_num - curr_num
            elif self.operator == '×':
                result = prev_num * curr_num
            elif self.operator == '÷':
                if curr_num == 0:
                    self.current = "错误"
                    # 更新显示
                    self.display.delete(0, tk.END)
                    self.display.insert(0, self.current)
                    return
                result = prev_num / curr_num
            
            if result == int(result):
                self.current = str(int(result))
            else:
                self.current = str(round(result, 8))
            
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
            
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def clear_click(self):
        self.current = "0"
        self.previous = ""
        self.operator = ""
        self.should_reset = False
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
    
    def sign_click(self):
        if self.current != "0":
            if self.current.startswith('-'):
                self.current = self.current[1:]
            else:
                self.current = '-' + self.current
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
    
    def percent_click(self):
        try:
            result = float(self.current) / 100
            if result == int(result):
                self.current = str(int(result))
            else:
                self.current = str(result)
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def trig_function(self, func):
        """三角函数计算"""
        try:
            value = float(self.current)
            
            # 根据角度模式转换
            if self.angle_mode == "DEG":
                # 度转弧度
                angle_rad = math.radians(value)
            else:
                # 已经是弧度
                angle_rad = value
            
            if func == 'sin':
                result = math.sin(angle_rad)
            elif func == 'cos':
                result = math.cos(angle_rad)
            elif func == 'tan':
                # 检查是否接近90度的奇数倍 (在度模式下)
                if self.angle_mode == "DEG" and abs(value % 180 - 90) < 1e-10:
                    self.current = "错误"
                else:
                    result = math.tan(angle_rad)
            
            if self.current != "错误":
                # 处理很小的数值（接近0）
                if abs(result) < 1e-10:
                    result = 0
                
                if result == int(result):
                    self.current = str(int(result))
                else:
                    self.current = str(round(result, 10))
            
            self.should_reset = True
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
            
            # 语音播报结果
            if self.voice_enabled and self.current != "错误":
                self.speak_result(self.current)
                
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def sqrt_function(self):
        """平方根函数"""
        try:
            value = float(self.current)
            if value < 0:
                self.current = "错误"
            else:
                result = math.sqrt(value)
                if result == int(result):
                    self.current = str(int(result))
                else:
                    self.current = str(round(result, 10))
            
            self.should_reset = True
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
            
            # 语音播报结果
            if self.voice_enabled and self.current != "错误":
                self.speak_result(self.current)
                
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def square_function(self):
        """平方函数"""
        try:
            value = float(self.current)
            result = value ** 2
            if result == int(result):
                self.current = str(int(result))
            else:
                self.current = str(round(result, 10))
            
            self.should_reset = True
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
            
            # 语音播报结果
            if self.voice_enabled and self.current != "错误":
                self.speak_result(self.current)
                
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def reciprocal_function(self):
        """倒数函数"""
        try:
            value = float(self.current)
            if value == 0:
                self.current = "错误"
            else:
                result = 1 / value
                if result == int(result):
                    self.current = str(int(result))
                else:
                    self.current = str(round(result, 10))
            
            self.should_reset = True
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
            
            # 语音播报结果
            if self.voice_enabled and self.current != "错误":
                self.speak_result(self.current)
                
        except:
            self.current = "错误"
            # 更新显示
            self.display.delete(0, tk.END)
            self.display.insert(0, self.current)
    
    def pi_function(self):   def pi_function(自我):
        """π常数"""
        self.current = str(round(math.pi, 10))
        self.should_reset = True
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
        
        # 语音播报结果
        if self.voice_enabled:
            self.speak_result(self.current)
    
    def e_function(self):
        """e常数"""
        self.current = str(round(math.e, 10))
        self.should_reset = True
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)
        
        # 语音播报结果
        if self.voice_enabled:
            self.speak_result(self.current)
        
    def parentheses_click(self, char):
        """括号处理（简化版）"""
        # 播放点击音效
        self.play_sound("button_click")
        
        # 简单的括号处理逻辑
        if self.should_reset:
            self.current = char
            self.should_reset = False
        else:
            self.current += char
        
        # 更新显示
        self.display.delete(0, tk.END)
        self.display.insert(0, self.current)

# 创建主程序
if __name__ == "__main__":
    root = tk.Tk()
    calculator = SoundCalculator(root)
    root.mainloop()
