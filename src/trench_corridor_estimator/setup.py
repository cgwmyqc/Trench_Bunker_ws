from setuptools import setup

package_name = "trench_corridor_estimator"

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
    description="Adaptive local corridor estimator from collision cloud.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "trench_corridor_estimator_node = trench_corridor_estimator.trench_corridor_estimator_node:main",
        ],
    },
)
