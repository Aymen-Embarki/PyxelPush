def create_grid(nb_rows, nb_cols, value):
    grid = []
    for row in range(nb_rows):
        line = []
        for col in range(nb_cols):
            line.append(value)
        grid.append(line)
    return grid

def print_grid(grid):
    for row in grid:
        line = "".join(row)
        print(line)

def place(grid, row, col, value):
    if 0 <= row < len(grid) and 0 <= col < len(grid[0]):
        grid[row][col] = value

def place_horizontal(grid, row, col, length, value):
    for i in range(length):
        place(grid, row, col + i, value)

def build_level1():
    level = create_grid(5, 7, "#")

    for row in range(1, 4):
        place_horizontal(level, row, 1, 5, " ")

    place(level, 2, 2, "@")
    place(level, 2, 3, "$")
    place(level, 2, 4, ".")

    return level
print_grid(build_level1())

def build_level2():
    level = create_grid(6, 8, "#")

    for row in range(1, 5):
        place_horizontal(level, row, 1, 6, " ")

    place(level, 2, 2, "@")
    place(level, 2, 3, "$")
    place(level, 3, 3, "$")
    place(level, 2, 5, ".")
    place(level, 4, 3, ".")
    place(level, 3, 5, "#")

    return level

print_grid(build_level2())

def build_level3():
    level = create_grid(7, 9, "#")

    for row in range(1, 6):
        place_horizontal(level, row, 1, 7, " ")

    place(level, 3, 6, "#")

    place(level, 2, 2, "@")
    place(level, 2, 4, "$")
    place(level, 3, 4, "$")
    place(level, 4, 4, "$")
    place(level, 2, 6, ".")
    place(level, 4, 2, ".")
    place(level, 5, 6, ".")

    return level

print_grid(build_level3())