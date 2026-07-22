from setuptools import setup

package_name = "trench_pointcloud_preprocessor"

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
    description="Point cloud crop and collision cloud preprocessing.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "trench_pointcloud_preprocessor_node = trench_pointcloud_preprocessor.trench_pointcloud_preprocessor_node:main",
            "livox_custom_to_pointcloud2_node = trench_pointcloud_preprocessor.livox_custom_to_pointcloud2_node:main",
        ],
    },
)
