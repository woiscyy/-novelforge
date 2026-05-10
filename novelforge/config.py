"""配置管理"""

from pathlib import Path
import yaml
from .llm import LLMClient


class Config:
    """NovelForge 配置"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self._data = self._load()

    def _load(self) -> dict:
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def save(self):
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(self._data, f, allow_unicode=True, default_flow_style=False)

    @property
    def api(self) -> dict:
        return self._data.get("api", {})

    @property
    def project(self) -> dict:
        return self._data.get("project", {})

    @property
    def output_dir(self) -> str:
        return self._data.get("output", {}).get("dir", "output")

    def get_llm_client(self) -> LLMClient:
        """创建 LLM 客户端"""
        api_cfg = self.api
        return LLMClient(
            base_url=api_cfg.get("base_url", "https://api.openai.com/v1"),
            api_key=api_cfg.get("api_key", ""),
            model=api_cfg.get("model", "gpt-4o"),
            temperature=api_cfg.get("temperature", 0.8),
            max_tokens=api_cfg.get("max_tokens", 4000),
        )

    def update_project(self, **kwargs):
        """更新项目配置"""
        if "project" not in self._data:
            self._data["project"] = {}
        self._data["project"].update(kwargs)
        self.save()
