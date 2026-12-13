import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.service import discord_ipc


def pipe_entry(name: str) -> SimpleNamespace:
    return SimpleNamespace(name=name, path=f'\\\\?\\pipe\\{name}')


class DiscordIpcPathTest(unittest.TestCase):

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_uses_original_resolver_when_it_finds_a_pipe(self) -> None:
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value='\\\\?\\pipe\\discord-ipc-0',
        ) as original, patch(
            'src.service.discord_ipc.os.scandir',
        ) as scandir:
            path = discord_ipc.get_ipc_path()
        self.assertEqual(path, '\\\\?\\pipe\\discord-ipc-0')
        original.assert_called_once_with(None)
        scandir.assert_not_called()

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_falls_back_when_original_resolver_returns_none(self) -> None:
        entries = [
            pipe_entry('discord-ipc-0'),
            pipe_entry('some-other-pipe'),
        ]
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value=None,
        ), patch(
            'src.service.discord_ipc.os.scandir', return_value=entries,
        ):
            path = discord_ipc.get_ipc_path()
        self.assertEqual(path, '\\\\?\\pipe\\discord-ipc-0')

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_falls_back_when_original_resolver_raises_oserror(self) -> None:
        entries = [pipe_entry('discord-ipc-0')]
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            side_effect=OSError(22, 'All pipe instances are busy'),
        ), patch(
            'src.service.discord_ipc.os.scandir', return_value=entries,
        ):
            path = discord_ipc.get_ipc_path()
        self.assertEqual(path, '\\\\?\\pipe\\discord-ipc-0')

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_prefers_lowest_pipe_index(self) -> None:
        entries = [
            pipe_entry('discord-ipc-10'),
            pipe_entry('discord-ipc-2'),
            pipe_entry('discord-ipc-0'),
        ]
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value=None,
        ), patch(
            'src.service.discord_ipc.os.scandir', return_value=entries,
        ):
            path = discord_ipc.get_ipc_path()
        self.assertEqual(path, '\\\\?\\pipe\\discord-ipc-0')

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_matches_exact_pipe_index(self) -> None:
        entries = [
            pipe_entry('discord-ipc-10'),
            pipe_entry('discord-ipc-1'),
        ]
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value=None,
        ), patch(
            'src.service.discord_ipc.os.scandir', return_value=entries,
        ):
            path = discord_ipc.get_ipc_path(1)
        self.assertEqual(path, '\\\\?\\pipe\\discord-ipc-1')

    @patch('src.service.discord_ipc.sys.platform', 'win32')
    def test_returns_none_when_pipe_dir_is_unreadable(self) -> None:
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value=None,
        ), patch(
            'src.service.discord_ipc.os.scandir',
            side_effect=OSError(5, 'Access denied'),
        ):
            path = discord_ipc.get_ipc_path()
        self.assertIsNone(path)

    @patch('src.service.discord_ipc.sys.platform', 'linux')
    def test_delegates_to_pypresence_off_windows(self) -> None:
        with patch(
            'src.service.discord_ipc._original_get_ipc_path',
            return_value='/tmp/discord-ipc-0',
        ) as original:
            path = discord_ipc.get_ipc_path(0)
        original.assert_called_once_with(0)
        self.assertEqual(path, '/tmp/discord-ipc-0')


if __name__ == '__main__':
    unittest.main()
