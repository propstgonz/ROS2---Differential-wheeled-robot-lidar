from glob import glob

from setuptools import setup

setup(
    name='diffbot',
    version='0.0.1',
    packages=['diffbot'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/diffbot']),
        ('share/diffbot', ['package.xml']),
        *[(f'share/diffbot/{d}', glob(f'{d}/*')) for d in ('config', 'launch', 'urdf', 'worlds')],
    ],
    install_requires=['setuptools'],
    entry_points={'console_scripts': ['avoid = diffbot.avoid:main']},
)
