import re

SPECIAL_CHARS = frozenset(r"%`~!@#$^&*()_\-+=<>?:\"{}|,./;'[]·~！@#￥……&*（）——-+=|《》？：“”【】、；‘’，。、")

"""
abstract - 基于文本和模板提取出字典
match - 验证是否匹配
inject - 基于字典和模板生成文本
"""

"""
    print(
        "我是Miso，我今年不知道多少岁"
        >> Template("我是{name}，我今年{age}岁"
        >> Template("Hello, {name}! You are {age} years old.")
    )
    print(
        Template(
            "Hello, {name}! You are {age} years old."
        ).inject(
             Template(
                 "我是{name}，我今年{age}岁"
             ).extract(
                 "我是Miso，我今年不知道多少岁"
             )
        )
    )
"""


class Template:

    @staticmethod
    def _block_special_chars(raw: str, without=r"{}") -> str:
        """
        把输入字符串中的特殊字符转义
        :param raw: 原始输入字符串
        :return: 转义特殊字符后的字符串
        """
        out_list = []
        for char in raw:
            if char in SPECIAL_CHARS and char not in without:
                out_list.append(f"\\{char}")
            else:
                out_list.append(char)
        return "".join(out_list)

    @staticmethod
    def _has_correct_brace(txt: str) -> bool:
        """
        检查txt是否有大括号不匹配错误|嵌套错误|紧邻错误
        :param txt: 待检测文本
        :return: 布尔值
        """
        counting_stack = 0
        for index, char in enumerate(txt):
            if char == '{':
                counting_stack += 1
            elif char == '}':
                counting_stack -= 1
                if index <= len(txt) - 2 and txt[index + 1] == '{':  # 紧邻错误
                    return False
            if counting_stack < 0 or 2 <= counting_stack:  # 嵌套错误
                return False
        return counting_stack == 0  # 不匹配错误

    @staticmethod
    def _has_unique_brace_keys(txt: str) -> bool:
        """
        检查txt是否有大括号内键名重复错误
        :param txt: 待检测文本
        :return: 布尔值
        """
        match = re.findall(
            r"\{(.*?)}",
            txt
        )
        match_without_empty_str = [m for m in match if m != ""]
        keys = set(match_without_empty_str)
        return len(keys) == len(match_without_empty_str)

    def __init__(self, template_str: str):
        if not self._has_correct_brace(template_str):
            raise ValueError("模板语法错误|大括号嵌套|未封闭|紧邻")
        if not self._has_unique_brace_keys(template_str):
            raise KeyError("模板语法错误|大括号内键名重复")
        self.template_str = template_str

        blocked_template = self._block_special_chars(self.template_str)  # 把模板中的特殊字符转义
        raw_regular_expression = re.sub(
            r"\{(.*?)}",  # 形如{name}
            lambda m: rf"(?P<{m.group(1)}>.*?)" if m.group(1) else r".*?",  # 将变为(?P<name>.*?) 或.*?
            blocked_template
        )
        self.final_regular_expression = rf"^{raw_regular_expression}$"  # 加上前后缀

    def could_match(self, txt: str) -> bool:
        """
        检查文本是否与模板匹配
        :param txt: 目标文本
        :return: 布尔值，True表示匹配
        """
        match = re.match(self.final_regular_expression, txt)
        return match is not None

    def extract(self, txt: str) -> dict[str, str]:
        """
        从文本中提取出键值对
        :param txt: 文本
        :return: 键值对
        """
        match = re.match(self.final_regular_expression, txt)
        if not match:
            raise ValueError(f"文本'{txt}'与模板'{self.template_str}'不匹配")
        return match.groupdict()

    def inject(self, info: dict[str, str]) -> str:
        """
        将键值对注入模板，生成新字符串
        :param info: 键值对
        :return: 生成的新字符串
        """
        try:
            out = self.template_str.format_map(info)
        except KeyError as e:
            raise KeyError(f"注入模板时，模板中存在未提供的键名{e}")
        return out

    def __rrshift__(self, other: str|dict[str, str]) -> dict[str, str] | str:
        match other:
            case str():
                return self.extract(other)
            case dict():
                return self.inject(other)
            case _:
                raise TypeError(f"不支持类型{type(other)}")


class TemplateTools:

    @staticmethod
    def inject(template: Template, info: dict[str, str]) -> str:
        return template.inject(info)

    @staticmethod
    def extract(template: Template, txt: str) -> dict[str, str]:
        return template.extract(txt)

    @staticmethod
    def transform(input_template: Template, output_template: Template, raw: str) -> str:
        return raw >> input_template >> output_template


if __name__ == "__main__":
    inp_tem = Template("{}我是{name}，我今年{age}岁{}")
    out_tem = Template("Hello, {name}! You are {age} years old.")
    print(
        "你好，我是Miso，我今年不知道多少岁" >> inp_tem >> out_tem
    )
