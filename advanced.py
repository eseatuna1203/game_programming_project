
from math import cos, sin, tau
import pygame

from basic import WIDTH, HEIGHT, ray_segment_distance, rectangle_edges


# 젖빛 유리는 거친 표면에서 빛을 여러 방향으로 퍼뜨리는 특성이 있다.
# 젖빛 유리를 통과한 빛의 80%를 산란시키고 20%를 직진시킨다. 투과율은 60%
# 이는 전부 가정값이다.
FROSTED_TRANSMISSION = 0.60
FROSTED_SCATTER_FRACTION = 0.80
SCATTER_ANGLES = (-30, 30)
RAY_COUNT = 48
# 입사광의 기준 굵기. 각 광선의 상대적인 세기를 곱해 굵기를 구한다.
RAY_WIDTH = 10
CLEAR_GLASS = (430, 70, 70, 190)
FROSTED_GLASS = (430, 340, 70, 190)
CLEAR_BRIGHTNESS = 0.90


# 모든 유리 변을 검사하고 거리순으로 정렬하면 유리의 진입점과 출구점을 찾을 수 있다.
def glass_intersections(origin, direction, glass_edges):
    intersections = []
    for edge in glass_edges:
        distance = ray_segment_distance(origin, direction, edge)
        # 교점이 없으면 기본판 함수가 None을 반환한다.
        if distance == None:
            continue
        intersections.append(distance)
    intersections.sort()
    return intersections


# 화면 경계까지의 거리를 구해 광선이 화면 끝까지 보이게 한다.
def screen_intersection(origin, direction, screen_edges):
    closest = None
    for edge in screen_edges:
        distance = ray_segment_distance(origin, direction, edge)
        if distance == None:
            continue
        if closest == None:
            closest = distance
        elif distance < closest:
            closest = distance
    return closest


# 광선의 시작점, 방향, 거리를 이용해 끝점 좌표를 구한다.
def ray_point(origin, direction, distance):
    x = origin[0] + direction[0] * distance
    y = origin[1] + direction[1] * distance
    return (x, y)


def draw_rays(screen, origin, clear_edges, frosted_edges, screen_edges):
    # 산란광을 따로 모아 마지막에 그려 다른 광선에 가려지지 않게 한다.
    scattered_rays = []
    lines = []
    # 광원에서 여러 방향으로 광선을 보낸다.
    for i in range(RAY_COUNT):
        angle = tau * i / RAY_COUNT
        direction_x = cos(angle)
        direction_y = sin(angle)
        direction = (direction_x, direction_y)
        screen_distance = screen_intersection(origin, direction, screen_edges)
        if screen_distance == None:
            continue

        # 두 유리의 진입점과 출구점을 찾고 광원에 가까운 순서로 처리한다.
        glass_hits = []
        intersections = glass_intersections(origin, direction, clear_edges)
        if len(intersections) >= 2:
            glass_hits.append((intersections[0], intersections[-1], "clear"))
        intersections = glass_intersections(origin, direction, frosted_edges)
        if len(intersections) >= 2:
            glass_hits.append((intersections[0], intersections[-1], "frosted"))
        glass_hits.sort()

        start = origin
        direct_power = 1.0
        direct_color = (170, 135, 65)
        for entry_distance, exit_distance, glass_type in glass_hits:
            entry = ray_point(origin, direction, entry_distance)
            exit_point = ray_point(origin, direction, exit_distance)
            # 광량에 따라 선 굵기를 계산하고, 최소 1픽셀로 표시한다.
            line_width = max(1, round(RAY_WIDTH * direct_power))
            lines.append((start, entry, direct_color, line_width))
            lines.append((entry, exit_point, (155, 180, 150), line_width))

            # 투명 유리는 시연용 비율만큼 직진광이 약해진다.
            if glass_type == "clear":
                direct_power = direct_power * CLEAR_BRIGHTNESS

            if glass_type == "frosted":
                # 유리를 통과한 광량을 구하고 그중 산란할 몫을 배분한다.
                direct_power = direct_power * FROSTED_TRANSMISSION
                total_scattered_power = direct_power * FROSTED_SCATTER_FRACTION
                scattered_power = total_scattered_power / len(SCATTER_ANGLES)
                direct_power = direct_power - total_scattered_power
                # 보라색은 산란광을 구분하기 위한 고정 색상이다.
                scattered_color = (200, 150, 255)
                for scatter_angle in SCATTER_ANGLES:
                    scatter_direction = pygame.Vector2(direction)
                    scatter_direction = scatter_direction.rotate(scatter_angle)
                    distance = screen_intersection(exit_point, scatter_direction, screen_edges)
                    if distance != None:
                        scatter_end = ray_point(exit_point, scatter_direction, distance)
                        scatter_width = max(1, round(RAY_WIDTH * scattered_power))
                        scattered_rays.append((exit_point, scatter_end, scattered_color, scatter_width))

            # 하늘색은 유리를 지난 직진광을 구분하기 위한 고정 색상이다.
            direct_color = (65, 220, 255)
            start = exit_point

        end = ray_point(origin, direction, screen_distance)
        line_width = max(1, round(RAY_WIDTH * direct_power))
        lines.append((start, end, direct_color, line_width))

    return lines, scattered_rays


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Glass transmission and scattering")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 25)

    # 유리와 화면을 선분으로 바꾸어 광선과의 교차를 검사한다.
    clear_glass = pygame.Rect(*CLEAR_GLASS)
    frosted_glass = pygame.Rect(*FROSTED_GLASS)
    clear_edges = rectangle_edges(*CLEAR_GLASS)
    frosted_edges = rectangle_edges(*FROSTED_GLASS)
    screen_edges = rectangle_edges(0, 0, WIDTH - 1, HEIGHT - 1)
    origin = (160, 300)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # 마우스로 광원을 움직인다.
        mouse = pygame.mouse.get_pos()
        origin = mouse

        screen.fill((18, 22, 30))
        pygame.draw.rect(screen, (30, 65, 75), clear_glass)
        pygame.draw.rect(screen, (68, 70, 85), frosted_glass)
        lines, scattered_rays = draw_rays(
            screen, origin, clear_edges, frosted_edges, screen_edges
        )
        for start, end, color, width in lines:
            pygame.draw.line(screen, color, start, end, width)
        for start, end, color, width in scattered_rays:
            pygame.draw.line(screen, color, start, end, width)
        pygame.draw.circle(screen, (255, 220, 130), origin, 6)

        clear_label = font.render("Clear glass", True, (180, 225, 235))
        frosted_label = font.render("Frosted glass", True, (220, 200, 240))
        screen.blit(clear_label, (clear_glass.left - 10, clear_glass.top - 25))
        screen.blit(frosted_label, (frosted_glass.left - 10, frosted_glass.top - 25))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
