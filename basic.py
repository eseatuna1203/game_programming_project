
from math import atan2, cos, hypot, sin, tau


# 화면 크기와 장애물 위치를 모아 장면을 바꾸기 쉽게 한다.
# EPSILON은 계산 오차를 허용하고 CORNER_OFFSET은 꼭짓점 양옆 광선에 사용한다.
WIDTH, HEIGHT = 900, 600
EPSILON = 1e-9
CORNER_OFFSET = 1e-5
OBSTACLES = ((295, 115, 90, 265), (510, 320, 240, 70), (665, 100, 105, 110))


# 사각형을 네 선분으로 나누어 각 변과 광선의 교점을 검사한다.
def rectangle_edges(x, y, width, height):
    corners = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
    edges = []
    for i in range(len(corners)):
        next_index = (i + 1) % len(corners)
        edge = (corners[i], corners[next_index])
        edges.append(edge)
    return tuple(edges)


# def standard_form(v1, v2):
#     x1, y1 = v1
#     x2, y2 = v2
#     a = y2 - y1
#     b = x1 - x2
#     c = x1 * y2 - y1 * x2
#     return a,b,c
# 
# def intersection(u1,u2,v1,v2):
#     a1, b1, c1 = standard_form(u1,u2)
#     a2, b2, c2 = standard_form(v1,v2)
#     m = np.array(((a1,b1),(a2,b2)))
#     c = np.array((c1,c2))
#     return np.linalg.solve(m,c)
# 
# ## Will fail if lines are parallel!
# # def do_segments_intersect(s1,s2):
# #     u1,u2 = s1
# #     v1,v2 = s2
# #     l1, l2 = distance(*s1), distance(*s2)
# #     x,y = intersection(u1,u2,v1,v2)
# #     return (distance(u1, (x,y)) <= l1 and
# #             distance(u2, (x,y)) <= l1 and
# #             distance(v1, (x,y)) <= l2 and
# #             distance(v2, (x,y)) <= l2)
# 
# def segment_checks(s1,s2):
#     u1,u2 = s1
#     v1,v2 = s2
#     l1, l2 = distance(*s1), distance(*s2)
#     x,y = intersection(u1,u2,v1,v2)
#     return [
#         distance(u1, (x,y)) <= l1,
#         distance(u2, (x,y)) <= l1,
#         distance(v1, (x,y)) <= l2,
#         distance(v2, (x,y)) <= l2
#     ]
# 
# def do_segments_intersect(s1,s2):
#     u1,u2 = s1
#     v1,v2 = s2
#     d1, d2 = distance(*s1), distance(*s2)
#     try:
#         x,y = intersection(u1,u2,v1,v2)
#         return (distance(u1, (x,y)) <= d1 and
#                 distance(u2, (x,y)) <= d1 and
#                 distance(v1, (x,y)) <= d2 and
#                 distance(v2, (x,y)) <= d2)
#     except np.linalg.linalg.LinAlgError:
#         return False
# 
# 
# LectureCode_04_Physics/linear_solver.py
# intersection: m = np.array(((a1,b1),(a2,b2))), c = np.array((c1,c2))
#                    return np.linalg.solve(m,c)
#  같은 연립방정식을 행렬식으로 계산하며 평행에 가까우면 None을 반환.
#  광선을 유한 선분으로 만들고 같은 거리 검사를 하며 교점까지 거리를 반환.
def ray_segment_distance(origin, direction, edge):
    # 광선을 화면보다 긴 선분으로 만들어 수업의 선분 검사를 적용한다.
    ray_length = hypot(WIDTH, HEIGHT) * 2
    ray_end = (origin[0] + direction[0] * ray_length,
               origin[1] + direction[1] * ray_length)

    def standard_form(v1, v2):
        x1, y1 = v1
        x2, y2 = v2
        a = y2 - y1
        b = x1 - x2
        c = x1 * y2 - y1 * x2
        return a, b, c

    # 두 직선 방정식의 교점을 구하며 평행에 가까우면 계산을 중단
    a1, b1, c1 = standard_form(origin, ray_end)
    a2, b2, c2 = standard_form(*edge)
    determinant = a1 * b2 - a2 * b1
    if abs(determinant) < EPSILON:
        return None
    x = (c1 * b2 - c2 * b1) / determinant
    y = (a1 * c2 - a2 * c1) / determinant
    # 교점이 선분의 양 끝 사이에 있는지 확인해 연장선상의 교점을 제외
    d1 = hypot(x - origin[0], y - origin[1])
    d2 = hypot(edge[1][0] - edge[0][0], edge[1][1] - edge[0][1])
    if (d1 > EPSILON
            and d1 <= ray_length + EPSILON
            and hypot(x - ray_end[0], y - ray_end[1]) <= ray_length + EPSILON
            and hypot(x - edge[0][0], y - edge[0][1]) <= d2 + EPSILON
            and hypot(x - edge[1][0], y - edge[1][1]) <= d2 + EPSILON):
        return d1
    return None


