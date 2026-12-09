# pygame/rgb-sierpinski/main.py
# RGB Sierpinski Triangle: chaos game where corners are pure red, green and blue.
# Each dot is coloured by its barycentric weights (tracked alongside the position), so colours blend across the fractal.
# Maths lives in chaos.py; this file only animates and draws.
import pygame
import random
import asyncio

from chaos import CORNER_WEIGHTS, step, weights_to_rgb

WIDTH, HEIGHT = 600, 540
BACKGROUND = (0, 0, 0)   # matches the player page's black canvas frame
POINTS_PER_FRAME = 250   # small batches so you can watch the fractal fill in
MAX_POINTS = 150_000     # the image is saturated by here; stop spending CPU

# Triangle corners in R, G, B order (top, bottom-left, bottom-right)
CORNERS = ((WIDTH / 2, 20), (20, HEIGHT - 20), (WIDTH - 20, HEIGHT - 20))


async def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("RGB Sierpinski Triangle")
    win.fill(BACKGROUND)

    # Start exactly on the red corner so the weights are true barycentric coordinates from step one
    point, weights = CORNERS[0], CORNER_WEIGHTS[0]
    plotted = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                running = False

        if plotted < MAX_POINTS:
            for _ in range(POINTS_PER_FRAME):
                k = random.randrange(3)
                point, weights = step(point, weights, CORNERS[k], k)
                win.set_at((int(point[0]), int(point[1])), weights_to_rgb(weights))
            plotted += POINTS_PER_FRAME

            # Redraw corners on top so they stay visible as larger pure-colour dots
            for corner, w in zip(CORNERS, CORNER_WEIGHTS):
                pygame.draw.circle(win, weights_to_rgb(w), corner, 5)

            pygame.display.update()

        await asyncio.sleep(1 / 60)


# Detect environment: browser (Pyodide) has a running loop, local Python does not
try:
    loop = asyncio.get_running_loop()
    loop.create_task(main())
except RuntimeError:
    asyncio.run(main())
    pygame.quit()
