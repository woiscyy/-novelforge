"""流程编排器 - 协调多 Agent 协作"""

from ..config import Config
from ..agents.world_builder import WorldBuilderAgent
from ..agents.character_architect import CharacterArchitectAgent
from ..agents.plot_designer import PlotDesignerAgent
from ..agents.chapter_writer import ChapterWriterAgent
from ..agents.editor import EditorAgent
from ..agents.consistency_guard import ConsistencyGuardAgent
from ..utils.file_io import FileManager
from .context_manager import ContextManager


class PipelineOrchestrator:
    """流程编排器

    核心职责：
    1. 协调 6 个 Agent 按正确顺序执行
    2. 管理 Agent 之间的数据流
    3. 维护长链推理的上下文传递
    4. 处理异常和重试
    """

    def __init__(self, config: Config):
        self.config = config
        self.llm = config.get_llm_client()
        self.file_manager = FileManager(config.output_dir)
        self.context = ContextManager()

        # 初始化所有 Agent
        self.world_builder = WorldBuilderAgent(self.llm)
        self.character_architect = CharacterArchitectAgent(self.llm)
        self.plot_designer = PlotDesignerAgent(self.llm)
        self.chapter_writer = ChapterWriterAgent(self.llm)
        self.editor = EditorAgent(self.llm)
        self.consistency_guard = ConsistencyGuardAgent(self.llm)

    def run_full_pipeline(self, title: str, genre: str, keywords: str = "",
                          total_chapters: int = 10, words_per_chapter: int = 3000):
        """运行完整创作流水线"""
        print(f"\n{'='*60}")
        print(f"  NovelForge 开始创作：{title}")
        print(f"  类型：{genre} | 章节数：{total_chapters} | 每章字数：{words_per_chapter}")
        print(f"{'='*60}\n")

        # 阶段1：世界观构建
        print("【阶段1/6】世界观构建...")
        world = self.world_builder.execute(title=title, genre=genre, keywords=keywords)
        self.file_manager.save_world(world)
        self.context.set_world(world)
        print(f"  ✓ 世界观：{world.name}\n")

        # 阶段2：角色设计
        print("【阶段2/6】角色设计...")
        characters = self.character_architect.execute(world=world, title=title)
        self.file_manager.save_characters(characters)
        self.context.set_characters(characters)
        print(f"  ✓ 角色：{', '.join(c.name for c in characters)}\n")

        # 阶段3：情节架构
        print("【阶段3/6】情节架构...")
        plot = self.plot_designer.execute(
            world=world, characters=characters,
            title=title, total_chapters=total_chapters
        )
        self.file_manager.save_plot(plot)
        self.context.set_plot(plot)
        print(f"  ✓ 情节线：{len(plot.plot_threads)} 条，伏笔：{len(plot.foreshadowings)} 个\n")

        # 阶段4：章节循环写作
        print("【阶段4/6】章节写作...")
        self._write_chapters(total_chapters, words_per_chapter)
        print()

        # 阶段5：一致性检查
        print("【阶段5/6】一致性检查...")
        chapters = self.file_manager.load_all_chapters()
        report = self.consistency_guard.execute(
            world=world, characters=characters,
            plot=plot, chapters=chapters
        )
        self.file_manager.save_consistency_report(report)
        print("  ✓ 一致性报告已生成\n")

        # 阶段6：编辑润色
        print("【阶段6/6】编辑润色...")
        self._polish_chapters(plot)
        print()

        print(f"{'='*60}")
        print(f"  创作完成！输出目录：{self.config.output_dir}")
        print(f"{'='*60}")

    def _write_chapters(self, total_chapters: int, words_per_chapter: int):
        """逐章写作（长链推理：维护章节间状态传递）"""
        for chapter_num in range(1, total_chapters + 1):
            # 获取前文摘要（状态传递）
            previous_summary = self.context.get_previous_summary(chapter_num)

            # 写作章节
            content = self.chapter_writer.execute(
                chapter_num=chapter_num,
                world=self.context.world,
                characters=self.context.characters,
                plot=self.context.plot,
                previous_summary=previous_summary,
                words=words_per_chapter,
            )

            # 保存章节
            self.file_manager.save_chapter(chapter_num, content)

            # 更新上下文（状态传递给下一章）
            self.context.add_chapter(chapter_num, content)

            print(f"  ✓ 第 {chapter_num}/{total_chapters} 章完成")

    def _polish_chapters(self, plot):
        """润色所有章节"""
        chapters = self.file_manager.load_all_chapters()
        for chapter_num, content in chapters.items():
            # 获取章节氛围
            mood = ""
            for ch in plot.chapters:
                if ch.chapter_number == chapter_num:
                    mood = ch.mood
                    break

            polished = self.editor.execute(
                chapter_num=chapter_num,
                chapter_content=content,
                mood=mood,
                characters=self.context.characters,
            )

            self.file_manager.save_final_chapter(chapter_num, polished)
            print(f"  ✓ 第 {chapter_num} 章润色完成")

    # ---- 单步执行方法 ----

    def run_world(self, title: str, genre: str, keywords: str = ""):
        """仅执行世界观构建"""
        world = self.world_builder.execute(title=title, genre=genre, keywords=keywords)
        self.file_manager.save_world(world)
        self.context.set_world(world)
        return world

    def run_characters(self, count: int = 4):
        """仅执行角色设计"""
        world = self.file_manager.load_world()
        if not world:
            raise ValueError("请先执行世界观构建（novelforge world）")
        self.context.set_world(world)

        characters = self.character_architect.execute(world=world, title=world.name, count=count)
        self.file_manager.save_characters(characters)
        self.context.set_characters(characters)
        return characters

    def run_plot(self, total_chapters: int = 20):
        """仅执行情节架构"""
        world = self.file_manager.load_world()
        characters = self.file_manager.load_characters()
        if not world or not characters:
            raise ValueError("请先执行世界观构建和角色设计")
        self.context.set_world(world)
        self.context.set_characters(characters)

        plot = self.plot_designer.execute(
            world=world, characters=characters,
            title=world.name, total_chapters=total_chapters
        )
        self.file_manager.save_plot(plot)
        self.context.set_plot(plot)
        return plot

    def run_write(self, from_chapter: int = 1, to_chapter: int | None = None,
                  words: int = 3000):
        """执行章节写作"""
        world = self.file_manager.load_world()
        characters = self.file_manager.load_characters()
        plot = self.file_manager.load_plot()
        if not all([world, characters, plot]):
            raise ValueError("请先执行世界观构建、角色设计和情节架构")
        self.context.set_world(world)
        self.context.set_characters(characters)
        self.context.set_plot(plot)

        # 加载已有章节
        existing = self.file_manager.load_all_chapters()
        for num, content in existing.items():
            self.context.add_chapter(num, content)

        if to_chapter is None:
            to_chapter = len(plot.chapters)

        for chapter_num in range(from_chapter, to_chapter + 1):
            previous_summary = self.context.get_previous_summary(chapter_num)
            content = self.chapter_writer.execute(
                chapter_num=chapter_num,
                world=self.context.world,
                characters=self.context.characters,
                plot=self.context.plot,
                previous_summary=previous_summary,
                words=words,
            )
            self.file_manager.save_chapter(chapter_num, content)
            self.context.add_chapter(chapter_num, content)
            print(f"  ✓ 第 {chapter_num} 章完成")

    def run_check(self):
        """执行一致性检查"""
        world = self.file_manager.load_world()
        characters = self.file_manager.load_characters()
        plot = self.file_manager.load_plot()
        chapters = self.file_manager.load_all_chapters()
        if not all([world, characters, plot]):
            raise ValueError("请先完成前置步骤")

        report = self.consistency_guard.execute(
            world=world, characters=characters,
            plot=plot, chapters=chapters
        )
        self.file_manager.save_consistency_report(report)
        return report

    def run_polish(self):
        """执行编辑润色"""
        plot = self.file_manager.load_plot()
        characters = self.file_manager.load_characters()
        chapters = self.file_manager.load_all_chapters()
        if not plot or not chapters:
            raise ValueError("请先完成章节写作")

        for chapter_num, content in chapters.items():
            mood = ""
            for ch in plot.chapters:
                if ch.chapter_number == chapter_num:
                    mood = ch.mood
                    break
            polished = self.editor.execute(
                chapter_num=chapter_num,
                chapter_content=content,
                mood=mood,
                characters=characters,
            )
            self.file_manager.save_final_chapter(chapter_num, polished)
            print(f"  ✓ 第 {chapter_num} 章润色完成")
