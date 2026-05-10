from setuptools import setup, find_packages

setup(
    name="novelforge",
    version="0.1.0",
    description="AI 多 Agent 小说创作系统",
    author="NovelForge",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "openai>=1.0.0",
        "pydantic>=2.0.0",
        "typer>=0.9.0",
        "rich>=13.0.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "novelforge=novelforge.cli:app",
        ],
    },
)
