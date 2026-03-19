# very basic pygame program

import pygame
from pygame.locals import *

bg = [0, 0, 0]
res = [600, 400]
fullscreen = False

try:
    # intialize pygame
    pygame.init()
    if fullscreen:
        window = pygame.display.set_mode((0, 0), FULLSCREEN)
        res = window.get_size()
    else:
        window = pygame.display.set_mode(res)
    pygame.mouse.set_visible(False)

    # main loop
    show = True
    running = True
    while running:
        window.fill(bg)                   # clear screen
        
        # draw something, for example:
        if show:
            pygame.draw.circle(window, [0, 255, 0], [res[0]//2, res[1]//2], res[0]//20)
        
        pygame.display.flip()             # swap front and back buffers to make the image visible
        for event in pygame.event.get():  # check for events
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_SPACE:
                    show = not show

finally:
    # clean up
    pygame.quit()
