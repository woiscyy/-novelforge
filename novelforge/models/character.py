"""角色数据模型"""

from pydantic import BaseModel, Field


class CharacterRelation(BaseModel):
    """角色关系"""

    target: str = Field(description="目标角色名")
    relation_type: str = Field(description="关系类型（朋友/敌人/恋人/师徒等）")
    description: str = Field(default="", description="关系描述")


class CharacterArc(BaseModel):
    """角色成长弧线"""

    start_state: str = Field(description="初始状态")
    key_turning_points: list[str] = Field(default_factory=list, description="关键转折点")
    end_state: str = Field(description="最终状态")


class Character(BaseModel):
    """角色档案"""

    name: str = Field(description="角色名")
    role: str = Field(default="配角", description="角色定位（主角/配角/反派/路人）")
    age: str = Field(default="", description="年龄")
    gender: str = Field(default="", description="性别")
    appearance: str = Field(default="", description="外貌特征")
    personality: str = Field(default="", description="性格特点")
    background: str = Field(default="", description="背景故事")
    motivation: str = Field(default="", description="动机/目标")
    skills: list[str] = Field(default_factory=list, description="技能/能力")
    weaknesses: list[str] = Field(default_factory=list, description="弱点/缺陷")
    speech_style: str = Field(default="", description="说话风格/口头禅")
    relations: list[CharacterRelation] = Field(default_factory=list, description="角色关系")
    arc: CharacterArc | None = Field(default=None, description="角色弧线")

    def to_context(self) -> str:
        """转换为 LLM 上下文文本"""
        parts = [f"# 角色：{self.name}", f"定位：{self.role}"]
        if self.age:
            parts.append(f"年龄：{self.age}")
        if self.gender:
            parts.append(f"性别：{self.gender}")
        if self.appearance:
            parts.append(f"外貌：{self.appearance}")
        if self.personality:
            parts.append(f"性格：{self.personality}")
        if self.background:
            parts.append(f"背景：{self.background}")
        if self.motivation:
            parts.append(f"动机：{self.motivation}")
        if self.skills:
            parts.append(f"技能：{', '.join(self.skills)}")
        if self.weaknesses:
            parts.append(f"弱点：{', '.join(self.weaknesses)}")
        if self.speech_style:
            parts.append(f"说话风格：{self.speech_style}")
        if self.relations:
            parts.append("关系：")
            for r in self.relations:
                parts.append(f"  - {r.target}（{r.relation_type}）：{r.description}")
        return "\n".join(parts)
