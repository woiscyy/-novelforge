"""世界观数据模型"""

from pydantic import BaseModel, Field


class MagicSystem(BaseModel):
    """魔法/超自然体系"""

    name: str = Field(description="体系名称")
    rules: list[str] = Field(default_factory=list, description="核心规则")
    limitations: list[str] = Field(default_factory=list, description="限制条件")


class Geography(BaseModel):
    """地理环境"""

    regions: list[dict] = Field(default_factory=list, description="地区列表")
    landmarks: list[str] = Field(default_factory=list, description="重要地标")


class History(BaseModel):
    """历史背景"""

    eras: list[dict] = Field(default_factory=list, description="历史时期")
    major_events: list[str] = Field(default_factory=list, description="重大事件")


class WorldSetting(BaseModel):
    """世界观设定"""

    name: str = Field(description="世界名称")
    genre: str = Field(description="小说类型")
    era: str = Field(default="", description="时代背景")
    overview: str = Field(default="", description="世界观概述")
    magic_system: MagicSystem | None = Field(default=None, description="魔法体系")
    geography: Geography = Field(default_factory=Geography, description="地理环境")
    history: History = Field(default_factory=History, description="历史背景")
    factions: list[dict] = Field(default_factory=list, description="势力/阵营")
    rules: list[str] = Field(default_factory=list, description="世界运行规则")

    def to_context(self) -> str:
        """转换为 LLM 上下文文本"""
        parts = [f"# 世界观：{self.name}", f"类型：{self.genre}"]
        if self.era:
            parts.append(f"时代：{self.era}")
        if self.overview:
            parts.append(f"\n## 概述\n{self.overview}")
        if self.magic_system:
            parts.append(f"\n## {self.magic_system.name}")
            for rule in self.magic_system.rules:
                parts.append(f"- {rule}")
        if self.factions:
            parts.append("\n## 势力")
            for f in self.factions:
                parts.append(f"- {f.get('name', '')}: {f.get('description', '')}")
        if self.rules:
            parts.append("\n## 世界规则")
            for r in self.rules:
                parts.append(f"- {r}")
        return "\n".join(parts)
