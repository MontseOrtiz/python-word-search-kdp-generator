# import random
# import string
# import json
# import sys

# from reportlab.lib.pagesizes import letter
# from reportlab.pdfgen import canvas

# from reportlab.pdfbase import pdfmetrics
# from reportlab.pdfbase.ttfonts import TTFont


# # registrar fuentes
# pdfmetrics.registerFont(TTFont("Avenir", "AvenirNext-Regular.ttf"))
# pdfmetrics.registerFont(TTFont("AvenirBold", "AvenirNext-Bold.ttf"))


# # -----------------------------
# # CARGAR ARCHIVOS
# # -----------------------------

# def load_words(file):

#     with open(file) as f:
#         return [w.strip().upper() for w in f.readlines()]


# def load_config(file):

#     with open(file) as f:
#         return json.load(f)


# # -----------------------------
# # CREAR GRID
# # -----------------------------

# def create_grid(size):

#     return [["" for _ in range(size)] for _ in range(size)]


# def fill_grid(grid):

#     for r in range(len(grid)):
#         for c in range(len(grid)):

#             if grid[r][c] == "":
#                 grid[r][c] = random.choice(string.ascii_uppercase)


# # -----------------------------
# # COLOCAR PALABRAS
# # -----------------------------

# def place_word(grid, word, max_overlap=1):
    
#     size = len(grid)

#     directions = [
#         (1,0),(-1,0),(0,1),(0,-1),
#         (1,1),(1,-1),(-1,1),(-1,-1)
#     ]

#     for _ in range(200):

#         dr, dc = random.choice(directions)

#         r = random.randint(0,size-1)
#         c = random.randint(0,size-1)

#         positions = []
#         overlap = 0
#         ok = True

#         for i,letter in enumerate(word):

#             rr = r + dr*i
#             cc = c + dc*i

#             if rr < 0 or rr >= size or cc < 0 or cc >= size:
#                 ok = False
#                 break

#             current = grid[rr][cc]

#             if current == "":
#                 positions.append((rr,cc))

#             elif current == letter:

#                 overlap += 1

#                 if overlap > max_overlap:
#                     ok = False
#                     break

#                 positions.append((rr,cc))

#             else:
#                 ok = False
#                 break

#         if ok:

#             for i,(rr,cc) in enumerate(positions):
#                 grid[rr][cc] = word[i]

#             return positions

#     return []


# # -----------------------------
# # GENERAR PUZZLE
# # -----------------------------

# def generate_puzzle(words, size):

#     grid = create_grid(size)

#     solution_positions = []
    
#     # colocar primero palabras largas
#     words = sorted(words, key=len, reverse=True)

#     for word in words:

#         pos = place_word(grid,word)
#         if pos:
#             solution_positions.extend(pos)

#     fill_grid(grid)

#     return grid, solution_positions


# # -----------------------------
# # DIBUJAR GRID
# # -----------------------------

# def draw_grid(pdf, grid, start_x, start_y, cell, solution=None):

#     size = len(grid)

#     width = size * cell
#     height = size * cell
    
#     pdf.rect(start_x, start_y-height, width, height)
    
#     solution_set = set(solution) if solution else None

#     for r,row in enumerate(grid):

#         for c,letter in enumerate(row):

#             x = start_x + c*cell + cell/3
#             y = start_y - r*cell - cell/1.5

#             # -------------------------
#             # SI ES PÁGINA DE SOLUCIÓN
#             # -------------------------
#             if solution_set is not None:

#                 if (r,c) in solution_set:

#                     pdf.setFont("AvenirBold",12)
#                     pdf.setFillColorRGB(0,0,0)

#                 else:

#                     pdf.setFont("Avenir",12)
#                     pdf.setFillColorRGB(0.75,0.75,0.75)

#             # -------------------------
#             # PUZZLE NORMAL
#             # -------------------------
#             else:

#                 pdf.setFont("Avenir",12)
#                 pdf.setFillColorRGB(0,0,0)

#             pdf.drawString(x,y,letter)


# # -----------------------------
# # DIBUJAR PALABRAS
# # -----------------------------

# def draw_words(pdf, words):

#     start_x = 90
#     start_y = 260

#     col_width = 120
#     row_height = 18

#     pdf.setFont("Avenir",12)
#     pdf.setFillColorRGB(0,0,0)

#     for i,word in enumerate(words):

#         col = i // 5
#         row = i % 5

#         x = start_x + col*col_width
#         y = start_y - row*row_height

#         pdf.drawString(x,y,word)

# # -----------------------------
# # CENTRAR GRID EN LA PÁGINA
# # -----------------------------

# def calculate_grid_position(pdf, grid_size, cell):

