# libraries
import pygame
import math
import random

pygame.init()
pygame.mixer.init()
clock = pygame.time.Clock()

# screen parameters
height = 700
width = 600
screen = pygame.display.set_mode((width, height))

# image load
expl = []  # frames for explosion
bubbles = []  # frames for bubbles
background = pygame.transform.scale(pygame.image.load('under3.png'), (width, height))  # background image
marine_mine = pygame.image.load('mine.png')  # bomb image
for i in range(7):
    bubbles.extend([pygame.image.load('bubble0' + str(i + 1) + '.png')])  # bubble frames uploading
for i in range(3):
    expl.extend([pygame.image.load('exp' + str(i + 1) + '.png')])  # explosion frames uploading

# balloon settings
bolnum = int(random.randint(20, 30))  # number of balloons
bolradius = []  # balloons radius
bolx = []  # balloons x
boly = []  # balloon y
bolspeed = []  # balloons speed
for i in range(bolnum):
    bolradius.extend([random.randint(20, 50)])  # balloons radius list
    bolx.extend([random.randint(bolradius[i], width - bolradius[i])])  # balloons x list
    boly.extend([random.randint(int(height / 2 + height / 3), height * 2)])  # balloons y list
    bolspeed.extend([random.randint(1, 3)])  # balloons speed list

# bomb setting
bombnum = random.randint(2, 8)  # number of bombs
bomb_list = []  # list of which balloons are bombs
for j in range(bombnum):
    bomb_list.extend(([random.randint(0, bolnum - 1)]))  # list of which balloons are bombs

# buttons
yebutton = pygame.Rect(width / 2 - 200, height / 2, 150, 75)  # Play button hitbox
nobutton = pygame.Rect(width / 2 + 50, height / 2, 150, 75)  # Exit button hitbox

# animation variables
frameslist = [0] * bolnum  # timer for frames
frame = [0] * bolnum  # frames for animation
anime = [False] * bolnum  # bool for animation

# other booleans
wait = True  # bool for waiting after end of game
game = True  # bool for main game
visible = [True] * bolnum  # visibility bool
pointbool = [False] * bolnum  # bool for point
viscountbool = [False] * bolnum  # bool for balloon getting off-screen
pressed = [False] * bolnum  # bool pressing
reset = False  # bool for reset
run = True  # bool for running the main loop

# other setting
soundlist = ['pop_.mp3', 'big_explosion_1.wav']  # list of soundtracks
mousex, mousey = pygame.mouse.get_pos()  # cursor co-ordinates
font = pygame.font.SysFont('ariel', 30)  # font

waitnum = 0  # timer for waiting after end of game
point = 0  # points
notvisnum = 0  # variable for how many balloons off-screen or popped
timer = 0  # time


def animations(fram, frams):  # creates animation if popped or exploded
    """takes frames and frame timer lists, return frames and frame timer lists"""
    for i in range(bolnum):
        if i not in bomb_list and anime[i] and not visible[i]:  # balloon animations
            frams[i] += 1
            if frams[i] % 7 == 6:
                fram[i] += 1
            elif fram[i] >= 6:
                anime[i] = False
                frams[i] = 0
                fram[i] = 0

        elif i in bomb_list and not visible[i] and anime[i]:  # bomb animations
            fram[i] += 1
            if frams[i] % 7 == 6:
                fram[i] += 1
            elif fram[i] >= 2:
                anime[i] = False
                frams[i] = 0
                fram[i] = 0
    return fram, frams


def cheque_pop(points, pre, gam):  # check clicking on bombs and balloons and point counter
    """takes point, pressed, game, returns point, pressed, game"""
    for i in range(bolnum):
        if (event.type == pygame.MOUSEBUTTONDOWN and not pre[i] and math.dist([mousex, mousey], [bolx[i], boly[i]]) <=
            bolradius[i]) and not pointbool[i]:  # checks user clicks on balloon or bomb
            pre[i] = True
            anime[i] = True
            visible[i] = False
            if i not in bomb_list and not pointbool[i]:  # balloons
                points += 1
                pygame.mixer.music.load(soundlist[0])
                pygame.mixer.music.set_volume(1)
                pygame.mixer.music.play(0)
                pointbool[i] = True
            elif i in bomb_list and not pointbool[i]:  # bombs
                points -= 5
                pygame.mixer.music.load(soundlist[1])
                pygame.mixer.music.set_volume(4)
                pygame.mixer.music.play(0)
                pointbool[i] = True
                gam = False
            else:
                pointbool[i] = False
        if pre[i]:
            pre[i] = False
    return points, pre, gam


def boloon_move(blx, bly):  # moves bombs and balloons
    """takes bolx, boly, returns bolx, boly"""
    for i in range(bolnum):
        if visible[i]:
            bly[i] -= bolspeed[i]
        if bly[i] <= -bolradius[i] * 3:  # checks if off-screen
            visible[i] = False
    return blx, bly


