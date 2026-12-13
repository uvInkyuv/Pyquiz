import random
import tkinter as tk

# Цвета приложения
BG = "#171B2E"
CARD = "#242A43"
BLUE = "#5865F2"
GREEN = "#20C997"
RED = "#FF5C70"
WHITE = "#FFFFFF"
GRAY = "#AAB1CC"
YELLOW = "#E5A93D"

# Цвета кнопок с ответами
BUTTON_COLORS = ["#5865F2", "#E85D75", "#E5A93D", "#9B59B6"]

TIME_PER_QUESTION = 15      # секунд на один вопрос
SCORE_FILE = "best_score.txt"

# Вопросы викторины.
# В "correct" лежит сам правильный ответ (текст), так проще перемешивать.
QUESTIONS = [
    {
        "question": "Как вывести текст в Python?",
        "answers": ["print()", "write()", "output()", "text()"],
        "correct": "print()"
    },
    {
        "question": "Как создать переменную в Python?",
        "answers": ["var x = 5", "x = 5", "int x = 5", "let x = 5"],
        "correct": "x = 5"
    },
    {
        "question": "Какой тип данных хранит True и False?",
        "answers": ["str", "int", "bool", "float"],
        "correct": "bool"
    },
    {
        "question": "Как объявить функцию в Python?",
        "answers": ["function", "func", "def", "create"],
        "correct": "def"
    },
    {
        "question": "Какой оператор используется для цикла?",
        "answers": ["if", "for", "def", "return"],
        "correct": "for"
    },
    {
        "question": "Как узнать длину списка?",
        "answers": ["size()", "count()", "len()", "length()"],
        "correct": "len()"
    },
    {
        "question": "Какой символ начинает комментарий в Python?",
        "answers": ["//", "#", "--", "/*"],
        "correct": "#"
    },
    {
        "question": "Как добавить элемент в конец списка?",
        "answers": ["append()", "add()", "push()", "insert_end()"],
        "correct": "append()"
    },
    {
        "question": "Какая структура хранит пары «ключ: значение»?",
        "answers": ["list", "tuple", "dict", "set"],
        "correct": "dict"
    },
    {
        "question": "Как подключить модуль math?",
        "answers": ["include math", "import math", "using math", "require math"],
        "correct": "import math"
    },
]


def load_best_score():
    """Читает лучший результат из файла. Если файла нет - возвращает 0."""
    try:
        with open(SCORE_FILE, "r") as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0


def save_best_score(score):
    with open(SCORE_FILE, "w") as file:
        file.write(str(score))


