# test multiple gray levels for target
# random repeated factorial design: mask_direction, mask_position, target_direction, target_gray
# write data to file
# uses a Trial class to represent individual trials

import os, random, time
import pygame
from pygame.locals import *

n_repetitions = {'training1': 5, 'training2': 5, 'main': 10}
target_gray_values = {'training1': [121], 'training2': [161], 'main': [211, 201, 191, 181, 171]}
block_size = 40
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
message_color = 3*[255]
bg = [0, 0, 0]
screen_height_cm = 18.9

def cm_to_pix(length):
    return round((length/screen_height_cm)*res[1])

class Trial:

    # __init__ method called when object is initialized
    # just stores this trial's parameters
    # mask_direction: -1 or +1 for left or right arrows
    # mask_position: -1 or +1 for mask above or below target
    # target_direction: -1 or +1 for left or right arrows
    # target_gray: gray (RGB) level for target
    def __init__(self, mask_direction, mask_position, target_direction, target_gray):
        self.mask_direction = mask_direction
        self.mask_position = mask_position
        self.target_direction = target_direction
        self.target_gray = target_gray
        
    def stimulus_sequence(self):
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
                window.blit(stimulus[mask_gray, self.mask_direction],
                            [res[0]//2 - rect_size[0]//2,
                             res[1]//2 - self.mask_position*mask_offset - rect_size[1]//2])
            elif t < fp_duration + mask_duration + mask_target_interval:
                # interval between mask and target
                pass
            elif t < fp_duration + mask_duration + mask_target_interval + target_duration:
                # target
                window.blit(stimulus[self.target_gray, self.target_direction],
                            [res[0]//2 - rect_size[0]//2, res[1]//2 - rect_size[1]//2])
            elif t < fp_duration + mask_duration + mask_target_interval + target_duration + post_target_duration:
                # post-target interval
                pass
            else:
                done = True
            pygame.display.flip()

    def get_response(self):
        self.response = None
        while self.response is None:
            window.fill(bg)
            pygame.display.flip()
            for event in pygame.event.get():  # check for events
                if event.type == KEYDOWN:
                    if event.key == K_LEFT:
                        self.response = -1
                    elif event.key == K_RIGHT:
                        self.response = +1
                    elif event.key == K_ESCAPE:
                        raise KeyboardInterrupt
        self.correct = 1 if self.response == self.target_direction else 0

    def save_data(self, participant, session, file_name):
        with open(file_name, 'at') as out:
            print(participant, session,
                  self.mask_direction, self.mask_position, self.target_direction, self.target_gray,
                  self.response, self.correct,
                  sep = '\t', file = out)

def pause(text):
    surf = font.render(text, True, message_color, bg)
    size = surf.get_size()
    while True:
        window.fill(bg)
        window.blit(surf, [res[0]//2 - size[0]//2, res[1]//2 - size[1]//2])
        pygame.display.flip()
        for event in pygame.event.get():  # check for events
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    raise KeyboardInterrupt
                else:
                    return

try:
    # necessary for opening files in the same directory as script
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    while True:
        session = input("session (training1, training2, or main): ")
        if session in n_repetitions.keys(): break
    participant = input("participant's initials (letters only, no spaces): ").lower()
    data_file_name = f"{participant}_{session}.dat"
    with open(data_file_name, 'at') as out:
        print('PARTICIPANT', 'SESSION',
              'MASK_DIRECTION', 'MASK_POSITION', 'TARGET_DIRECTION', 'TARGET_GRAY',
              'RESPONSE', 'CORRECT',
              sep = '\t', file = out)
    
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
    for gray in target_gray_values[session] + [mask_gray]:  # all possible gray levels (target and mask)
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

    # create randomized repeated factorial design
    trials = []
    for mask_direction in [-1, +1]:
        for mask_position in [-1, +1]:
            for target_direction in [-1, +1]:
                for target_gray in target_gray_values[session]:
                    for i in range(n_repetitions[session]):
                        trials.append(Trial(mask_direction, mask_position, target_direction, target_gray))
    random.shuffle(trials)

    # go through all the trials
    for trial_number, trial in enumerate(trials):
        if trial_number%block_size == 0:
            pause(f"{trial_number}/{len(trials)} done - press any key")
        trial.stimulus_sequence()
        trial.get_response()
        trial.save_data(participant, session, data_file_name)

finally:
    # clean up
    pygame.quit()
