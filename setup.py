from setuptools import setup

setup(
    name="picosim",
    version="0.1.0",
    package_dir={'': 'picosim'},
    install_requires=["pyproj",
                      "fastapi",
                        "uvicorn",
                        "PyYAML",
                        "python-multipart",
                        "pyproj",
                        "colorlog",],
    extras_require={},
    entry_points={}
)