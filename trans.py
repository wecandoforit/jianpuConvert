import tkinter as tk
from tkinter import ttk

class JianpuConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("简谱转调器")
        self.root.geometry("600x700")
        self.root.configure(bg='#f5f5f5')

        # 定义映射表
        self.index_map = ["#", "1", "2", "3", "4", "5", "6", "7", "(", ")", "[", "]", "（", "）", "【", "】", " "]
        self.tone_map = ["1", "#1", "2", "#2", "3", "4", "#4", "5", "#5", "6", "#6", "7"]

        # 调式列表
        self.tone_list = ["C", "#C", "D", "#D", "E", "F", "#F", "G", "#G", "A", "#A", "B"]

        # 调式对应的半音差
        self.tone_dict = {tone: i for i, tone in enumerate(self.tone_list)}

        self.create_widgets()

    def create_widgets(self):
        # 标题
        title_label = tk.Label(self.root, text="简谱转调器", font=("Microsoft YaHei", 24, "bold"),
                               bg='#f5f5f5', fg='#333')
        title_label.pack(pady=15)

        # 调式选择区域
        tone_frame = tk.Frame(self.root, bg='#f5f5f5')
        tone_frame.pack(pady=5, padx=30, fill='x')

        # 转换前的调
        tk.Label(tone_frame, text="转换前的调", font=("Microsoft YaHei", 12),
                 bg='#f5f5f5', fg='#666').grid(row=0, column=0, sticky='w')

        self.before_tone = tk.StringVar(value="C")
        before_combo = ttk.Combobox(tone_frame, textvariable=self.before_tone,
                                    values=self.tone_list, state='readonly',
                                    font=("Microsoft YaHei", 12), width=13)
        before_combo.grid(row=1, column=0, pady=5)

        # 转换后的调
        tk.Label(tone_frame, text="转换后的调", font=("Microsoft YaHei", 12),
                 bg='#f5f5f5', fg='#666').grid(row=0, column=1, sticky='w', padx=20)

        self.after_tone = tk.StringVar(value="D")
        after_combo = ttk.Combobox(tone_frame, textvariable=self.after_tone,
                                    values=self.tone_list, state='readonly',
                                    font=("Microsoft YaHei", 12), width=13)
        after_combo.grid(row=1, column=1, pady=5, padx=20)

        # 按钮区域
        btn_frame = tk.Frame(self.root, bg='#f5f5f5')
        btn_frame.pack(pady=10, padx=30, anchor='w')

        # 转调按钮（蓝色主按钮）
        convert_btn = tk.Button(btn_frame, text="转调", command=self.convert,
                                font=("Microsoft YaHei", 11), bg='#5c6bc0', fg='white',
                                relief='flat', padx=20, pady=5, cursor='hand2')
        convert_btn.pack(side='left', padx=(0, 10))

        # 升高半音按钮
        up_btn = tk.Button(btn_frame, text="升高半音", command=self.transpose_up,
                           font=("Microsoft YaHei", 11), bg='#e0e0e0', fg='#666',
                           relief='flat', padx=15, pady=5, cursor='hand2')
        up_btn.pack(side='left', padx=5)

        # 降低半音按钮
        down_btn = tk.Button(btn_frame, text="降低半音", command=self.transpose_down,
                             font=("Microsoft YaHei", 11), bg='#e0e0e0', fg='#666',
                             relief='flat', padx=15, pady=5, cursor='hand2')
        down_btn.pack(side='left', padx=5)

        # 曲谱标签
        tk.Label(self.root, text="曲谱", font=("Microsoft YaHei", 14, "bold"),
                 bg='#f5f5f5', fg='#333').pack(anchor='w', padx=30, pady=(10, 5))

        # 曲谱输入框
        self.score_text = tk.Text(self.root, height=6, font=("Consolas", 14),
                                  bg='#e8eaf6', relief='flat', padx=10, pady=10)
        self.score_text.pack(padx=30, pady=5, fill='x')
        self.score_text.insert('1.0', '123')

        # 转换结果标签
        tk.Label(self.root, text="转换结果", font=("Microsoft YaHei", 14, "bold"),
                 bg='#f5f5f5', fg='#333').pack(anchor='w', padx=30, pady=(10, 5))

        # 结果显示框
        self.result_text = tk.Text(self.root, height=6, font=("Consolas", 14),
                                   bg='#f5f5f5', relief='flat', padx=10, pady=10)
        self.result_text.pack(padx=30, pady=5, fill='x')

        # 分割线
        separator = tk.Frame(self.root, height=1, bg='#ddd')
        separator.pack(fill='x', padx=30, pady=5)
    
    def get_mode(self):
        """计算调式差"""
        before = self.before_tone.get().upper().strip()
        after = self.after_tone.get().upper().strip()
        
        before_val = self.tone_dict.get(before, 0)
        after_val = self.tone_dict.get(after, 0)
        
        return after_val - before_val
    
    def convert(self, mode=None):
        """转调主函数"""
        if mode is None:
            mode = self.get_mode()
        
        if mode == 0:
            self.result_text.delete('1.0', 'end')
            self.result_text.insert('1.0', self.score_text.get('1.0', 'end-1c'))
            return
        
        text = self.score_text.get('1.0', 'end-1c')
        lines = text.split('\n')
        result_lines = []
        
        for line in lines:
            text_symbol_arr = []
            temp_height = 0
            result, temp_height = self.line_convert(line, mode, text_symbol_arr, temp_height)
            result_lines.append(result)
        
        result = '\n'.join(result_lines)
        self.result_text.delete('1.0', 'end')
        self.result_text.insert('1.0', result)
    
    def line_convert(self, line, mode, text_symbol_arr, temp_height):
        """行内转调"""
        result = ""
        i = 0
        while i < len(line):
            char = line[i]
            char_result, temp_height = self.char_convert(char, mode, text_symbol_arr, temp_height)
            result += char_result
            i += 1
        
        # 处理未配对的括号
        result += self.bracket_match(temp_height)
        return result, 0
    
    def char_convert(self, char_index, mode, text_symbol_arr, temp_height):
        """字符变换"""
        # 如果不在indexMap则直接返回
        if char_index not in self.index_map:
            return self.bracket_match(temp_height) + char_index, 0
        
        # 如果是数字音符
        if char_index.isdigit():
            result = ""
            
            # 如果符号栈顶为#则charIndex=#+charIndex
            if text_symbol_arr and text_symbol_arr[-1] == "#":
                text_symbol_arr.pop()
                char_index = "#" + char_index
            
            # 判断当前音高
            height = 0
            for sym in text_symbol_arr:
                if sym == "(":
                    height -= 1
                elif sym == "[":
                    height += 1
            
            # 修正#3和#7
            if char_index == "#3":
                char_index = "4"
            elif char_index == "#7":
                height += 1
                char_index = "1"
            
            # 获取当前charIndex的对应index值
            try:
                index = self.tone_map.index(char_index)
            except ValueError:
                return char_index, temp_height
            
            # 获取转调后的index
            index = index + mode
            
            # 处理转调后的音高（跨八度）
            if index >= len(self.tone_map):
                index = index % len(self.tone_map)
                height += 1
            elif index < 0:
                index = len(self.tone_map) + index
                height -= 1
            
            # 处理音高的括号问题
            if height != temp_height:
                if height > temp_height:
                    for i in range(temp_height + 1, height + 1):
                        if i < 0:
                            result += ")"
                        elif i > 0:
                            result += "["
                        else:
                            if temp_height == -1:
                                result += ")"
                            elif temp_height == 1:
                                result += "["
                else:
                    for i in range(temp_height - 1, height - 1, -1):
                        if i < 0:
                            result += "("
                        elif i > 0:
                            result += "]"
                        else:
                            if temp_height == -1:
                                result += "("
                            elif temp_height == 1:
                                result += "]"
                temp_height = height
            
            result += self.tone_map[index]
            return result, temp_height
        
        # 处理符号
        if char_index == "#":
            if not text_symbol_arr or text_symbol_arr[-1] != "#":
                text_symbol_arr.append("#")
        elif char_index in ["(", "（"]:
            if text_symbol_arr and text_symbol_arr[-1] == "#":
                text_symbol_arr.pop()
            text_symbol_arr.append("(")
        elif char_index in [")", "）"]:
            for i in range(len(text_symbol_arr) - 1, -1, -1):
                if text_symbol_arr[i] == "(":
                    text_symbol_arr = text_symbol_arr[:i]
                    break
        elif char_index in ["[", "【"]:
            if text_symbol_arr and text_symbol_arr[-1] == "#":
                text_symbol_arr.pop()
            text_symbol_arr.append("[")
        elif char_index in ["]", "】"]:
            for i in range(len(text_symbol_arr) - 1, -1, -1):
                if text_symbol_arr[i] == "[":
                    text_symbol_arr = text_symbol_arr[:i]
                    break
        else:
            return self.bracket_match(temp_height) + char_index, 0
        
        return "", temp_height
    
    def bracket_match(self, temp_height):
        """匹配括号"""
        result = ""
        while temp_height != 0:
            if temp_height > 0:
                result += "]"
                temp_height -= 1
            else:
                result += ")"
                temp_height += 1
        return result
    
    def transpose_up(self):
        """升高半音"""
        self.convert(1)

    def transpose_down(self):
        """降低半音"""
        self.convert(-1)

if __name__ == "__main__":
    root = tk.Tk()
    app = JianpuConverter(root)
    root.mainloop()
