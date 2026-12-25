"""BGM·SFX 등 SoundManager 등록."""

from __future__ import annotations

from pathlib import Path

from engine.audio.sound_manager import SoundManager

from game.assets.paths import ASSETS_ROOT


def register_game_assets(sound: SoundManager) -> None:
    music = {
        "normal": ASSETS_ROOT / "Sounds" / "nomal_Scene_BGM.mp3",
        "boss_green_onion": ASSETS_ROOT / "Sounds" / "Green_Onion_Boss_BGM.mp3",
        "boss_bagette": ASSETS_ROOT / "Sounds" / "Bagette_Boss_BGM.mp3",
    }
    for key, path in music.items():
        if path.is_file():
            sound.register_music(key, path)

    sfx = ASSETS_ROOT / "Sounds" / "bullet_fire.mp3"
    if sfx.is_file():
        sound.load_sound("bullet_fire", sfx)
