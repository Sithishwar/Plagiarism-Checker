import heapq

class Node:
    def __init__(self, x, y, cost, heuristic, parent=None):
        self.x = x
        self.y = y
        self.cost = cost
        self.heuristic = heuristic
        self.parent = parent

    def total_cost(self):
        return self.cost + self.heuristic

    def __lt__(self, other):
        return self.total_cost() < other.total_cost()


class MazeSolver:
    def __init__(self, maze):
        self.maze = maze
        self.rows = len(maze)
        self.cols = len(maze[0])
        self.start = self.find_point('S')
        self.end = self.find_point('E')

    def find_point(self, char):
        for i in range(self.rows):
            for j in range(self.cols):
                if self.maze[i][j] == char:
                    return (i, j)
        return None

    def heuristic(self, x, y):
        # Manhattan distance
        return abs(x - self.end[0]) + abs(y - self.end[1])

    def is_valid(self, x, y):
        return 0 <= x < self.rows and 0 <= y < self.cols and self.maze[x][y] != '#'

    def reconstruct_path(self, node):
        path = []
        while node:
            path.append((node.x, node.y))
            node = node.parent
        return path[::-1]

    def solve(self):
        start_node = Node(self.start[0], self.start[1], 0, self.heuristic(*self.start))
        open_list = []
        heapq.heappush(open_list, start_node)
        visited = set()

        while open_list:
            current = heapq.heappop(open_list)

            if (current.x, current.y) == self.end:
                return self.reconstruct_path(current)

            visited.add((current.x, current.y))

            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                nx, ny = current.x + dx, current.y + dy

                if self.is_valid(nx, ny) and (nx, ny) not in visited:
                    new_cost = current.cost + 1
                    heuristic = self.heuristic(nx, ny)
                    heapq.heappush(open_list, Node(nx, ny, new_cost, heuristic, current))
        return None


def load_maze(filename):
    with open(filename, 'r') as f:
        return [list(line.strip()) for line in f.readlines()]


def print_path(maze, path):
    for (x, y) in path:
        if maze[x][y] not in ('S', 'E'):
            maze[x][y] = '*'
    for row in maze:
        print(' '.join(row))


if __name__ == "__main__":
    maze = load_maze("maze.txt")  # Load maze from a text file

    solver = MazeSolver(maze)
    path = solver.solve()

    if path:
        print("\n✅ Shortest path found!\n")
        print_path(maze, path)
    else:
        print("\n❌ No path found!")
