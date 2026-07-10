"""Build backend wrapper that makes uv editable sync install real package files.

Some local Python installations do not process editable-install ``.pth`` files
reliably. For this command-line tool, a regular wheel install is preferable to
an editable path shim, so ``build_editable`` delegates to the normal wheel build.
"""

from setuptools import build_meta as _setuptools_build_meta

get_requires_for_build_wheel = _setuptools_build_meta.get_requires_for_build_wheel
prepare_metadata_for_build_wheel = _setuptools_build_meta.prepare_metadata_for_build_wheel
build_wheel = _setuptools_build_meta.build_wheel


def get_requires_for_build_editable(config_settings=None):
    return _setuptools_build_meta.get_requires_for_build_wheel(config_settings)


def prepare_metadata_for_build_editable(
    metadata_directory, config_settings=None
):
    return _setuptools_build_meta.prepare_metadata_for_build_wheel(
        metadata_directory, config_settings
    )


def build_editable(
    wheel_directory, config_settings=None, metadata_directory=None
):
    return _setuptools_build_meta.build_wheel(
        wheel_directory, config_settings, metadata_directory
    )
