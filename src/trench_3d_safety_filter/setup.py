from setuptools import setup

package_name = "trench_3d_safety_filter"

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
    description="Final fail-safe velocity filter for 3D obstacle and localization safety.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "trench_3d_safety_filter_node = trench_3d_safety_filter.trench_3d_safety_filter_node:main",
        ],
    },
)