#     page_width, page_height = letter

#     grid_width = grid_size * cell
#     grid_height = grid_size * cell

#     start_x = (page_width - grid_width) / 2

#     # dejamos espacio para el titulo arriba
#     start_y = page_height - 120

#     return start_x, start_y

# # -----------------------------
# # FOOTER
# # -----------------------------

# def draw_footer(pdf, page):

#     pdf.setFont("Avenir",10)
#     pdf.drawCentredString(300,30,str(page))


# # -----------------------------
# # DIBUJAR PUZZLE COMPLETO
# # -----------------------------

# def draw_puzzle(pdf, grid, words, title, number, page, solution=None):

#     pdf.setFont("AvenirBold",24)
#     pdf.drawCentredString(300,740,f"{title} #{number}")

#     # start_x = 100
#     # start_y = 650
#     cell = 22
    
#     grid_size = len(grid)

#     start_x, start_y = calculate_grid_position(pdf, grid_size, cell)

#     draw_grid(pdf,grid,start_x,start_y,cell,solution)

#     draw_words(pdf,words)

#     draw_footer(pdf,page)


# # -----------------------------
# # MAIN
# # -----------------------------

# def main():

#     config_file = sys.argv[1]
#     words_file = sys.argv[2]

#     config = load_config(config_file)
#     words = load_words(words_file)

#     title = config["title"]
#     grid_size = config["grid_size"]
#     words_per = config["words_per_puzzle"]
#     total = config["total_puzzles"]
    
#     words = [w for w in words if len(w) <= grid_size]
    
#     if len(words) < words_per:
#     raise ValueError("No hay suficientes palabras para generar puzzles")

#     puzzles_pdf = canvas.Canvas(f"{title}_puzzles.pdf", pagesize=letter)
#     solutions_pdf = canvas.Canvas(f"{title}_soluciones.pdf", pagesize=letter)

#     word_index = 0
#     page = 1

#     for i in range(total):

#         if word_index + words_per <= len(words):

#             puzzle_words = words[word_index:word_index+words_per]
#             word_index += words_per

#         else:

#             puzzle_words = random.sample(words,words_per)

#         grid, solution = generate_puzzle(puzzle_words,grid_size)

#         draw_puzzle(puzzles_pdf,grid,puzzle_words,title,i+1,page)
#         puzzles_pdf.showPage()

#         draw_puzzle(solutions_pdf,grid,puzzle_words,f"SOLUCION {title}",i+1,page,solution)
#         solutions_pdf.showPage()

#         page += 1

#     puzzles_pdf.save()
#     solutions_pdf.save()


# if __name__ == "__main__":
#     main()

import random
import string
import json
import sys
import os

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# -----------------------------
# FUENTES
# -----------------------------

pdfmetrics.registerFont(TTFont("Avenir", "fonts/AvenirNext-Regular.ttf"))
pdfmetrics.registerFont(TTFont("AvenirBold", "fonts/AvenirNext-Bold.ttf"))


# -----------------------------
# UTILIDADES
# -----------------------------

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)


# -----------------------------
# CARGAR ARCHIVOS
# -----------------------------

def load_words(file):

    with open(file) as f:
        words = [w.strip().upper() for w in f.readlines()]

    return words


def load_config(file):

    with open(file) as f:
        return json.load(f)


# -----------------------------
# GRID
# -----------------------------

def create_grid(size):

    return [["" for _ in range(size)] for _ in range(size)]


def fill_grid(grid):

    for r in range(len(grid)):
        for c in range(len(grid)):

            if grid[r][c] == "":
                grid[r][c] = random.choice(string.ascii_uppercase)


# -----------------------------
# COLOCAR PALABRAS
# -----------------------------

def place_word(grid, word, max_overlap=1):

    size = len(grid)

    directions = [
        (1,0),(-1,0),(0,1),(0,-1),
        (1,1),(1,-1),(-1,1),(-1,-1)
    ]

    for _ in range(300):

        dr, dc = random.choice(directions)

        r = random.randint(0,size-1)
        c = random.randint(0,size-1)

        positions = []
        overlap = 0
        ok = True

        for i,letter in enumerate(word):

            rr = r + dr*i
            cc = c + dc*i

            if rr < 0 or rr >= size or cc < 0 or cc >= size:
                ok = False
                break

            current = grid[rr][cc]

            if current == "":
                positions.append((rr,cc))

            elif current == letter:

                overlap += 1

                if overlap > max_overlap:
                    ok = False
                    break

                positions.append((rr,cc))

            else:
                ok = False
                break

        if ok:

            for i,(rr,cc) in enumerate(positions):
                grid[rr][cc] = word[i]

            return positions

    return []


