"""文件读写工具"""

import json
from pathlib import Path
from ..models.world import WorldSetting
from ..models.character import Character
from ..models.plot import PlotOutline


class FileManager:
    """项目文件管理器"""

    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "chapters").mkdir(exist_ok=True)
        (self.output_dir / "final").mkdir(exist_ok=True)

    # ---- 世界观 ----
    def save_world(self, world: WorldSetting):
        path = self.output_dir / "world_bible.json"
        path.write_text(world.model_dump_json(indent=2), encoding="utf-8")

    def load_world(self) -> WorldSetting | None:
        path = self.output_dir / "world_bible.json"
        if path.exists():
            return WorldSetting.model_validate_json(path.read_text(encoding="utf-8"))
        return None

    # ---- 角色 ----
    def save_characters(self, characters: list[Character]):
        path = self.output_dir / "characters.json"
        data = [c.model_dump() for c in characters]
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load_characters(self) -> list[Character]:
        path = self.output_dir / "characters.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return [Character(**c) for c in data]
        return []

    # ---- 情节 ----
    def save_plot(self, plot: PlotOutline):
        path = self.output_dir / "plot_outline.json"
        path.write_text(plot.model_dump_json(indent=2), encoding="utf-8")

    def load_plot(self) -> PlotOutline | None:
        path = self.output_dir / "plot_outline.json"
        if path.exists():
            return PlotOutline.model_validate_json(path.read_text(encoding="utf-8"))
        return None

    # ---- 章节 ----
    def save_chapter(self, chapter_num: int, content: str):
        path = self.output_dir / "chapters" / f"chapter_{chapter_num:03d}.md"
        path.write_text(content, encoding="utf-8")

    def load_chapter(self, chapter_num: int) -> str | None:
        path = self.output_dir / "chapters" / f"chapter_{chapter_num:03d}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return None

    def load_all_chapters(self) -> dict[int, str]:
        chapters = {}
        chapter_dir = self.output_dir / "chapters"
        for f in sorted(chapter_dir.glob("chapter_*.md")):
            num = int(f.stem.split("_")[1])
            chapters[num] = f.read_text(encoding="utf-8")
        return chapters

    # ---- 一致性报告 ----
    def save_consistency_report(self, report: str):
        path = self.output_dir / "consistency_report.md"
        path.write_text(report, encoding="utf-8")

    # ---- 最终稿 ----
    def save_final_chapter(self, chapter_num: int, content: str):
        path = self.output_dir / "final" / f"chapter_{chapter_num:03d}.md"
        path.write_text(content, encoding="utf-8")
