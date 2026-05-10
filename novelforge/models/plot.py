"""情节数据模型"""

from pydantic import BaseModel, Field


class PlotThread(BaseModel):
    """情节线"""

    name: str = Field(description="情节线名称")
    thread_type: str = Field(default="主线", description="类型（主线/支线）")
    description: str = Field(default="", description="情节描述")
    involved_characters: list[str] = Field(default_factory=list, description="涉及角色")
    status: str = Field(default="进行中", description="状态（进行中/已收束/悬而未决）")


class Foreshadowing(BaseModel):
    """伏笔"""

    id: str = Field(description="伏笔ID")
    description: str = Field(description="伏笔内容")
    planted_chapter: int = Field(description="埋设章节")
    resolve_chapter: int | None = Field(default=None, description="回收章节")
    resolved: bool = Field(default=False, description="是否已回收")


class ChapterOutline(BaseModel):
    """章节大纲"""

    chapter_number: int = Field(description="章节编号")
    title: str = Field(default="", description="章节标题")
    summary: str = Field(default="", description="章节概要")
    key_events: list[str] = Field(default_factory=list, description="关键事件")
    pov_character: str = Field(default="", description="视角角色")
    plot_threads_advanced: list[str] = Field(default_factory=list, description="推进的情节线")
    foreshadowing_planted: list[str] = Field(default_factory=list, description="埋设的伏笔ID")
    foreshadowing_resolved: list[str] = Field(default_factory=list, description="回收的伏笔ID")
    mood: str = Field(default="", description="章节氛围")


class PlotOutline(BaseModel):
    """情节大纲"""

    title: str = Field(description="小说标题")
    genre: str = Field(description="小说类型")
    synopsis: str = Field(default="", description="故事梗概")
    theme: str = Field(default="", description="主题")
    chapters: list[ChapterOutline] = Field(default_factory=list, description="章节大纲")
    plot_threads: list[PlotThread] = Field(default_factory=list, description="情节线")
    foreshadowings: list[Foreshadowing] = Field(default_factory=list, description="伏笔列表")

    def to_context(self) -> str:
        """转换为 LLM 上下文文本"""
        parts = [f"# 情节大纲：{self.title}"]
        if self.synopsis:
            parts.append(f"\n## 故事梗概\n{self.synopsis}")
        if self.theme:
            parts.append(f"\n主题：{self.theme}")
        if self.plot_threads:
            parts.append("\n## 情节线")
            for t in self.plot_threads:
                parts.append(f"- [{t.thread_type}] {t.name}: {t.description}")
        return "\n".join(parts)

    def get_chapter_context(self, chapter_num: int, window: int = 3) -> str:
        """获取指定章节的上下文（前后 window 章的概要）"""
        parts = []
        start = max(0, chapter_num - 1 - window)
        end = min(len(self.chapters), chapter_num + window)
        for ch in self.chapters[start:end]:
            marker = "【当前】" if ch.chapter_number == chapter_num else ""
            parts.append(f"第{ch.chapter_number}章 {ch.title}{marker}: {ch.summary}")
        return "\n".join(parts)