def gameover(running, resetting):  # redraw for end-screen and check if buttons are pressed
    """takes run, reset, returns run, reset"""
    screen.blit(background, (0, 0))
    screen.blit(font.render('Do u want to continue?', True, (255, 255, 255)), (width / 2 - 150, height / 3))
    pygame.draw.rect(screen, (34, 56, 54), nobutton)
    pygame.draw.rect(screen, (34, 56, 54), yebutton)
    screen.blit(font.render('PLAY', True, (255, 255, 255)), (width / 2 - 150, height / 2 + 20))
    screen.blit(font.render('EXIT', True, (255, 255, 255)), (width / 2 + 100, height / 2 + 20))
    screen.blit(font.render('Point: ' + str(point), True, (255, 255, 255)), (180, 20))
    pygame.display.update()

    if pygame.Rect.collidepoint(yebutton, mousex,
                                mousey) and event.type == pygame.MOUSEBUTTONUP:  # checks if play button pressed
        resetting = True
    elif pygame.Rect.collidepoint(nobutton, mousex,
                                  mousey) and event.type == pygame.MOUSEBUTTONUP:  # checks if exit button pressed
        running = False
    return running, resetting


def redraw():  # redraw for game
    """doesn't take or return"""
    screen.blit(background, (0, 0))
    for i in range(bolnum):
        if i not in bomb_list and visible[i]:  # balloon redraw
            screen.blit(pygame.transform.scale(bubbles[0], (bolradius[i] * 2, bolradius[i] * 2)),
                        (bolx[i] - bolradius[i],
                         boly[i] - bolradius[i]))

        elif i in bomb_list and visible[i]:  # bomb redraw
            screen.blit(pygame.transform.scale(marine_mine, (bolradius[i] * 2, bolradius[i] * 2)),
                        (bolx[i] - bolradius[i], boly[i] - bolradius[i]))

        if anime[i] and i not in bomb_list:  # balloon animations
            screen.blit(pygame.transform.scale(bubbles[frame[i]], (bolradius[i] * 2, bolradius[i] * 2)),
                        (bolx[i] - bolradius[i], boly[i] - bolradius[i]))

        elif anime[i] and i in bomb_list:  # bomb animation
            screen.blit(pygame.transform.scale(expl[frame[i]], (bolradius[i] * 4, bolradius[i] * 4)),
                        (bolx[i] - bolradius[i] * 2, boly[i] - bolradius[i] * 2))

    screen.blit(font.render('Point: ' + str(point), True, (255, 255, 255)), (180, 20))
    screen.blit(font.render('Time: ' + str(timer // 1000) + 's', True, (255, 255, 255)), (20, 20))
    pygame.display.update()


######################### main ################################

while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
    mousex, mousey = pygame.mouse.get_pos()
    timer += clock.get_time()
    clock.tick(60)
    if game:  # game
        bolx, boly = boloon_move(bolx, boly)
        point, pressed, game = cheque_pop(point, pressed, game)
        frame, frameslist = animations(frame, frameslist)
        redraw()
        for i in range(bolnum):
            if not visible[i] and not viscountbool[i]:  # counts how many are off-screen and popped
                notvisnum += 1
                viscountbool[i] = True
            if notvisnum == bolnum and not anime[i] and not visible[i]:  # check if all are off-screen and popped
                game = False
    if not game:  # game over screen
        if wait:  # "timer"
            waitnum += 1
            if waitnum == 125:
                wait = False
        if not wait:
            run, reset = gameover(run, reset)
    if reset:  # reset of all variable
        # bombs and balloons
        bolnum = int(random.randint(20, 30))
        bombnum = random.randint(2, 8)
        bomb_list = []
        bolradius = []
        bolx = []
        boly = []
        bolspeed = []
        for i in range(bolnum):
            bolradius.extend([random.randint(20, 50)])
            bolx.extend([random.randint(bolradius[i], width - bolradius[i])])
            boly.extend([random.randint(int(height / 2 + height / 3), height * 2)])
            bolspeed.extend([random.randint(1, 3)])
            frameslist.extend([0])
            frame.extend([0])
        for j in range(bombnum):
            bomb_list.extend(([random.randint(0, bolnum - 1)]))
        # animation variables
        frameslist = [0] * bolnum
        frame = [0] * bolnum
        # bools
        visible = [True] * bolnum
        pointbool = [False] * bolnum
        viscountbool = [False] * bolnum
        anime = [False] * bolnum
        pressed = [False] * bolnum
        reset = False
        wait = True
        game = True
        # other variable
        notvisnum = 0
        timer = 0
        waitnum = 0
        point = 0

pygame.quit()
pygame.display.quit()
