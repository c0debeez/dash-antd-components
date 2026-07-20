import io
import json

from setuptools import setup

with open("package.json") as f:
    package = json.load(f)

distribution_name = package["name"]
package_name = "dash_antd_components"

setup(
    name=distribution_name,
    version=package["version"],
    author=package["author"],
    packages=[package_name],
    include_package_data=True,
    exclude_package_data={package_name: ["*.map"]},
    license=package["license"],
    description=package.get("description", package_name),
    long_description=io.open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    install_requires=["dash>=3.0.0", "typing-extensions>=4.1.0"],
    classifiers=[
        "Framework :: Dash",
    ],
)
