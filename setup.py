from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="diocesan-persona-builder",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A CLI tool for generating diocesan personas using O*NET data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/diocesan-persona-builder",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.13",
    ],
    # Tested on 3.13 only. 3.11 is the floor because requirements.txt pins
    # pandas 3.x; the code itself needs 3.9+ (built-in generics in annotations).
    python_requires=">=3.11",
    # Lower bounds are the oldest versions verified to pass the suite (2026-12-03);
    # requirements.txt pins the newest verified versions.
    install_requires=[
        "click>=8.2.1",
        "pydantic>=2.11.5",
        "pydantic-settings>=2.9.1",
        "jinja2>=3.1.6",
        "requests>=2.32.4",
        "tenacity>=9.1.2",
        "pandas>=2.3.0",
        "python-dotenv>=1.1.0",
        "openai>=1.75.0",  # was missing: cli.py and technology_filter.py import it at load
        "rich>=13.9.4",
        # Declared since the first commit but never imported (checked 2026-12-03).
        "crewai>=0.1.0",
        "pydantic-ai>=0.0.1",
    ],
    entry_points={
        "console_scripts": [
            "diocesan-persona-builder=diocesan_persona_builder.cli:cli",
            "dpbuilder=diocesan_persona_builder.cli:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "diocesan_persona_builder": ["../../templates/*.j2"],
    },
)