# function getSightPolygon(sightX,sightY){
# 
# 	// Get all unique points
# 	var points = (function(segments){
# 		var a = [];
# 		segments.forEach(function(seg){
# 			a.push(seg.a,seg.b);
# 		});
# 		return a;
# 	})(segments);
# 	var uniquePoints = (function(points){
# 		var set = {};
# 		return points.filter(function(p){
# 			var key = p.x+","+p.y;
# 			if(key in set){
# 				return false;
# 			}else{
# 				set[key]=true;
# 				return true;
# 			}
# 		});
# 	})(points);
# 
# 	// Get all angles
# 	var uniqueAngles = [];
# 	for(var j=0;j<uniquePoints.length;j++){
# 		var uniquePoint = uniquePoints[j];
# 		var angle = Math.atan2(uniquePoint.y-sightY,uniquePoint.x-sightX);
# 		uniquePoint.angle = angle;
# 		uniqueAngles.push(angle-0.00001,angle,angle+0.00001);
# 	}
# 
# 	// RAYS IN ALL DIRECTIONS
# 	var intersects = [];
# 	for(var j=0;j<uniqueAngles.length;j++){
# 		var angle = uniqueAngles[j];
# 
# 		// Calculate dx & dy from angle
# 		var dx = Math.cos(angle);
# 		var dy = Math.sin(angle);
# 
# 		// Ray from center of screen to mouse
# 		var ray = {
# 			a:{x:sightX,y:sightY},
# 			b:{x:sightX+dx,y:sightY+dy}
# 		};
# 
# 		// Find CLOSEST intersection
# 		var closestIntersect = null;
# 		for(var i=0;i<segments.length;i++){
# 			var intersect = getIntersection(ray,segments[i]);
# 			if(!intersect) continue;
# 			if(!closestIntersect || intersect.param<closestIntersect.param){
# 				closestIntersect=intersect;
# 			}
# 		}
# 
# 		// Intersect angle
# 		if(!closestIntersect) continue;
# 		closestIntersect.angle = angle;
# 
# 		// Add to list of intersects
# 		intersects.push(closestIntersect);
# 
# 	}
# 
# 	// Sort intersects by angle
# 	intersects = intersects.sort(function(a,b){
# 		return a.angle-b.angle;
# 	});
# 
# 	// Polygon is intersects, in order of angle
# 	return intersects;
# 
# }
# 각 꼭짓점 방향 및 양옆 0.00001 라디안으로 광선을 발사하고
# 가장 가까운 교점을 각도순 정렬한다. 
def visibility(origin, edges):
    uniquePoints = set()
    for edge in edges:
        for point in edge:
            uniquePoints.add(point)
    uniqueAngles = []
    for uniquePoint in uniquePoints:
        dx = uniquePoint[0] - origin[0]
        dy = uniquePoint[1] - origin[1]
        angle = atan2(dy, dx)

        left_angle = (angle - CORNER_OFFSET) % tau
        center_angle = angle % tau
        right_angle = (angle + CORNER_OFFSET) % tau
        uniqueAngles.append(left_angle)
        uniqueAngles.append(center_angle)
        uniqueAngles.append(right_angle)

    uniqueAngles.sort()
    intersects = []
    for angle in uniqueAngles:
        dx = cos(angle)
        dy = sin(angle)
        direction = (dx, dy)
        closestIntersect = None
        closestIndex = None

        for index in range(len(edges)):
            edge = edges[index]
            distance = ray_segment_distance(origin, direction, edge)
            if distance == None:
                continue

            if closestIntersect == None:
                closestIntersect = distance
                closestIndex = index
            elif distance < closestIntersect:
                closestIntersect = distance
                closestIndex = index

        if closestIndex != None:
            x = origin[0] + dx * closestIntersect
            y = origin[1] + dy * closestIntersect
            intersects.append(((x, y), closestIndex))
    return intersects


# Pygame 화면 출력과 Sight & Light
# https://www.pygame.org/docs/ref/draw.html
# https://ncase.me/sight-and-light/
def render(screen, origin, rectangles, edges, show_rays):
    import pygame

    hits = visibility(origin, edges)
    screen.fill((0, 0, 33))

    # 교점을 연결해서 광원이 보이는 영역을 그린다.
    points = []
    for point, edge_index in hits:
        points.append(point)
    if len(hits) >= 3:
        pygame.draw.polygon(screen, (90, 77, 52), points)

    if show_rays:
        for point, edge_index in hits:
            pygame.draw.line(screen, (152, 128, 79), origin, point)

    for rect in rectangles:
        pygame.draw.rect(screen, (0, 46, 61), rect)

    pygame.draw.circle(screen, (255, 223, 147), origin, 6)



def main():
    import pygame

    pygame.display.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("2D light and shadows | R: rays | Esc: quit")
    # 화면 경계와 장애물을 선분으로 만들고 광원의 시작 위치를 정한다.
    clock = pygame.time.Clock()
    rectangles = []
    for obstacle in OBSTACLES:
        rect = pygame.Rect(*obstacle)
        rectangles.append(rect)
    edges = rectangle_edges(0, 0, WIDTH - 1, HEIGHT - 1)
    for obstacle in OBSTACLES:
        edges += rectangle_edges(*obstacle)

    origin = (150, 300)
    show_rays = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    show_rays = not show_rays

        # 광원이 장애물 안이나 화면 밖으로 들어가면 이전 위치를 유지한다.
        x, y = pygame.mouse.get_pos()
        if screen.get_rect().inflate(-4, -4).collidepoint(x, y):
            inside_obstacle = False
            for rect in rectangles:
                if rect.inflate(4, 4).collidepoint(x, y):
                    inside_obstacle = True
                    break
            if inside_obstacle == False:
                origin = (x, y)
        # 장면을 그리고 화면을 갱신하며 초당 프레임 수를 제한한다.
        render(screen, origin, rectangles, edges, show_rays)
        pygame.display.flip()
        clock.tick(60)

    pygame.display.quit()

if __name__ == "__main__":
    main()
