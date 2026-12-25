# 밀가루 왕국 구하기 — Pygame 2D 엔진

고전 종스크롤(탑다운) 비행 슈팅 + 컷신용 경량 2D 엔진입니다.

## 설치

```bash
pip install -r requirements.txt
```

## 실행 (데모)

```bash
python main.py
```

## 구조

```
engine/
  core/          Transform, GameObject, Component, 태그
  collision/     Collider, PhysicsWorld
  rendering/     Texture, SpriteAnimator, VideoPlayer
  audio/         SoundManager
  particles/     ParticleSystem
  scene/         Scene, SceneManager
game/
  components/    Health, Bullet, PlayerController 등 게임 로직
  scenes/        데모 씬
```

## GetComponent 대체

`GameObject`에 `Behaviour` 컴포넌트를 붙이고 `go.get(Bullet)` / `go.get_component(Bullet)` 로 조회합니다.
콜라이더 콜백에서는 `other.game_object.get(Bullet)` 로 데미지 등을 읽습니다.

## 컷신 / 애니메이션

- **스프라이트**: `SpriteAnimator` — 프레임 텍스처 스왑
- **영상**: `VideoPlayer` — OpenCV로 프레임 읽어 `pygame.Surface`에 blit (`CutsceneScene` 참고)
