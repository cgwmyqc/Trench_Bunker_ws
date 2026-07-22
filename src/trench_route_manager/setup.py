from setuptools import setup

package_name = "trench_route_manager"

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
    description="Route graph, waypoint sequencing, and mission state manager.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "trench_route_manager_node = trench_route_manager.trench_route_manager_node:main",
            "route_teach_node = trench_route_manager.route_teach_node:main",
        ],
    },
)
