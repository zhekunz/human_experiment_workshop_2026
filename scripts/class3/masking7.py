# write data to file

import os, random, time
import pygame
from pygame.locals import *

target_gray_values = [211, 201, 191, 181, 171]
mask_gray = 64
mask_duration = 0.017
mask_target_interval = 0.100
target_duration = 0.050
post_target_duration = 1.000
text_strings = {-1: '<<', +1: '>>'}
rect_size_cm = [4.39, 2.29]
rect_color = 3*[217]
mask_offset_cm = 2.29
font_file = 'calibri.ttf'
font_size = 50
fp_duration_min, fp_duration_max = 0.7, 1.3
fp_size_cm, fp_thickness_cm = 1, 0.1
fp_color = rect_color
bg = [0, 0, 0]
screen_height_cm = 18.9

def cm_to_pix(length):
    return round((length/screen_height_cm)*res[1])

# mask_direction: -1 or +1 for left or right arrows
# mask_position: -1 or +1 for mask above or below target
# target_direction: -1 or +1 for left or right arrows
def stimulus_sequence(mask_direction, mask_position, target_direction, target_gray):
    fp_duration = random.uniform(fp_duration_min, fp_duration_max)

    t0 = time.perf_counter()
    done = False
    while not done:
        window.fill(bg)
        t = time.perf_counter() - t0  # time since the beginning of the sequence
        if t < fp_duration:
            # fixation cross
            pygame.draw.rect(window, fp_color, [res[0]//2 - fp_size//2, res[1]//2 - fp_thickness//2,
                                                fp_size, fp_thickness])
            pygame.draw.rect(window, fp_color, [res[0]//2 - fp_thickness//2, res[1]//2 - fp_size//2,
                                                fp_thickness, fp_size])
        elif t < fp_duration + mask_duration:
            # mask
            window.blit(stimulus[mask_gray, mask_direction],
                        [res[0]//2 - rect_size[0]//2,
                         res[1]//2 - mask_position*mask_offset - rect_size[1]//2])
        elif t < fp_duration + mask_duration + mask_target_interval:
            # interval between mask and target
            pass
        elif t < fp_duration + mask_duration + mask_target_interval + target_duration:
            # target
            window.blit(stimulus[target_gray, target_direction],
                        [res[0]//2 - rect_size[0]//2, res[1]//2 - rect_size[1]//2])
        elif t < fp_duration + mask_duration + mask_target_interval + target_duration + post_target_duration:
            # post-target interval
            pass
        else:
            done = True
        pygame.display.flip()

def get_response():
    while True:
        window.fill(bg)
        pygame.display.flip()
        for event in pygame.event.get():  # check for events
            if event.type == KEYDOWN:
                if event.key == K_LEFT:
                    return -1
                elif event.key == K_RIGHT:
                    return +1

try:
    # necessary for opening files in the same directory as script
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    participant = input("participant's initials (letters only, no spaces): ").lower()
    data_file_name = participant + '.dat'
    with open(data_file_name, 'at') as out:
        print('PARTICIPANT', 'MASK_DIRECTION', 'MASK_POSITION',
              'TARGET_DIRECTION', 'TARGET_GRAY',
              'RESPONSE', 'CORRECT', sep = '\t', file = out)
    
    # intialize pygame
    pygame.init()
    window = pygame.display.set_mode((0, 0), FULLSCREEN)  # always in full-screen mode
    res = window.get_size()
    pygame.mouse.set_visible(False)

    # prepare images of the targets and the masks
    font = pygame.font.Font(font_file, size = font_size)
    rect_size = [cm_to_pix(rect_size_cm[0]), cm_to_pix(rect_size_cm[1])]
    # stimulus now indexed by gray level (instead of 'target' and 'mask') and direction
    stimulus = {}
    for gray in target_gray_values + [mask_gray]:  # all possible gray levels (target and mask)
        for key, text in text_strings.items():
            surf = pygame.Surface(rect_size)
            surf.fill(rect_color)
            text_surf = font.render(text, True, 3*[gray], rect_color)
            text_size = text_surf.get_size()
            surf.blit(text_surf, [rect_size[0]//2 - text_size[0]//2, rect_size[1]//2 - text_size[1]//2])
            stimulus[gray, key] = surf

    # other conversions
    mask_offset = cm_to_pix(mask_offset_cm)
    fp_size = cm_to_pix(fp_size_cm)
    fp_thickness = cm_to_pix(fp_thickness_cm)

    # main loop
    running = True
    while running:
        window.fill(bg)                   # clear screen
        pygame.display.flip()             # swap front and back buffers to make the image visible
        for event in pygame.event.get():  # check for events
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_SPACE:
                    mask_direction = random.choice([-1, +1])
                    mask_position = random.choice([-1, +1])
                    target_direction = random.choice([-1, +1])
                    target_gray = random.choice(target_gray_values)
                    stimulus_sequence(mask_direction = mask_direction,
                                      mask_position = mask_position,
                                      target_direction = target_direction,
                                      target_gray = target_gray)
                    response = get_response()
                    correct = 1 if response == target_direction else 0
                    with open(data_file_name, 'at') as out:
                        print(participant, mask_direction, mask_position,
                              target_direction, target_gray,
                              response, correct, sep = '\t', file = out)

finally:
    # clean up
    pygame.quit()
