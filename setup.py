from setuptools import setup

package_name = 'ttup_pi'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='rayhq',
    description='TTUP robot bridge for Raspberry Pi',
    entry_points={
        'console_scripts': [
            'esp_bridge = ttup_pi.esp_bridge:main',
            'line_follower = ttup_pi.line_follower:main',
        ],
    },
)
