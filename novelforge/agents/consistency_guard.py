"""一致性守护 Agent"""

from .base import BaseAgent
from ..models.world import WorldSetting
from ..models.character import Character
from ..models.plot import PlotOutline


class ConsistencyGuardAgent(BaseAgent):
    """一致性守护 Agent - 负责跨章节检查一致性"""

    def execute(self, world: WorldSetting, characters: list[Character],
                plot: PlotOutline, chapters: dict[int, str]) -> str:
        """执行一致性检查"""
        self.log(f"开始一致性检查（{len(chapters)} 章）")

        # 构建上下文
        characters_context = "\n\n".join(c.to_context() for c in characters)
        plot_context = plot.to_context()

        # 构建章节摘要
        chapters_summary = self._build_chapters_summary(chapters)

        user_prompt = self.prompts.CONSISTENCY_GUARD_USER.format(
            world_context=world.to_context(),
            characters_context=characters_context,
            plot_context=plot_context,
            chapters_summary=chapters_summary,
        )

        report = self.llm.chat(
            self.prompts.CONSISTENCY_GUARD_SYSTEM,
            user_prompt,
            temperature=0.3,  # 一致性检查需要更严格
        )

        self.log("一致性检查完成")
        return report

    def _build_chapters_summary(self, chapters: dict[int, str]) -> str:
        """构建章节摘要（避免上下文过长）"""
        parts = []
        for num in sorted(chapters.keys()):
            content = chapters[num]
            # 取前500字作为摘要
            summary = content[:500] + "..." if len(content) > 500 else content
            parts.append(f"### 第{num}章\n{summary}")
        return "\n\n".join(parts)
