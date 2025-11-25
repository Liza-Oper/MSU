from flask import Flask, render_template, request

app = Flask(__name__)

def generate_magic_square(n: int, start: int):
    """
    Универсальный алгоритм для магического квадрата любого порядка n>=3.
    Поддерживаются:
    - нечетный порядок (Сиамский метод)
    - кратный 4 (метод двойной четности)
    - четный, но не кратный 4 (метод Люкс)
    """
    # Нечетный порядок (Сиамский метод)
    if n % 2 == 1:
        square = [[0] * n for _ in range(n)]
        num, i, j = start, 0, n // 2
        for _ in range(n * n):
            square[i][j] = num
            num += 1
            ni, nj = (i - 1) % n, (j + 1) % n
            if square[ni][nj]:
                i = (i + 1) % n
            else:
                i, j = ni, nj
        return square

    # Двойная четность (n % 4 == 0)
    if n % 4 == 0:
        square = [[0] * n for _ in range(n)]
        total = n * n
        for i in range(n):
            for j in range(n):
                idx = i * n + j
                if (i % 4 == j % 4) or ((i % 4 + j % 4) == 3):
                    square[i][j] = start + idx
                else:
                    square[i][j] = start + total - 1 - idx
        return square

    # Одинарная четность (n = 4k + 2) — метод Люкс
    m = n // 2
    # построим маленький квадрат порядка m
    quarter = generate_magic_square(m, 0)
    # четыре квadrанта
    A = [[quarter[i][j]             for j in range(m)] for i in range(m)]
    B = [[quarter[i][j] + 2*m*m     for j in range(m)] for i in range(m)]
    C = [[quarter[i][j] + 3*m*m     for j in range(m)] for i in range(m)]
    D = [[quarter[i][j] +   m*m     for j in range(m)] for i in range(m)]

    # собираем итоговую матрицу
    square = [[0] * n for _ in range(n)]
    for i in range(m):
        for j in range(m):
            square[i][j]         = A[i][j] + start
            square[i][j+m]       = D[i][j] + start
            square[i+m][j]       = C[i][j] + start
            square[i+m][j+m]     = B[i][j] + start

    # перестановка столбцов
    k = (n - 2) // 4
    # левые k
    for i in range(m):
        for j in range(k):
            square[i][j], square[i+m][j] = square[i+m][j], square[i][j]
    # правые k
    for i in range(m):
        for j in range(k):
            j2 = n - 1 - j
            square[i][j2], square[i+m][j2] = square[i+m][j2], square[i][j2]
    # плюс средний столбец из левой части
    j_mid = k
    for i in range(m):
        square[i][j_mid], square[i+m][j_mid] = square[i+m][j_mid], square[i][j_mid]

    return square

@app.route('/', methods=['GET', 'POST'])
def index():
    square = None
    magic_sum = None
    order, start = 3, 1
    if request.method == 'POST':
        order = int(request.form['order'])
        start = int(request.form['start'])
        square = generate_magic_square(order, start)
        magic_sum = order * (2 * start + order * order - 1) // 2
    return render_template('index.html',
                           square=square,
                           magic_sum=magic_sum,
                           order=order,
                           start=start)

if __name__ == '__main__':
    app.run(debug=True)
