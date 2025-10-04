import tkinter as tk
from tkinter import messagebox
import random

# Определение уровней сложности: (строки, столбцы, количество мин)
DIFFICULTIES = {
    "Лёгкий": (8, 8, 10),
    "Средний": (12, 12, 20),
    "Сложный": (16, 16, 40)
}


class Cell:
    """Класс отдельной клетки на игровом поле."""
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.adjacent_mines = 0
        self.button = None


class Minesweeper:
    """Основной класс игры Сапёр."""
    def __init__(self, master):
        self.master = master
        self.master.title("")  # Удаляем заголовок окна

        self.difficulty = "Средний"
        self.time_left = 300
        self.timer_running = False

        self.timer_label = tk.Label(
            self.master, text="Осталось: 05:00", font=("Arial", 14)
        )
        self.timer_label.pack(pady=5)

        self.create_menu()

        self.frame = tk.Frame(self.master)
        self.frame.pack()

        self.reset_game()

    def create_menu(self):
        """Создание верхнего меню."""
        menubar = tk.Menu(self.master)
        game_menu = tk.Menu(menubar, tearoff=0)

        for level in DIFFICULTIES.keys():
            game_menu.add_command(label=level, command=lambda l=level: self.set_difficulty(l))

        game_menu.add_separator()
        game_menu.add_command(label="Перезапустить", command=self.reset_game)
        game_menu.add_command(label="Выход", command=self.master.quit)

        menubar.add_cascade(label="Игра", menu=game_menu)
        self.master.config(menu=menubar)

    def set_difficulty(self, level):
        """Установить уровень сложности и перезапустить игру."""
        self.difficulty = level
        self.reset_game()

    def reset_game(self):
        """Перезапуск текущей игры."""
        # Очистка предыдущего поля
        for widget in self.frame.winfo_children():
            widget.destroy()

        rows, cols, mines = DIFFICULTIES[self.difficulty]
        self.grid_size = (rows, cols)
        self.num_mines = mines
        self.remaining_cells = rows * cols - mines
        self.game_over = False
        self.time_left = 300
        self.timer_running = True

        # Создание поля
        self.cells = [[Cell(r, c) for c in range(cols)] for r in range(rows)]

        for r in range(rows):
            for c in range(cols):
                btn = tk.Button(
                    self.frame, width=2, height=1,
                    font=("Arial", 14), relief=tk.RAISED
                )
                btn.grid(row=r, column=c)
                btn.bind("<Button-1>", lambda e, row=r, col=c: self.reveal_cell(row, col))
                btn.bind("<Button-3>", lambda e, row=r, col=c: self.toggle_flag(row, col))
                self.cells[r][c].button = btn

        self.place_mines()
        self.calculate_adjacent_mines()
        self.update_timer()

    def place_mines(self):
        """Случайная расстановка мин на поле."""
        rows, cols = self.grid_size
        positions = set()

        while len(positions) < self.num_mines:
            r = random.randint(0, rows - 1)
            c = random.randint(0, cols - 1)
            if not self.cells[r][c].is_mine:
                self.cells[r][c].is_mine = True
                positions.add((r, c))

    def calculate_adjacent_mines(self):
        """Вычисление количества мин вокруг каждой клетки."""
        rows, cols = self.grid_size
        directions = [(-1, -1), (-1, 0), (-1, 1),
                      (0, -1),          (0, 1),
                      (1, -1),  (1, 0), (1, 1)]

        for r in range(rows):
            for c in range(cols):
                if self.cells[r][c].is_mine:
                    continue
                count = 0
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        if self.cells[nr][nc].is_mine:
                            count += 1
                self.cells[r][c].adjacent_mines = count

    def reveal_cell(self, row, col):
        """Открыть клетку по левому клику мыши."""
        cell = self.cells[row][col]

        if self.game_over or cell.is_revealed or cell.is_flagged:
            return

        cell.is_revealed = True
        cell.button.config(relief=tk.SUNKEN, state=tk.DISABLED)

        if cell.is_mine:
            cell.button.config(text='💣', background='red')
            self.end_game(False)
        else:
            self.remaining_cells -= 1
            if cell.adjacent_mines > 0:
                cell.button.config(
                    text=str(cell.adjacent_mines), disabledforeground='blue'
                )
            else:
                cell.button.config(text='', disabledforeground='black')
                self.reveal_neighbors(row, col)

            if self.remaining_cells == 0:
                self.end_game(True)

    def toggle_flag(self, row, col):
        """Установить или снять флаг по правому клику мыши."""
        if self.game_over:
            return

        cell = self.cells[row][col]

        if cell.is_revealed:
            return

        if not cell.is_flagged:
            cell.button.config(text='🚩', disabledforeground='orange')
            cell.is_flagged = True
        else:
            cell.button.config(text='')
            cell.is_flagged = False

    def reveal_neighbors(self, row, col):
        """Рекурсивное открытие соседних клеток без мин."""
        directions = [(-1, -1), (-1, 0), (-1, 1),
                      (0, -1),          (0, 1),
                      (1, -1),  (1, 0), (1, 1)]

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.grid_size[0] and 0 <= nc < self.grid_size[1]:
                neighbor = self.cells[nr][nc]
                if not neighbor.is_revealed and not neighbor.is_mine and not neighbor.is_flagged:
                    self.reveal_cell(nr, nc)

    def update_timer(self):
        """Обновление таймера каждую секунду."""
        if self.timer_running and not self.game_over:
            minutes = self.time_left // 60
            seconds = self.time_left % 60
            self.timer_label.config(text=f"Осталось: {minutes:02}:{seconds:02}")
            self.time_left -= 1

            if self.time_left < 0:
                self.end_game(False)
                return

            self.master.after(1000, self.update_timer)

    def end_game(self, won):
        """Завершение игры: победа или поражение."""
        self.game_over = True
        self.timer_running = False

        for row in self.cells:
            for cell in row:
                if cell.is_mine:
                    cell.button.config(text='💣', disabledforeground='black')
                cell.button.config(state=tk.DISABLED)

        if won:
            msg = "Победаааааа!"
        elif self.time_left < 0:
            msg = "Время вышло!"
        else:
            msg = "Вы проиграли!"

        messagebox.showinfo("Результат", msg)


def main():
    """Запуск игры."""
    root = tk.Tk()
    app = Minesweeper(root)
    root.mainloop()


if __name__ == '__main__':
    main()
