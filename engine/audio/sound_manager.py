from __future__ import annotations

from pathlib import Path

import pygame


class SoundManager:
    """BGM·SFX 채널 관리."""

    def __init__(self, music_volume: float = 0.6, sfx_volume: float = 1.0) -> None:
        pygame.mixer.init()
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_paths: dict[str, Path] = {}
        self._current_music_key: str | None = None
        self._sfx_channel_count = 8
        pygame.mixer.set_num_channels(self._sfx_channel_count)

    def register_music(self, key: str, path: str | Path) -> None:
        self._music_paths[key] = Path(path)

    def load_sound(self, key: str, path: str | Path) -> pygame.mixer.Sound:
        sound = pygame.mixer.Sound(str(path))
        self._sounds[key] = sound
        return sound

    def play_sfx(self, key: str, volume: float | None = None) -> None:
        sound = self._sounds.get(key)
        if sound is None:
            return
        vol = self.sfx_volume if volume is None else volume
        sound.set_volume(vol)
        sound.play()

    def play_music_key(self, key: str, loop: int = -1, *, force: bool = False) -> None:
        """등록된 키로 BGM 재생. 같은 곡이면 기본적으로 재시작하지 않음."""
        if not force and self._current_music_key == key:
            return
        path = self._music_paths.get(key)
        if path is None or not path.is_file():
            return
        self.play_music(path, loop)
        self._current_music_key = key

    def play_music(self, path: str | Path, loop: int = -1) -> None:
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(loop)

    def stop_music(self) -> None:
        pygame.mixer.music.stop()
        self._current_music_key = None

    def pause_music(self) -> None:
        pygame.mixer.music.pause()

    def resume_music(self) -> None:
        pygame.mixer.music.unpause()
