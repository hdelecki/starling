from setuptools import setup, find_packages

setup(
    name='starling',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        "numpy",
        "scipy",
        "astropy",
        "tqdm",
        "photutils",
        "picamera2",
        "adafruit-circuitpython-servokit",
        "matplotlib",
        "typer"     
    ],
    author='Harrison Delecki',
    author_email='hdelecki@gmail.com',
    description='A description of your package',
    long_description=open('README.md').read(),
    #url='https://github.com/yourusername/starling',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.9',
    entry_points={
        'console_scripts': [
            'starling=starling.cli:app',
        ],
    },
)