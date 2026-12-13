import os
import sys

from pypresence import baseclient, utils

from src.logger import app_logger

WINDOWS_PIPE_DIR = r'\\?\pipe'
IPC_PREFIX = 'discord-ipc-'

_original_get_ipc_path = utils.get_ipc_path


def _pipe_index(name: str) -> int | None:
    if not name.startswith(IPC_PREFIX):
        return None
    suffix = name.removeprefix(IPC_PREFIX)
    if not suffix.isdigit():
        return None
    return int(suffix)


def _enumerate_ipc_path(pipe: int | None = None) -> str | None:
    candidates: list[tuple[int, str]] = []
    try:
        for entry in os.scandir(WINDOWS_PIPE_DIR):
            index = _pipe_index(entry.name)
            if index is None:
                continue
            if pipe is not None and index != pipe:
                continue
            candidates.append((index, entry.path))
    except OSError as error:
        app_logger.debug(f'Discord IPC enumeration failed -> {error}')
        return None
    if not candidates:
        return None
    return min(candidates)[1]


def get_ipc_path(pipe: int | None = None) -> str | None:
    """Resolve Discord's IPC endpoint.

    Keep pypresence's original probe first so Electron Discord's
    multi-instance pipe keeps working, including its stale-pipe handling.

    Discord Phoenix's single-instance pipe makes that probe fail with
    ERROR_PIPE_BUSY (WinError 231). In that case enumerate the pipe
    directory and let the ProactorEventLoop open the pipe directly.
    """
    if sys.platform != 'win32':
        return _original_get_ipc_path(pipe)

    try:
        original_path = _original_get_ipc_path(pipe)
    except OSError as error:
        app_logger.debug(f'Discord IPC probe failed -> {error}')
        original_path = None
    if original_path is not None:
        return original_path

    return _enumerate_ipc_path(pipe)


def patch_pypresence() -> None:
    """Make pypresence use the Phoenix-compatible IPC resolver."""
    if sys.platform != 'win32':
        return
    baseclient.get_ipc_path = get_ipc_path
    utils.get_ipc_path = get_ipc_path
