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
# CONFIGURAR CARPETAS
# -----------------------------

BASE_DIR = os.path.dirname(__file__)
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -----------------------------
# FUENTES
# -----------------------------

pdfmetrics.registerFont(TTFont("Avenir", os.path.join(FONTS_DIR,"AvenirNext-Regular.ttf")))
pdfmetrics.registerFont(TTFont("AvenirBold", os.path.join(FONTS_DIR,"AvenirNext-Bold.ttf")))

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
# COLOCAR PALABRA
# -----------------------------

def place_word(grid, word, max_overlap=1):

    size = len(grid)

    directions = [
        (1,0),(-1,0),(0,1),(0,-1),
        (1,1),(1,-1),(-1,1),(-1,-1)
    ]

    for _ in range(200):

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

    solution_words = []

    words = sorted(words, key=len, reverse=True)

    for word in words:

        pos = place_word(grid,word)

        if pos:
            solution_words.append(pos)

    fill_grid(grid)

    return grid, solution_words


# -----------------------------
# GRID POSITION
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

    solution_set = set()

    if solution:
        for word in solution:
            solution_set.update(word)

    for r,row in enumerate(grid):

        for c,letter in enumerate(row):

            x = start_x + c*cell + cell/3
            y = start_y - r*cell - cell/1.5

            if solution:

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
# LINEA REDONDEADA SOLUCION
# -----------------------------

def draw_solution_lines(pdf, solution_words, start_x, start_y, cell):

    pdf.setStrokeColorRGB(0,0,0)
    pdf.setLineWidth(1)
    pdf.setLineCap(1)

    for word_positions in solution_words:

        r1,c1 = word_positions[0]
        r2,c2 = word_positions[-1]

        x1 = start_x + c1*cell + cell/2
        y1 = start_y - r1*cell - cell/2

        x2 = start_x + c2*cell + cell/2
        y2 = start_y - r2*cell - cell/2

        pdf.line(x1,y1,x2,y2)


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

    start_x, start_y = calculate_grid_position(len(grid), cell)

    draw_grid(pdf,grid,start_x,start_y,cell,solution)

    if solution:
        draw_solution_lines(pdf,solution,start_x,start_y,cell)

    draw_words(pdf,words)

    draw_footer(pdf,page)


# -----------------------------
# MAIN
# -----------------------------

def main():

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
        raise ValueError("No hay suficientes palabras")
    
    topic = os.path.splitext(os.path.basename(words_file))[0]

    output_dir = f"output/{topic}"

    ensure_dir(output_dir)

    puzzles_pdf = canvas.Canvas(f"{output_dir}/{title}_puzzles.pdf", pagesize=letter)
    solutions_pdf = canvas.Canvas(f"{output_dir}/{title}_soluciones.pdf", pagesize=letter)

    word_index = 0
    page = 1

    for i in range(total):

        if word_index + words_per <= len(words):

            puzzle_words = words[word_index:word_index+words_per]
            word_index += words_per

        else:

            puzzle_words = random.sample(words,words_per)

        grid, solution = generate_puzzle(puzzle_words,grid_size)

        draw_puzzle(puzzles_pdf,grid,puzzle_words,title,i+1,page)
        puzzles_pdf.showPage()

        draw_puzzle(solutions_pdf,grid,puzzle_words,f"SOLUCION {title}",i+1,page,solution)
        solutions_pdf.showPage()

        page += 1

    puzzles_pdf.save()
    solutions_pdf.save()

    print("✅ Puzzles generados en /output")


if __name__ == "__main__":
    main()
