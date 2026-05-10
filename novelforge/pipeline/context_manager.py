"""上下文管理器 - 长链推理的关键组件"""

from ..models.world import WorldSetting
from ..models.character import Character
from ..models.plot import PlotOutline


class ContextManager:
    """上下文管理器

    负责维护整个创作过程中的上下文状态，确保：
    1. 每个 Agent 都能获取到所需的全局上下文
    2. 章节间的状态正确传递（长链推理）
    3. 伏笔和角色发展被正确追踪
    """

    def __init__(self):
        self.world: WorldSetting | None = None
        self.characters: list[Character] = []
        self.plot: PlotOutline | None = None
        self.chapter_summaries: dict[int, str] = {}
        self.chapter_contents: dict[int, str] = {}

    def set_world(self, world: WorldSetting):
        self.world = world

    def set_characters(self, characters: list[Character]):
        self.characters = characters

    def set_plot(self, plot: PlotOutline):
        self.plot = plot

    def add_chapter(self, chapter_num: int, content: str, summary: str = ""):
        """添加已完成的章节"""
        self.chapter_contents[chapter_num] = content
        self.chapter_summaries[chapter_num] = summary or self._generate_summary(content)

    def get_previous_summary(self, chapter_num: int, window: int = 2) -> str:
        """获取前文摘要（长链推理的核心：状态传递）"""
        parts = []
        start = max(1, chapter_num - window)
        for num in range(start, chapter_num):
            if num in self.chapter_summaries:
                parts.append(f"第{num}章摘要：{self.chapter_summaries[num]}")
        return "\n".join(parts) if parts else "无前文"

    def get_foreshadowing_context(self, chapter_num: int) -> str:
        """获取伏笔上下文"""
        if not self.plot:
            return ""

        active_foreshadowing = []
        for fs in self.plot.foreshadowings:
            if fs.planted_chapter <= chapter_num and not fs.resolved:
                active_foreshadowing.append(f"- [待回收] {fs.description}（第{fs.planted_chapter}章埋设）")
            elif fs.resolve_chapter and fs.resolve_chapter == chapter_num:
                active_foreshadowing.append(f"- [本章回收] {fs.description}")

        if active_foreshadowing:
            return "## 当前伏笔状态\n" + "\n".join(active_foreshadowing)
        return ""

    def get_character_arc_context(self, chapter_num: int) -> str:
        """获取角色弧线上下文"""
        parts = []
        for char in self.characters:
            if char.arc and char.arc.key_turning_points:
                # 检查是否有本章相关的转折点
                for i, point in enumerate(char.arc.key_turning_points):
                    # 简单分配：将转折点均匀分配到章节中
                    if self.plot and self.plot.chapters:
                        total = len(self.plot.chapters)
                        point_chapter = int((i + 1) * total / (len(char.arc.key_turning_points) + 1))
                        if abs(point_chapter - chapter_num) <= 1:
                            parts.append(f"- {char.name} 关键转折：{point}")
        if parts:
            return "## 角色发展提示\n" + "\n".join(parts)
        return ""

    def _generate_summary(self, content: str, max_len: int = 200) -> str:
        """生成章节摘要（简单截取）"""
        # 取前 max_len 字符作为摘要
        text = content.strip()
        if len(text) <= max_len:
            return text
        return text[:max_len] + "..."

    def get_full_context(self, chapter_num: int) -> dict:
        """获取指定章节的完整上下文"""
        return {
            "world": self.world.to_context() if self.world else "",
            "characters": "\n\n".join(c.to_context() for c in self.characters),
            "plot": self.plot.get_chapter_context(chapter_num) if self.plot else "",
            "previous_summary": self.get_previous_summary(chapter_num),
            "foreshadowing": self.get_foreshadowing_context(chapter_num),
            "character_arcs": self.get_character_arc_context(chapter_num),
        }
