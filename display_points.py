import json
import math
import sys
import pygame

class Point:
    def __init__(self, x, y, size, color, alpha):
        self.x = x
        self.y = y
        self.base_x = x
        self.base_y = y
        self.size = size
        self.color = color
        self.alpha = alpha
        self.vx = 0
        self.vy = 0

    def update(self, mouse_x, mouse_y, hover_radius, force):
        dx = self.x - mouse_x
        dy = self.y - mouse_y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < hover_radius and distance != 0:
            power = (hover_radius - distance) / hover_radius
            angle = math.atan2(dy, dx)
            self.vx += math.cos(angle) * power * force
            self.vy += math.sin(angle) * power * force

        back_x = self.base_x - self.x
        back_y = self.base_y - self.y

        self.vx += back_x * 0.025
        self.vy += back_y * 0.025

        self.vx *= 0.88
        self.vy *= 0.88

        self.x += self.vx
        self.y += self.vy

    def draw(self, screen):
        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            max(1, int(self.size))
        )

def parse_color(color_text):
    color_text = color_text.replace("rgb(", "").replace(")", "")
    r, g, b = color_text.split(",")
    return int(r), int(g), int(b)

def load_points(json_path, screen_width, screen_height):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    image_width = data["width"]
    image_height = data["height"]

    margin = 100
    scale = min(
        (screen_width - margin) / image_width,
        (screen_height - margin) / image_height,
        1.4
    )

    offset_x = (screen_width - image_width * scale) / 2
    offset_y = (screen_height - image_height * scale) / 2

    points = []

    for p in data["points"]:
        x = p["x"] * scale + offset_x
        y = p["y"] * scale + offset_y
        size = p["size"] * scale
        color = parse_color(p["color"])
        alpha = p.get("alpha", 1)

        points.append(Point(x, y, size, color, alpha))

    return points, data

def main():
    json_path = "points.json"

    if len(sys.argv) >= 2:
        json_path = sys.argv[1]

    pygame.init()

    screen_width = 1200
    screen_height = 800

    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Point Cloud Viewer")

    clock = pygame.time.Clock()

    points, data = load_points(json_path, screen_width, screen_height)

    hover_radius = 90
    force = 4.5
    background = (5, 5, 5)

    running = True

    while running:
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_UP:
                    hover_radius += 10

                if event.key == pygame.K_DOWN:
                    hover_radius = max(20, hover_radius - 10)

                if event.key == pygame.K_RIGHT:
                    force += 0.5

                if event.key == pygame.K_LEFT:
                    force = max(0.5, force - 0.5)

        screen.fill(background)

        for point in points:
            point.update(mouse_x, mouse_y, hover_radius, force)
            point.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()