# -----------------------------
# GENERAR PUZZLE
# -----------------------------

def generate_puzzle(words, size):

    grid = create_grid(size)

    solution_positions = []

    words = sorted(words, key=len, reverse=True)

    for word in words:

        pos = place_word(grid,word)

        if not pos:
            return None,None

        solution_positions.extend(pos)

    fill_grid(grid)

    return grid, solution_positions


# -----------------------------
# GRID POSICIÓN
# -----------------------------

def calculate_grid_position(grid_size, cell):

    page_width, page_height = letter

    grid_width = grid_size * cell

    start_x = (page_width - grid_width) / 2
    start_y = page_height - 120

    return start_x, start_y


# -----------------------------
# DIBUJAR GRID
# -----------------------------

def draw_grid(pdf, grid, start_x, start_y, cell, solution=None):

    size = len(grid)

    width = size * cell
    height = size * cell

    pdf.rect(start_x, start_y-height, width, height)

    solution_set = set(solution) if solution else None

    for r,row in enumerate(grid):

        for c,letter in enumerate(row):

            x = start_x + c*cell + cell/3
            y = start_y - r*cell - cell/1.5

            if solution_set is not None:

                if (r,c) in solution_set:

                    pdf.setFont("AvenirBold",12)
                    pdf.setFillColorRGB(0,0,0)

                else:

                    pdf.setFont("Avenir",12)
                    pdf.setFillColorRGB(0.75,0.75,0.75)

            else:

                pdf.setFont("Avenir",12)
                pdf.setFillColorRGB(0,0,0)

            pdf.drawString(x,y,letter)


# -----------------------------
# PALABRAS
# -----------------------------

def draw_words(pdf, words):

    start_x = 90
    start_y = 260

    col_width = 120
    row_height = 18

    pdf.setFont("Avenir",12)
    pdf.setFillColorRGB(0,0,0)

    for i,word in enumerate(words):

        col = i // 5
        row = i % 5

        x = start_x + col*col_width
        y = start_y - row*row_height

        pdf.drawString(x,y,word)


# -----------------------------
# FOOTER
# -----------------------------

def draw_footer(pdf, page):

    pdf.setFont("Avenir",10)
    pdf.drawCentredString(300,30,str(page))


# -----------------------------
# DIBUJAR PUZZLE
# -----------------------------

def draw_puzzle(pdf, grid, words, title, number, page, solution=None):

    pdf.setFont("AvenirBold",24)
    pdf.drawCentredString(300,740,f"{title} #{number}")

    cell = 22

    grid_size = len(grid)

    start_x,start_y = calculate_grid_position(grid_size,cell)

    draw_grid(pdf,grid,start_x,start_y,cell,solution)

    draw_words(pdf,words)

    draw_footer(pdf,page)


# -----------------------------
# MAIN
# -----------------------------

def main():

    if len(sys.argv) != 3:

        print("Uso:")
        print("python generate.py config/default.json words/animales.txt")
        return


    config_file = sys.argv[1]
    words_file = sys.argv[2]

    config = load_config(config_file)
    words = load_words(words_file)

    title = config["title"]
    grid_size = config["grid_size"]
    words_per = config["words_per_puzzle"]
    total = config["total_puzzles"]


    words = [w for w in words if len(w) <= grid_size]

    if len(words) < words_per:

        raise ValueError("No hay suficientes palabras para generar puzzles")


    topic = os.path.splitext(os.path.basename(words_file))[0]

    output_dir = f"output/{topic}"

    ensure_dir(output_dir)


    puzzles_pdf = canvas.Canvas(f"{output_dir}/puzzles.pdf", pagesize=letter)
    solutions_pdf = canvas.Canvas(f"{output_dir}/soluciones.pdf", pagesize=letter)


    word_index = 0
    page = 1


    for i in range(total):

        if word_index + words_per <= len(words):

            puzzle_words = words[word_index:word_index+words_per]

            word_index += words_per

        else:

            puzzle_words = random.sample(words,words_per)


        # asegurar puzzle completo
        while True:

            grid, solution = generate_puzzle(puzzle_words,grid_size)

            if grid is not None:
                break


        draw_puzzle(puzzles_pdf,grid,puzzle_words,title,i+1,page)

        puzzles_pdf.showPage()


        draw_puzzle(
            solutions_pdf,
            grid,
            puzzle_words,
            f"SOLUCION {title}",
            i+1,
            page,
            solution
        )

        solutions_pdf.showPage()


        page += 1


    puzzles_pdf.save()
    solutions_pdf.save()


    print("✔ Puzzles generados en:", output_dir)


if __name__ == "__main__":
    main()