class PyQuiz:

    def __init__(self, root):
        self.root = root
        self.root.title("PyQuiz")
        self.root.geometry("800x600")     # размер окна, если выйти из полного экрана
        self.root.minsize(800, 600)
        self.root.configure(bg=BG)

        # Запускаемся на весь экран. F11 - включить/выключить, Esc - выйти из него
        self.fullscreen = True
        self.root.attributes("-fullscreen", True)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)

        # Весь интерфейс лежит в этом контейнере, а он стоит по центру окна.
        # Поэтому на любом размере экрана всё выглядит ровно.
        self.container = tk.Frame(self.root, bg=BG)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        self.questions = []
        self.score = 0
        self.question_index = 0
        self.answered = False

        self.time_left = TIME_PER_QUESTION
        self.timer_id = None

        self.show_start()

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        self.fullscreen = False
        self.root.attributes("-fullscreen", False)

    def clear_screen(self):
        # Останавливаем таймер и удаляем всё с экрана
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        for widget in self.container.winfo_children():
            widget.destroy()

    # ---------- Стартовый экран ----------

    def show_start(self):
        self.clear_screen()

        tk.Label(
            self.container, text="PyQuiz",
            font=("Arial", 42, "bold"), fg=BLUE, bg=BG
        ).pack(pady=(0, 10))

        tk.Label(
            self.container, text="Проверь свои знания Python!",
            font=("Arial", 18), fg=WHITE, bg=BG
        ).pack(pady=10)

        tk.Label(
            self.container, text=f"Лучший результат: {load_best_score()}",
            font=("Arial", 14), fg=YELLOW, bg=BG
        ).pack(pady=10)

        tk.Button(
            self.container, text="НАЧАТЬ ИГРУ",
            font=("Arial", 16, "bold"), bg=BLUE, fg=WHITE,
            activebackground="#737DFF", activeforeground=WHITE,
            relief="flat", cursor="hand2", padx=35, pady=18,
            command=self.start_game
        ).pack(pady=(35, 10))

        # В полноэкранном режиме нет крестика, поэтому нужна кнопка выхода
        tk.Button(
            self.container, text="Выйти",
            font=("Arial", 11), bg=BG, fg=GRAY,
            activebackground=BG, activeforeground=WHITE,
            relief="flat", cursor="hand2",
            command=self.root.destroy
        ).pack()

        tk.Label(
            self.container, text="F11 - полный экран вкл/выкл   |   Esc - выйти из полного экрана",
            font=("Arial", 10), fg=GRAY, bg=BG
        ).pack(pady=(30, 0))

    # ---------- Игра ----------

    def start_game(self):
        self.questions = QUESTIONS[:]        # копия списка
        random.shuffle(self.questions)       # перемешиваем вопросы
        self.score = 0
        self.question_index = 0
        self.show_question()

    def show_question(self):
        self.clear_screen()
        self.answered = False
        self.time_left = TIME_PER_QUESTION

        question = self.questions[self.question_index]

        # Перемешиваем варианты ответов
        self.current_answers = question["answers"][:]
        random.shuffle(self.current_answers)

        tk.Label(
            self.container,
            text=f"ВОПРОС {self.question_index + 1} / {len(self.questions)}"
                 f"       |       СЧЁТ: {self.score}",
            font=("Arial", 12, "bold"), fg=GRAY, bg=BG
        ).pack(pady=(0, 5))

        self.timer_label = tk.Label(
            self.container, text=f"ВРЕМЯ: {TIME_PER_QUESTION} сек.",
            font=("Arial", 15, "bold"), fg=YELLOW, bg=BG
        )
        self.timer_label.pack(pady=5)

        # Карточка с вопросом
        card = tk.Frame(self.container, bg=CARD, width=700, height=130)
        card.pack(padx=30, pady=20)
        card.pack_propagate(False)

        tk.Label(
            card, text=question["question"],
            font=("Arial", 19, "bold"), fg=WHITE, bg=CARD, wraplength=650
        ).pack(expand=True)

        # Кнопки с ответами (сетка 2 x 2)
        answers_frame = tk.Frame(self.container, bg=BG)
        answers_frame.pack(pady=10)

        self.answer_buttons = []

        for i, answer in enumerate(self.current_answers):
            button = tk.Button(
                answers_frame, text=answer,
                font=("Arial", 15, "bold"), fg=WHITE, bg=BUTTON_COLORS[i],
                activebackground=BUTTON_COLORS[i], activeforeground=WHITE,
                width=22, height=3, relief="flat", cursor="hand2",
                command=lambda index=i: self.check_answer(index)
            )
            button.grid(row=i // 2, column=i % 2, padx=10, pady=10)
            self.answer_buttons.append(button)

        self.feedback = tk.Label(
            self.container, text="Выбери правильный ответ!",
            font=("Arial", 13, "bold"), fg=GRAY, bg=BG
        )
        self.feedback.pack(pady=10)

        self.update_timer()

    def update_timer(self):
        if self.answered:
            return

        self.timer_label.config(
            text=f"ВРЕМЯ: {self.time_left} сек.",
            fg=RED if self.time_left <= 5 else YELLOW
        )

        if self.time_left <= 0:
            self.finish_question(chosen=None)
            return

        self.time_left -= 1
        self.timer_id = self.root.after(1000, self.update_timer)

    def check_answer(self, index):
        if self.answered:
            return
        self.finish_question(chosen=index)

    def finish_question(self, chosen):
        """Подводим итог вопроса. chosen=None - время вышло."""
        self.answered = True

        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        correct_text = self.questions[self.question_index]["correct"]

        if chosen is None:
            self.feedback.config(text="Время вышло!", fg=RED)
        elif self.current_answers[chosen] == correct_text:
            # Чем больше времени осталось, тем больше очков
            points = 100 + self.time_left * 10
            self.score += points
            self.feedback.config(text=f"Правильно! +{points} очков", fg=GREEN)
        else:
            self.feedback.config(text="Неправильно!", fg=RED)

        # Подсвечиваем кнопки: верный - зелёный, неверный - красный
        for i, button in enumerate(self.answer_buttons):
            if self.current_answers[i] == correct_text:
                button.config(bg=GREEN)
            elif i == chosen:
                button.config(bg=RED)
            button.config(state="disabled")

        self.root.after(1500, self.next_question)

    def next_question(self):
        self.question_index += 1

        if self.question_index < len(self.questions):
            self.show_question()
        else:
            self.show_result()

    # ---------- Результат ----------

    def show_result(self):
        self.clear_screen()

        best = load_best_score()
        is_record = self.score > best
        if is_record:
            save_best_score(self.score)
            best = self.score

        tk.Label(
            self.container, text="ИГРА ЗАВЕРШЕНА!",
            font=("Arial", 30, "bold"), fg=BLUE, bg=BG
        ).pack(pady=(0, 20))

        tk.Label(
            self.container, text=str(self.score),
            font=("Arial", 54, "bold"), fg=GREEN, bg=BG
        ).pack(pady=10)

        tk.Label(
            self.container, text="очков",
            font=("Arial", 16), fg=WHITE, bg=BG
        ).pack()

        if is_record:
            text = "НОВЫЙ РЕКОРД!"
        else:
            text = f"Лучший результат: {best}"

        tk.Label(
            self.container, text=text,
            font=("Arial", 16, "bold"), fg=YELLOW, bg=BG
        ).pack(pady=15)

        tk.Button(
            self.container, text="ИГРАТЬ СНОВА",
            font=("Arial", 15, "bold"), bg=BLUE, fg=WHITE,
            activebackground="#737DFF", activeforeground=WHITE,
            relief="flat", cursor="hand2", padx=30, pady=15,
            command=self.start_game
        ).pack(pady=25)

        tk.Button(
            self.container, text="В главное меню",
            font=("Arial", 11), bg=BG, fg=GRAY,
            activebackground=BG, activeforeground=WHITE,
            relief="flat", command=self.show_start
        ).pack()


# Запуск приложения
root = tk.Tk()
app = PyQuiz(root)
root.mainloop()