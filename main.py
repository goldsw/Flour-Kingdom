"""
밀가루 왕국 구하기 — 엔진 데모 실행
"""

from engine.game_engine import GameEngine
from game.scenes.demo_scene import DemoGameplayScene
from game.scenes.demo_scene2 import DemoGameplayScene2
from game.scenes.boss_cutscene_scene import BossCutsceneScene
from game.scenes.cutscene_scene import CutsceneScene
from game.scenes.ending_scene import EndingScene


# 게임 엔진의 정석적인 구조를 참고하여 만든 간단한 엔진입니다.
# 다이어그램을 통해 직접 구조(연결 관계나 상속 등)를 짠 후  AI를 활용하여 코딩했습니다.


def main() -> None:
    size = (480, 720)
    engine = GameEngine(title="밀가루 왕국 구하기", size=size, fps=240)

    engine.scenes.register(CutsceneScene(size, scene_name="cutscene", next_scene="gameplay"))
    engine.scenes.register(DemoGameplayScene(size, scene_name="gameplay"))
    engine.scenes.register(BossCutsceneScene(size, scene_name="boss_cutscene", next_scene="gameplay2"))
    engine.scenes.register(DemoGameplayScene2(size, scene_name="gameplay2"))
    engine.scenes.register(EndingScene(size, scene_name="ending", next_scene="cutscene"))

    engine.run("cutscene")

if __name__ == "__main__":
    main()

