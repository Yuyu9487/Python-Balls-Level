import pygame
pygame.init()

screen = pygame.display.set_mode((400, 300))
done = False
white=(255,255,255)
red = (255,0,0)
green = (0,255,0)
blue = (0,0,255)
bg = (127,127,127)

fonts = pygame.font.get_fonts()
i = 106

while not done:
    for event in pygame.event.get():
        screen.fill(bg)
        if event.type == pygame.QUIT:
            done = True
        if event.type == pygame.KEYDOWN:
            key = pygame.key.name(event.key)
            if key == "a":
                i -= 1
            elif key == "d":
                i += 1
    if i < 0:
        i = len(fonts) - 1
    elif i > len(fonts) - 1:
        i = 0
    font = pygame.font.SysFont(fonts[i], 36)
    numsurf = font.render(str(i), True, white)
    txtsurf = font.render(fonts[i], True, white)
    screen.blit(numsurf,(200 - numsurf.get_width() // 2, 50 - numsurf.get_height() // 2))
    screen.blit(txtsurf,(200 - txtsurf.get_width() // 2, 150 - txtsurf.get_height() // 2))
    pygame.display.update()

    print("Font: " + fonts[i])