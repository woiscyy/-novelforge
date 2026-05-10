"""NovelForge CLI - 命令行入口"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from pathlib import Path

from .config import Config
from .pipeline.orchestrator import PipelineOrchestrator

app = typer.Typer(
    name="novelforge",
    help="NovelForge - AI 多 Agent 小说创作系统",
    add_completion=False,
)
console = Console()


def get_config(config_path: str = "config.yaml") -> Config:
    """获取配置"""
    return Config(config_path)


def get_orchestrator(config: Config) -> PipelineOrchestrator:
    """获取流程编排器"""
    return PipelineOrchestrator(config)


@app.command()
def init(
    title: str = typer.Option(..., "--title", "-t", help="小说标题"),
    genre: str = typer.Option(..., "--genre", "-g", help="小说类型（科幻/奇幻/言情等）"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """初始化小说项目"""
    config = get_config(config_path)
    config.update_project(title=title, genre=genre)

    console.print(Panel.fit(
        f"[bold green]项目初始化完成[/bold green]\n\n"
        f"标题：{title}\n"
        f"类型：{genre}\n"
        f"配置文件：{config_path}\n\n"
        f"[dim]下一步：运行 novelforge world 构建世界观[/dim]",
        title="NovelForge",
    ))


@app.command()
def world(
    keywords: str = typer.Option("", "--keywords", "-k", help="灵感/关键词"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """构建世界观"""
    config = get_config(config_path)
    project = config.project

    if not project.get("title") or not project.get("genre"):
        console.print("[red]请先运行 novelforge init 初始化项目[/red]")
        raise typer.Exit(1)

    orchestrator = get_orchestrator(config)
    world = orchestrator.run_world(
        title=project["title"],
        genre=project["genre"],
        keywords=keywords,
    )

    console.print(Panel.fit(
        f"[bold green]世界观构建完成[/bold green]\n\n"
        f"世界名称：{world.name}\n"
        f"概述：{world.overview[:100]}...",
        title="WorldBuilder Agent",
    ))


@app.command()
def chars(
    count: int = typer.Option(4, "--count", "-n", help="角色数量"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """设计角色"""
    config = get_config(config_path)
    orchestrator = get_orchestrator(config)

    try:
        characters = orchestrator.run_characters(count=count)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    table = Table(title="CharacterArchitect Agent - 角色设计完成")
    table.add_column("角色名", style="cyan")
    table.add_column("定位", style="green")
    table.add_column("性格", style="yellow")
    table.add_column("动机", style="magenta")

    for char in characters:
        table.add_row(char.name, char.role, char.personality[:20], char.motivation[:20])

    console.print(table)


@app.command()
def plot(
    chapters: int = typer.Option(20, "--chapters", "-n", help="总章节数"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """设计情节大纲"""
    config = get_config(config_path)
    orchestrator = get_orchestrator(config)

    try:
        plot = orchestrator.run_plot(total_chapters=chapters)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    console.print(Panel.fit(
        f"[bold green]情节架构完成[/bold green]\n\n"
        f"标题：{plot.title}\n"
        f"章节数：{len(plot.chapters)}\n"
        f"情节线：{len(plot.plot_threads)} 条\n"
        f"伏笔：{len(plot.foreshadowings)} 个\n\n"
        f"梗概：{plot.synopsis[:150]}...",
        title="PlotDesigner Agent",
    ))


@app.command()
def write(
    from_chapter: int = typer.Option(1, "--from", "-f", help="起始章节"),
    to_chapter: int = typer.Option(None, "--to", "-t", help="结束章节"),
    words: int = typer.Option(3000, "--words", "-w", help="每章目标字数"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """写作章节"""
    config = get_config(config_path)
    orchestrator = get_orchestrator(config)

    try:
        orchestrator.run_write(from_chapter=from_chapter, to_chapter=to_chapter, words=words)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    console.print("[bold green]章节写作完成[/bold green]")


@app.command("check")
def check_cmd(
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """一致性检查"""
    config = get_config(config_path)
    orchestrator = get_orchestrator(config)

    try:
        report = orchestrator.run_check()
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    console.print(Panel.fit(
        f"[bold green]一致性检查完成[/bold green]\n\n"
        f"{report[:300]}...",
        title="ConsistencyGuard Agent",
    ))


@app.command()
def polish(
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """编辑润色"""
    config = get_config(config_path)
    orchestrator = get_orchestrator(config)

    try:
        orchestrator.run_polish()
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    console.print("[bold green]编辑润色完成[/bold green]")


@app.command()
def create(
    title: str = typer.Option(..., "--title", "-t", help="小说标题"),
    genre: str = typer.Option(..., "--genre", "-g", help="小说类型"),
    keywords: str = typer.Option("", "--keywords", "-k", help="灵感/关键词"),
    chapters: int = typer.Option(10, "--chapters", "-n", help="总章节数"),
    words: int = typer.Option(3000, "--words", "-w", help="每章目标字数"),
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """一键全流程创作"""
    config = get_config(config_path)
    config.update_project(title=title, genre=genre)
    orchestrator = get_orchestrator(config)

    orchestrator.run_full_pipeline(
        title=title,
        genre=genre,
        keywords=keywords,
        total_chapters=chapters,
        words_per_chapter=words,
    )


@app.command()
def status(
    config_path: str = typer.Option("config.yaml", "--config", "-c", help="配置文件路径"),
):
    """查看项目状态"""
    config = get_config(config_path)
    project = config.project
    output_dir = Path(config.output_dir)

    table = Table(title="NovelForge 项目状态")
    table.add_column("项目", style="cyan")
    table.add_column("状态", style="green")
    table.add_column("详情", style="yellow")

    table.add_row("标题", project.get("title", "未设置"), "")
    table.add_row("类型", project.get("genre", "未设置"), "")

    # 检查各阶段文件
    world_file = output_dir / "world_bible.json"
    table.add_row("世界观", "✓ 已完成" if world_file.exists() else "✗ 未完成", "")

    char_file = output_dir / "characters.json"
    table.add_row("角色", "✓ 已完成" if char_file.exists() else "✗ 未完成", "")

    plot_file = output_dir / "plot_outline.json"
    table.add_row("情节", "✓ 已完成" if plot_file.exists() else "✗ 未完成", "")

    chapter_dir = output_dir / "chapters"
    if chapter_dir.exists():
        chapter_count = len(list(chapter_dir.glob("chapter_*.md")))
        table.add_row("章节", f"✓ {chapter_count} 章已完成", "")
    else:
        table.add_row("章节", "✗ 未开始", "")

    final_dir = output_dir / "final"
    if final_dir.exists():
        final_count = len(list(final_dir.glob("chapter_*.md")))
        table.add_row("终稿", f"✓ {final_count} 章已润色", "")
    else:
        table.add_row("终稿", "✗ 未润色", "")

    console.print(table)


if __name__ == "__main__":
    app()
