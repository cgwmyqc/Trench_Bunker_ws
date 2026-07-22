from setuptools import setup

package_name = "llm_localization_bridge"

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
    description="Bridge Lightning-LM localization TF into trench robot localization topics.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "llm_localization_bridge_node = llm_localization_bridge.llm_localization_bridge_node:main",
        ],
    },
)
