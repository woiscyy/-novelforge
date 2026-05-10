"""Agent 基类"""

from abc import ABC, abstractmethod
from ..llm import LLMClient
from ..utils.prompts import PromptManager


class BaseAgent(ABC):
    """所有 Agent 的基类"""

    def __init__(self, llm: LLMClient):
        self.llm = llm
        self.prompts = PromptManager()

    @abstractmethod
    def execute(self, **kwargs):
        """执行 Agent 任务"""
        pass

    def log(self, message: str):
        """日志输出"""
        print(f"[{self.__class__.__name__}] {message}")
