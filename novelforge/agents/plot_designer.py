"""情节架构 Agent"""

from .base import BaseAgent
from ..models.world import WorldSetting
from ..models.character import Character
from ..models.plot import PlotOutline, ChapterOutline, PlotThread, Foreshadowing


class PlotDesignerAgent(BaseAgent):
    """情节架构 Agent - 负责设计完整的情节大纲"""

    def execute(self, world: WorldSetting, characters: list[Character],
                title: str, total_chapters: int = 20) -> PlotOutline:
        """设计情节大纲"""
        self.log(f"开始设计情节大纲（{total_chapters} 章）")

        characters_context = "\n\n".join(c.to_context() for c in characters)

        user_prompt = self.prompts.PLOT_DESIGNER_USER.format(
            world_context=world.to_context(),
            characters_context=characters_context,
            title=title,
            total_chapters=total_chapters,
        )

        data = self.llm.chat_json(
            self.prompts.PLOT_DESIGNER_SYSTEM,
            user_prompt,
            temperature=0.8,
        )

        # 解析为数据模型
        plot = self._parse_plot(data)
        self.log(f"情节大纲设计完成：{len(plot.chapters)} 章，{len(plot.plot_threads)} 条情节线")
        return plot

    def _parse_plot(self, data: dict) -> PlotOutline:
        """解析 JSON 为 PlotOutline"""
        chapters = []
        for ch in data.get("chapters", []):
            chapters.append(ChapterOutline(
                chapter_number=ch.get("chapter_number", 0),
                title=ch.get("title", ""),
                summary=ch.get("summary", ""),
                key_events=ch.get("key_events", []),
                pov_character=ch.get("pov_character", ""),
                plot_threads_advanced=ch.get("plot_threads_advanced", []),
                foreshadowing_planted=ch.get("foreshadowing_planted", []),
                foreshadowing_resolved=ch.get("foreshadowing_resolved", []),
                mood=ch.get("mood", ""),
            ))

        plot_threads = []
        for pt in data.get("plot_threads", []):
            plot_threads.append(PlotThread(
                name=pt.get("name", ""),
                thread_type=pt.get("thread_type", "主线"),
                description=pt.get("description", ""),
                involved_characters=pt.get("involved_characters", []),
                status=pt.get("status", "进行中"),
            ))

        foreshadowings = []
        for fs in data.get("foreshadowings", []):
            foreshadowings.append(Foreshadowing(
                id=fs.get("id", ""),
                description=fs.get("description", ""),
                planted_chapter=fs.get("planted_chapter", 0),
                resolve_chapter=fs.get("resolve_chapter"),
                resolved=fs.get("resolved", False),
            ))

        return PlotOutline(
            title=data.get("title", ""),
            genre=data.get("genre", ""),
            synopsis=data.get("synopsis", ""),
            theme=data.get("theme", ""),
            chapters=chapters,
            plot_threads=plot_threads,
            foreshadowings=foreshadowings,
        )
