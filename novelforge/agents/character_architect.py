"""角色设计 Agent"""

from .base import BaseAgent
from ..models.world import WorldSetting
from ..models.character import Character, CharacterRelation, CharacterArc


class CharacterArchitectAgent(BaseAgent):
    """角色设计 Agent - 负责创建立体的角色档案"""

    def execute(self, world: WorldSetting, title: str, count: int = 4) -> list[Character]:
        """设计角色"""
        self.log(f"开始设计角色（目标 {count} 个）")

        user_prompt = self.prompts.CHARACTER_ARCHITECT_USER.format(
            world_context=world.to_context(),
            title=title,
            count=count,
        )

        data = self.llm.chat_json(
            self.prompts.CHARACTER_ARCHITECT_SYSTEM,
            user_prompt,
            temperature=0.85,
        )

        # 解析为数据模型
        characters = self._parse_characters(data if isinstance(data, list) else data.get("characters", []))
        self.log(f"角色设计完成：{len(characters)} 个角色")
        return characters

    def _parse_characters(self, data: list[dict]) -> list[Character]:
        """解析 JSON 为 Character 列表"""
        characters = []
        for item in data:
            relations = []
            for r in item.get("relations", []):
                relations.append(CharacterRelation(
                    target=r.get("target", ""),
                    relation_type=r.get("relation_type", ""),
                    description=r.get("description", ""),
                ))

            arc = None
            if item.get("arc"):
                a = item["arc"]
                arc = CharacterArc(
                    start_state=a.get("start_state", ""),
                    key_turning_points=a.get("key_turning_points", []),
                    end_state=a.get("end_state", ""),
                )

            characters.append(Character(
                name=item.get("name", ""),
                role=item.get("role", "配角"),
                age=item.get("age", ""),
                gender=item.get("gender", ""),
                appearance=item.get("appearance", ""),
                personality=item.get("personality", ""),
                background=item.get("background", ""),
                motivation=item.get("motivation", ""),
                skills=item.get("skills", []),
                weaknesses=item.get("weaknesses", []),
                speech_style=item.get("speech_style", ""),
                relations=relations,
                arc=arc,
            ))
        return characters
