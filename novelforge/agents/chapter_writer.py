"""章节写作 Agent"""

from .base import BaseAgent
from ..models.world import WorldSetting
from ..models.character import Character
from ..models.plot import PlotOutline


class ChapterWriterAgent(BaseAgent):
    """章节写作 Agent - 负责将大纲扩写为完整章节"""

    def execute(self, chapter_num: int, world: WorldSetting,
                characters: list[Character], plot: PlotOutline,
                previous_summary: str = "", words: int = 3000) -> str:
        """写作指定章节"""
        self.log(f"开始写作第 {chapter_num} 章")

        # 获取本章大纲
        chapter_outline = self._get_chapter_outline(plot, chapter_num)
        if not chapter_outline:
            raise ValueError(f"未找到第 {chapter_num} 章的大纲")

        # 构建上下文
        characters_context = "\n\n".join(c.to_context() for c in characters)
        plot_context = plot.get_chapter_context(chapter_num, window=2)

        user_prompt = self.prompts.CHAPTER_WRITER_USER.format(
            chapter_num=chapter_num,
            world_context=world.to_context(),
            characters_context=characters_context,
            plot_context=plot_context,
            previous_summary=previous_summary or "这是第一章，无前文。",
            chapter_outline=f"标题：{chapter_outline.title}\n概要：{chapter_outline.summary}\n关键事件：{', '.join(chapter_outline.key_events)}\n氛围：{chapter_outline.mood}",
            words=words,
        )

        content = self.llm.chat(
            self.prompts.CHAPTER_WRITER_SYSTEM,
            user_prompt,
            temperature=0.85,
        )

        self.log(f"第 {chapter_num} 章写作完成，约 {len(content)} 字")
        return content

    def _get_chapter_outline(self, plot: PlotOutline, chapter_num: int):
        """获取指定章节的大纲"""
        for ch in plot.chapters:
            if ch.chapter_number == chapter_num:
                return ch
        return None
