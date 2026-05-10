"""世界观构建 Agent"""

from .base import BaseAgent
from ..models.world import WorldSetting, MagicSystem, Geography, History


class WorldBuilderAgent(BaseAgent):
    """世界观构建 Agent - 负责生成完整的世界设定"""

    def execute(self, title: str, genre: str, keywords: str = "") -> WorldSetting:
        """构建世界观"""
        self.log(f"开始构建世界观：{title}（{genre}）")

        user_prompt = self.prompts.WORLD_BUILDER_USER.format(
            title=title, genre=genre, keywords=keywords or "无"
        )

        data = self.llm.chat_json(
            self.prompts.WORLD_BUILDER_SYSTEM,
            user_prompt,
            temperature=0.9,  # 世界观构建需要更多创造性
        )

        # 解析为数据模型
        world = self._parse_world(data, title, genre)
        self.log(f"世界观构建完成：{world.name}")
        return world

    def _parse_world(self, data: dict, title: str, genre: str) -> WorldSetting:
        """解析 JSON 为 WorldSetting"""
        magic_system = None
        if data.get("magic_system"):
            ms = data["magic_system"]
            magic_system = MagicSystem(
                name=ms.get("name", ""),
                rules=ms.get("rules", []),
                limitations=ms.get("limitations", []),
            )

        geo = data.get("geography", {})
        geography = Geography(
            regions=geo.get("regions", []),
            landmarks=geo.get("landmarks", []),
        )

        hist = data.get("history", {})
        history = History(
            eras=hist.get("eras", []),
            major_events=hist.get("major_events", []),
        )

        return WorldSetting(
            name=data.get("name", title),
            genre=genre,
            era=data.get("era", ""),
            overview=data.get("overview", ""),
            magic_system=magic_system,
            geography=geography,
            history=history,
            factions=data.get("factions", []),
            rules=data.get("rules", []),
        )
