"""简谱转调核心逻辑模块"""


class JianpuEngine:
    """简谱转调引擎，纯算法无UI依赖"""

    # 可识别的符号集
    INDEX_MAP = ["#", "1", "2", "3", "4", "5", "6", "7", "(", ")", "[", "]",
                 "（", "）", "【", "】", " "]
    # 半音阶映射
    TONE_MAP = ["1", "#1", "2", "#2", "3", "4", "#4", "5", "#5", "6", "#6", "7"]
    # 调式列表
    TONE_LIST = ["C", "#C", "D", "#D", "E", "F", "#F", "G", "#G", "A", "#A", "B"]

    def __init__(self):
        self.tone_dict = {tone: i for i, tone in enumerate(self.TONE_LIST)}

    def get_mode(self, before_tone, after_tone):
        """计算两个调式之间的半音差"""
        before_val = self.tone_dict.get(before_tone.upper().strip(), 0)
        after_val = self.tone_dict.get(after_tone.upper().strip(), 0)
        return after_val - before_val

    def convert(self, text, mode):
        """转调主函数，返回转换后的文本"""
        if mode == 0:
            return text
        lines = text.split('\n')
        result_lines = []
        for line in lines:
            text_symbol_arr = []
            temp_height = 0
            result, temp_height = self._line_convert(line, mode, text_symbol_arr, temp_height)
            result_lines.append(result)
        return '\n'.join(result_lines)

    def transpose_up(self, text):
        """升高半音"""
        return self.convert(text, 1)

    def transpose_down(self, text):
        """降低半音"""
        return self.convert(text, -1)

    def _line_convert(self, line, mode, text_symbol_arr, temp_height):
        result = ""
        for char in line:
            char_result, temp_height = self._char_convert(char, mode, text_symbol_arr, temp_height)
            result += char_result
        result += self._bracket_match(temp_height)
        return result, 0

    def _char_convert(self, char_index, mode, text_symbol_arr, temp_height):
        if char_index not in self.INDEX_MAP:
            return self._bracket_match(temp_height) + char_index, 0

        if char_index.isdigit():
            result = ""
            if text_symbol_arr and text_symbol_arr[-1] == "#":
                text_symbol_arr.pop()
                char_index = "#" + char_index

            height = 0
            for sym in text_symbol_arr:
                if sym == "(":
                    height -= 1
                elif sym == "[":
                    height += 1

            if char_index == "#3":
                char_index = "4"
            elif char_index == "#7":
                height += 1
                char_index = "1"

            try:
                index = self.TONE_MAP.index(char_index)
            except ValueError:
                return char_index, temp_height

            index = index + mode
            if index >= len(self.TONE_MAP):
                index = index % len(self.TONE_MAP)
                height += 1
            elif index < 0:
                index = len(self.TONE_MAP) + index
                height -= 1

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

            result += self.TONE_MAP[index]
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
            return self._bracket_match(temp_height) + char_index, 0

        return "", temp_height

    @staticmethod
    def _bracket_match(temp_height):
        result = ""
        while temp_height != 0:
            if temp_height > 0:
                result += "]"
                temp_height -= 1
            else:
                result += ")"
                temp_height += 1
        return result
