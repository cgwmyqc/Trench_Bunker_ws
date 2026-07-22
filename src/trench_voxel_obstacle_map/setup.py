from setuptools import setup

package_name = "trench_voxel_obstacle_map"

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
    description="Local voxel obstacle map for trench robot debugging and collision checks.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "trench_voxel_obstacle_map_node = trench_voxel_obstacle_map.trench_voxel_obstacle_map_node:main",
        ],
    },
)
