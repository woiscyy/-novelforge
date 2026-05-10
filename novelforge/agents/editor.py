"""编辑润色 Agent"""

from .base import BaseAgent
from ..models.character import Character


class EditorAgent(BaseAgent):
    """编辑润色 Agent - 负责优化章节文笔"""

    def execute(self, chapter_num: int, chapter_content: str,
                mood: str = "", characters: list[Character] | None = None) -> str:
        """润色章节"""
        self.log(f"开始润色第 {chapter_num} 章")

        # 构建角色说话风格参考
        speech_styles = ""
        if characters:
            styles = [f"{c.name}：{c.speech_style}" for c in characters if c.speech_style]
            speech_styles = "\n".join(styles) if styles else "无特殊要求"

        user_prompt = self.prompts.EDITOR_USER.format(
            chapter_content=chapter_content,
            chapter_num=chapter_num,
            mood=mood or "根据内容调整",
            speech_styles=speech_styles,
        )

        polished = self.llm.chat(
            self.prompts.EDITOR_SYSTEM,
            user_prompt,
            temperature=0.7,  # 润色需要更稳定
        )

        self.log(f"第 {chapter_num} 章润色完成")
        return polished
