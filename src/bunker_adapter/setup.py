from setuptools import setup

package_name = "bunker_adapter"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="trench_robot",
    maintainer_email="trench_robot@example.com",
    description="Safety-gated command adapter for AgileX BUNKER bases.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "bunker_adapter_node = bunker_adapter.bunker_adapter_node:main",
        ],
    },
)
