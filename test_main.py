
import unittest
from main import Template, TemplateTools


class TestTemplate(unittest.TestCase):
    """测试Template类的基本功能"""

    def setUp(self):
        """每个测试用例执行前的准备工作"""
        self.simple_template = Template("Hello, {name}!")
        self.complex_template = Template("我是{name}，我今年{age}岁")
        self.multi_param_template = Template("{greeting}, {name}! You are {age} years old.")
        self.chinese_template = Template("我是{name}，我今年{age}岁")
        self.english_template = Template("Hello, {name}! You are {age} years old.")

    def test_init_valid_template(self):
        """测试初始化合法模板"""
        self.assertEqual(Template("Hello, {name}!").template_str, "Hello, {name}!")

    def test_init_invalid_template(self):
        """测试初始化非法模板（大括号不匹配|键重复）"""
        with self.assertRaises(ValueError):
            Template("Hello, {name!")
        with self.assertRaises(ValueError):
            Template("Hello, {name}}")
        with self.assertRaises(ValueError):
            Template("}Hello{")
        with self.assertRaises(KeyError):
            Template("Hello, {name}!{name}!")

    def test_abstract_simple(self):
        """测试简单的文本提取"""
        result = self.simple_template.extract("Hello, World!")
        self.assertEqual(result, {"name": "World"})

    def test_abstract_complex(self):
        """测试复杂的文本提取"""
        result = self.complex_template.extract("我是Miso，我今年不知道多少岁")
        self.assertEqual(result, {"name": "Miso", "age": "不知道多少"})

    def test_abstract_multi_param(self):
        """测试多参数文本提取"""
        result = self.multi_param_template.extract("Hello, Alice! You are 25 years old.")
        self.assertEqual(result, {"greeting": "Hello", "name": "Alice", "age": "25"})

    def test_abstract_no_match(self):
        """测试不匹配的文本提取"""
        with self.assertRaises(ValueError):
            self.simple_template.extract("Hi, World!")

    def test_inject_simple(self):
        """测试简单的文本注入"""
        result = self.simple_template.inject({"name": "World"})
        self.assertEqual(result, "Hello, World!")

    def test_inject_complex(self):
        """测试复杂的文本注入"""
        result = self.complex_template.inject({"name": "Miso", "age": "不知道多少"})
        self.assertEqual(result, "我是Miso，我今年不知道多少岁")

    def test_inject_multi_param(self):
        """测试多参数文本注入"""
        result = self.multi_param_template.inject({
            "greeting": "Hi",
            "name": "Bob",
            "age": "30"
        })
        self.assertEqual(result, "Hi, Bob! You are 30 years old.")

    def test_extract_with_rshift(self):
        """测试使用 >> 从文本提取数据"""
        # 模拟 extract 返回结果
        def mock_extract(text):
            return {"name": "World"}
        self.simple_template.extract = mock_extract

        result = "Hello, World!" >> self.simple_template
        self.assertEqual(result, {"name": "World"})

    def test_inject_with_rshift(self):
        """测试使用 >> 将数据注入模板"""
        # 模拟 inject 返回结果
        def mock_inject(data):
            return "Hello, World!"
        self.simple_template.inject = mock_inject

        result = {"name": "World"} >> self.simple_template
        self.assertEqual(result, "Hello, World!")

    def test_chain_operations_with_rshift(self):
        """测试链式操作：先提取后注入，全部使用 >> 运算符"""
        # 模拟提取：从中文文本提取数据
        def mock_extract_chinese(text):
            return {"name": "Miso", "age": "不知道多少"}
        self.chinese_template.extract = mock_extract_chinese

        # 模拟注入：将数据注入英文模板
        def mock_inject_english(data):
            return f"Hello, {data['name']}! You are {data['age']} years old."
        self.english_template.inject = mock_inject_english

        # 链式操作：从中文文本提取 → 注入英文模板
        extracted = "我是Miso，我今年不知道多少岁" >> self.chinese_template
        result = extracted >> self.english_template
        self.assertEqual(result, "Hello, Miso! You are 不知道多少 years old.")

    def test_could_match(self):
        """测试could_match方法"""
        # 测试匹配的情况
        self.assertTrue(self.simple_template.could_match("Hello, World!"))
        self.assertTrue(self.complex_template.could_match("我是Miso，我今年不知道多少岁"))
        self.assertTrue(self.multi_param_template.could_match("Hello, Alice! You are 25 years old."))
        
        # 测试不匹配的情况
        self.assertFalse(self.simple_template.could_match("Hi, World!"))
        self.assertFalse(self.complex_template.could_match("我是Miso，今年不知道多少岁"))
        self.assertFalse(self.multi_param_template.could_match("Hello Alice! You are 25 years old."))


class TestTemplateTools(unittest.TestCase):
    """测试TemplateTools类的功能"""

    def setUp(self):
        """每个测试用例执行前的准备工作"""
        self.input_template = Template("我是{name}，我今年{age}岁")
        self.output_template = Template("Hello, {name}! You are {age} years old.")

    def test_inject(self):
        """测试inject静态方法"""
        result = TemplateTools.inject(
            self.output_template,
            {"name": "Alice", "age": "25"}
        )
        self.assertEqual(result, "Hello, Alice! You are 25 years old.")

    def test_extract(self):
        """测试extract静态方法"""
        result = TemplateTools.extract(
            self.input_template,
            "我是Bob，我今年30岁"
        )
        self.assertEqual(result, {"name": "Bob", "age": "30"})

    def test_transform(self):
        """测试transform静态方法"""
        result = TemplateTools.transform(
            self.input_template,
            self.output_template,
            "我是Charlie，我今年35岁"
        )
        self.assertEqual(result, "Hello, Charlie! You are 35 years old.")


class TestSpecialCases(unittest.TestCase):
    """测试特殊用例"""

    def test_empty_template(self):
        """测试空模板"""
        template = Template("")
        self.assertEqual(template.inject({}), "")
        self.assertEqual(template.extract(""), {})

    def test_template_with_special_chars(self):
        """测试包含特殊字符的模板"""
        template = Template("Price: ${price}, Discount: {discount}%")
        result = template.inject({"price": "100", "discount": "20"})
        self.assertEqual(result, "Price: $100, Discount: 20%")

    def test_nested_braces(self):
        """测试嵌套大括号（应抛出异常）"""
        with self.assertRaises(ValueError):
            Template("{name{nested}}")

    def test_empty_placeholder(self):
        """测试空占位符"""
        template = Template("{}")
        result = template.extract("anything")
        self.assertEqual(result, {})

    def test_consecutive_placeholders(self):
        """测试连续的占位符（应抛出异常）"""
        with self.assertRaises(ValueError):
            Template("{first}{second}{third}")


if __name__ == "__main__":
    unittest.main()
