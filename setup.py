from setuptools import find_packages, setup

setup(
    name='log_anomaly_detection',
    version='0.0.1',
    author='Ruthless',
    packages=find_packages(),
    install_requires=['fastapi', 'scikit-learn', 'pandas', 'supabase']
)