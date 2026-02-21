from setuptools import find_packages, setup

package_name = 'tag_detector'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='lokesh',
    maintainer_email='lokesh@todo.todo',
    description='APRILTag detection node',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'apriltag_detector = tag_detector.apriltag_detector:main'
        ],
    },
)

