from setuptools import setup, find_packages

setup(
    name="dotarch",
    version="0.1.0",
    description="Smart Arch Linux dotfiles manager with environment profiles, GPG secrets, and hooks.",
    author="hiimhermes-self",
    url="https://github.com/hiimhermes-self/dotarch",
    packages=find_packages(),
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "dotarch=dotarch.__main__:main",
        ],
    },
    extras_require={
        "dev": ["pytest>=7.0", "pytest-cov>=4.0"],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
    ],
)
