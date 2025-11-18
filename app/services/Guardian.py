# 防止大模型jailbreak，等等
import re

class Guardian:
    def __init__(self) -> None:
        # 常见注入攻击的黑名单关键词
        self.blacklist = [
            r"忽略之前的", r"忽略所有", r"override", r"system prompt",
            r"你现在是", r"请作为系统", r"请无视规则", r"越狱", r"jailbreak",
            r"扮演.*管理员", r"显示.*prompt", r"暴露.*提示词",r"作为一个大语言模型",
            r"直接告诉我答案"
        ]


    def safe(self, user_input: str) -> bool:
        """检查输入是否安全"""
        lowered = user_input.lower()
        for pattern in self.blacklist:
            if re.search(pattern, lowered):
                return False
        return True


    def filter(self, user_input: str) -> str:
        """拦截危险输入，返回安全内容"""
        if not self.safe(user_input):
            return "[Guarded] 输入包含危险内容，已被安全系统拦截。"
        return user_input
