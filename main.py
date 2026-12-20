import asyncio
import sys
import pygame

IS_WEB = (sys.platform == "emscripten")

from pippa_educational_retrogame import GameDirector, WIDTH, HEIGHT, FPS, save_high_score


async def main():
    if IS_WEB:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
    else:
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)

    pygame.display.set_caption("Pippa's School Quest")
    clock = pygame.time.Clock()
    director = GameDirector()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                director.speech.stop()
                if not director.practice_mode and director.score > 0:
                    save_high_score(director.player_name, director.score)
                running = False
            elif event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
                # Ignore indirect multi-touch trackpad events on macOS desktops/laptops
                if sys.platform == "darwin":
                    continue
                if getattr(director.active_scene, "handles_multitouch", False):
                    director.handle_event(event)
                elif event.type == pygame.FINGERDOWN:
                    mx = int(event.x * WIDTH)
                    my = int(event.y * HEIGHT)
                    fake_click = pygame.event.Event(
                        pygame.MOUSEBUTTONDOWN, {"pos": (mx, my), "button": 1}
                    )
                    director.handle_event(fake_click)
            else:
                director.handle_event(event)

        director.update()
        director.draw(screen)
        pygame.display.flip()

        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())