from setuptools import setup, find_packages

setup(
    name="morph_api",
    version="0.1.0",
    description="A Python-based, Config-Driven API Framework with Minimal Setup.",
    packages=find_packages(),
    install_requires=[
        "fastapi",
        "uvicorn",
        "asyncpg",
        "sqlalchemy",
        "pydantic",
        "pydantic-settings",
        "pyyaml",
        "click",
        "loguru",
        "slowapi",
        "python-jose[cryptography]",
        "passlib[bcrypt]",
        "python-dotenv",
        "python-multipart",
        "uvloop",
        "httpx",
        "jinja2",
        "redis",
        "greenlet",
    ],
    extras_require={
        "dev": [
            "pytest",
            "pytest-asyncio",
            "httpx",
        ]
    },
    entry_points={
        "console_scripts": [
            "morph-cli=morph_api.tools.cli:cli",
        ],
    },
    python_requires=">=3.8",
)
