import tkinter as tk
import random
import time
import string


class TypingTestApp:  # Создаем главный класс нашего приложения
    def __init__(self, root):  # Метод инициализации, запускается при создании объекта класса
        self.root = root  # Сохраняем ссылку на главное окно приложения в переменную self.root
        self.root.title("Тест на скорость печати")  # Устанавливаем текстовый заголовок окна

        # --- Настройки окна ---
        self.root.attributes("-fullscreen", True)  # Делаем окно полноэкранным по умолчанию
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen",
                                                                  False))  # При нажатии Esc выходим из полного экрана

        # --- Цветовая палитра ---
        self.colors = {  # Создаем словарь с цветами, чтобы легко менять их в одном месте
            "bg": "#121212",  # Основной графитовый цвет фона
            "plate_bg": "#1E1E1E",  # Чуть более светлый фон для выделения плашек
            "fg": "#E0E0E0",  # Светло-серый, почти белый цвет для текста
            "accent": "#40E0D0",  # Бирюзовый цвет для акцентов
            "accent_hover": "#48D1CC",  # Более светлый бирюзовый для кнопок
            "kb_bg": "#2A2A2A",  # Цвет фона для клавиш на экранной клавиатуре
            "kb_active": "#40E0D0",  # Цвет подсветки клавиши при её нажатии
            "error": "#FF6B6B"  # Мягкий красный цвет для индикации ошибок ввода
        }
        self.root.configure(bg=self.colors["bg"])  # Красим главное окно в базовый цвет фона

        # --- Языки и раскладки ---
        self.current_lang = "en"  # Устанавливаем английский язык по умолчанию
        self.layouts = {  # Словарь с раскладками клавиатуры (только строчные буквы)
            "en": [  # Английская раскладка (список списков)
                ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'],
                ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'],
                ['z', 'x', 'c', 'v', 'b', 'n', 'm'],
                ['space']  # Отдельная кнопка пробела
            ],
            "ru": [  # Русская раскладка
                ['й', 'ц', 'у', 'к', 'е', 'н', 'г', 'ш', 'щ', 'з', 'х', 'ъ'],
                ['ф', 'ы', 'в', 'а', 'п', 'р', 'о', 'л', 'д', 'ж', 'э'],
                ['я', 'ч', 'с', 'м', 'и', 'т', 'ь', 'б', 'ю'],
                ['space']
            ]
        }
        self.ru_alphabet = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"  # Русский алфавит для генерации текста

        # --- Переменные для логики игры ---
        self.difficulty = tk.StringVar(
            value="medium")  # Переменная Tkinter для хранения выбранной сложности (по умолчанию "medium")
        self.is_running = False  # Флаг: идет ли сейчас игра (False - нет, True - да)
        self.total_chars_typed = 0  # Счетчик общего количества напечатанных символов
        self.start_time = 0  # Переменная для сохранения времени старта
        self.current_text = ""  # Переменная для хранения текста, который нужно напечатать
        self.key_buttons = {}  # Словарь для хранения кнопок клавиатуры (чтобы их подсвечивать)

        # --- Центрирующий контейнер ---
        self.main_container = tk.Frame(self.root, bg=self.colors["bg"])  # Создаем невидимый блок-контейнер
        self.main_container.place(relx=0.5, rely=0.5, anchor="center")  # Ставим этот блок ровно по центру экрана

        # Запускаем методы отрисовки интерфейса
        self.setup_ui()  # Строим кнопки, надписи и поле ввода
        self.draw_keyboard()  # Рисуем экранную клавиатуру

        # --- Привязка реальной клавиатуры ---
        self.root.bind("<KeyPress>",
                       self.highlight_key)  # При нажатии кнопки на клавиатуре вызываем функцию highlight_key
        self.root.bind("<KeyRelease>", self.unhighlight_key)  # При отпускании кнопки вызываем unhighlight_key

    def setup_ui(self):  # Метод для создания всех элементов интерфейса
        # Верхняя панель настроек (внутри центрального контейнера)
        settings_frame = tk.Frame(self.main_container, bg=self.colors["bg"])  # Создаем блок для настроек
        settings_frame.pack(pady=20)  # Размещаем его с отступом 20 пикселей сверху и снизу

        # Кнопка смены языка
        self.lang_btn = tk.Button(settings_frame, text="Язык: EN", command=self.toggle_lang,
                                  # Создаем кнопку смены языка
                                  font=("Segoe UI", 12, "bold"), bg=self.colors["accent"],
                                  # Настраиваем шрифт и бирюзовый фон
                                  fg="#000000", relief=tk.FLAT, padx=20, pady=5)  # Черный текст, плоский стиль, отступы
        self.lang_btn.pack(side="left", padx=20)  # Размещаем кнопку слева внутри блока настроек

        # Блок выбора сложности
        diff_frame = tk.Frame(settings_frame, bg=self.colors["bg"])  # Создаем рамку для радиокнопок сложности
        diff_frame.pack(side="left", padx=20)  # Размещаем левее с отступом
        tk.Label(diff_frame, text="Сложность:", font=("Segoe UI", 13, "bold"),  # Текст "Сложность:"
                 bg=self.colors["bg"], fg=self.colors["fg"]).pack(side="left", padx=5)  # Размещаем надпись слева

        # Цикл для создания трех радиокнопок (Легко, Средне, Сложно)
        for text, val in {"Легко": "easy", "Средне": "medium", "Сложно": "hard"}.items():
            rb = tk.Radiobutton(diff_frame, text=text, variable=self.difficulty, value=val,  # Создаем кружочек-выбор
                                font=("Segoe UI", 12, "bold"), bg=self.colors["bg"],  # Настраиваем шрифт и фон
                                fg=self.colors["fg"],
                                selectcolor=self.colors["plate_bg"])  # Цвет текста и цвет кружочка
            rb.pack(side="left")  # Выстраиваем их в ряд слева направо

        # Надпись с текстом-заданием
        self.target_label = tk.Label(self.main_container, text="Настройте параметры и нажмите 'СТАРТ'",
                                     # Создаем текст для печати
                                     font=("Consolas", 24, "bold"), wraplength=900, justify="center",
                                     # Шрифт как у программистов, перенос по ширине
                                     bg=self.colors["bg"], fg=self.colors["fg"],
                                     height=3)  # Задаем фон, цвет текста и фиксированную высоту в 3 строки
        self.target_label.pack(pady=20)  # Размещаем текст на экране

        # Поле для ввода текста
        self.entry = tk.Entry(self.main_container, font=("Consolas", 26, "bold"), width=35, justify="center",
                              # Создаем поле для ввода
                              bg=self.colors["plate_bg"], fg=self.colors["accent"],  # Графитовый фон, бирюзовый текст
                              insertbackground=self.colors["accent"],
                              relief=tk.FLAT)  # Цвет курсора (палочки) тоже бирюзовый
        self.entry.pack(pady=15)  # Размещаем поле ввода
        self.entry.bind("<KeyRelease>",
                        self.check_typing)  # Важно: при каждом отпускании клавиши проверяем, правильно ли введено
        self.entry.config(state='disabled')  # Пока не нажали Старт, блокируем поле ввода

        # Текст для вывода финальных результатов (скорости)
        self.result_label = tk.Label(self.main_container, text="", font=("Segoe UI", 18, "bold"),
                                     bg=self.colors["bg"])  # Изначально пустой текст
        self.result_label.pack(pady=10)  # Размещаем текст под полем ввода

        # Кнопка Старт/Сброс
        self.start_btn = tk.Button(self.main_container, text="СТАРТ", command=self.start_test,
                                   # Кнопка для запуска теста
                                   font=("Segoe UI", 18, "bold"), width=15,  # Крупный шрифт и ширина
                                   bg=self.colors["accent"], fg="#000000",
                                   relief=tk.FLAT)  # Бирюзовый фон, черный текст
        self.start_btn.pack(pady=10)  # Размещаем кнопку Старт

        # Плашка для экранной клавиатуры
        self.plate_frame = tk.Frame(self.main_container, bg=self.colors["plate_bg"], padx=30, pady=30,
                                    # Создаем темно-графитовую плашку с отступами
                                    highlightbackground=self.colors["accent"],
                                    highlightthickness=2)  # Делаем ей бирюзовую рамку толщиной 2 пикселя
        self.plate_frame.pack(pady=20)  # Размещаем плашку

        self.kb_frame = tk.Frame(self.plate_frame,
                                 bg=self.colors["plate_bg"])  # Внутри плашки создаем блок непосредственно для кнопок
        self.kb_frame.pack()  # Размещаем его

    def draw_keyboard(self):  # Метод для рисования кнопок клавиатуры
        for widget in self.kb_frame.winfo_children():  # Проходимся по всем старым кнопкам
            widget.destroy()  # Удаляем их (нужно, чтобы при смене языка клава перерисовывалась заново)
        self.key_buttons.clear()  # Очищаем словарь с кнопками

        layout = self.layouts[self.current_lang]  # Берем раскладку для текущего языка (ru или en)
        for row in layout:  # Проходимся по каждому ряду клавиатуры (верхний, средний, нижний, пробел)
            row_frame = tk.Frame(self.kb_frame,
                                 bg=self.colors["plate_bg"])  # Создаем горизонтальный блок для одного ряда
            row_frame.pack(side="top", pady=5)  # Размещаем ряд
            for char in row:  # Проходимся по каждой букве в ряду
                width = 45 if char != 'space' else 450  # Задаем ширину (45 пикселей для буквы, 450 для пробела)
                text = "ПРОБЕЛ" if char == 'space' else char.upper()  # Текст кнопки: либо ПРОБЕЛ, либо заглавная буква

                # Создаем рамочку для одной кнопки
                btn = tk.Frame(row_frame, width=width, height=55, bg=self.colors["kb_bg"])  # Задаем размер и фон
                btn.pack_propagate(False)  # Запрещаем кнопке сжиматься под размер текста
                btn.pack(side="left", padx=5)  # Размещаем кнопку слева направо с отступом 5px

                # Помещаем текст внутрь рамочки
                lbl = tk.Label(btn, text=text, fg=self.colors["fg"], bg=self.colors["kb_bg"],
                               font=("Segoe UI", 14, "bold"))  # Текст кнопки
                lbl.pack(expand=True, fill="both")  # Растягиваем текст на всю рамочку

                self.key_buttons[char] = (btn, lbl)  # Запоминаем рамочку и текст в словарь, чтобы потом их подсвечивать

    def toggle_lang(self):  # Метод переключения языка
        self.current_lang = "ru" if self.current_lang == "en" else "en"  # Если был en, ставим ru. Иначе ставим en.
        self.lang_btn.config(text=f"Язык: {self.current_lang.upper()}")  # Обновляем текст на кнопке (EN или RU)
        self.draw_keyboard()  # Перерисовываем клавиатуру с новыми буквами

    def generate_random_text(self):  # Метод создания случайного текста
        diff = self.difficulty.get()  # Узнаем, какая сложность выбрана
        chars = string.ascii_lowercase if self.current_lang == "en" else self.ru_alphabet  # Выбираем нужный алфавит
        target_length = 40  # Устанавливаем длину генерируемой строки (40 символов)
        words = []  # Создаем пустой список для слов

        if diff == "easy":  # ЕСЛИ СЛОЖНОСТЬ "ЛЕГКО"
            seq_len = random.randint(2, 4)  # Выбираем длину паттерна (от 2 до 4 букв)
            pattern = ''.join(
                random.choice(chars) for _ in range(seq_len))  # Генерируем случайную комбинацию букв (например "ав")
            repeats = (target_length // (seq_len + 1)) + 1  # Считаем, сколько раз нужно повторить это слово
            words = [pattern] * repeats  # Заполняем список одинаковыми словами

        elif diff == "medium":  # ЕСЛИ СЛОЖНОСТЬ "СРЕДНЕ"
            num_patterns = random.randint(3, 4)  # Будет 3-4 разных коротких слова
            patterns = [''.join(random.choice(chars) for _ in range(random.randint(3, 5))) for _ in
                        range(num_patterns)]  # Генерируем эти слова
            current_len = 0  # Текущая длина текста (пока 0)
            while current_len < target_length:  # Пока текст короче 40 символов
                w = random.choice(patterns)  # Берем случайное слово из заготовленных
                words.append(w)  # Добавляем в список
                current_len += len(w) + 1  # Увеличиваем счетчик длины (+1 за пробел)

        else:  # ЕСЛИ СЛОЖНОСТЬ "СЛОЖНО"
            current_len = 0  # Текущая длина
            while current_len < target_length:  # Пока текст короче 40 символов
                w = ''.join(random.choice(chars) for _ in
                            range(random.randint(4, 8)))  # Каждое слово - полностью случайный набор 4-8 букв
                words.append(w)  # Добавляем в список
                current_len += len(w) + 1  # Увеличиваем длину

        return " ".join(words)[
            :target_length].strip()  # Склеиваем слова пробелами, обрезаем ровно до 40 символов и убираем пробелы по краям

    def start_test(self):  # Метод начала игры
        self.total_chars_typed = 0  # Обнуляем счетчик напечатанных символов
        self.start_time = time.time()  # Записываем точное время старта в секундах

        # Меняем визуально кнопку СТАРТ на кнопку СБРОС
        self.start_btn.config(text="СБРОС", bg=self.colors["error"], fg="#ffffff", command=self.reset_test)

        self.current_text = self.generate_random_text()  # Генерируем новый текст задания
        self.target_label.config(text=self.current_text)  # Выводим этот текст на экран

        self.entry.config(state='normal')  # Разблокируем поле ввода
        self.entry.delete(0, tk.END)  # Полностью очищаем поле ввода от старого текста
        self.entry.focus()  # Автоматически ставим курсор в поле ввода
        self.entry.config(fg=self.colors["accent"])  # Делаем цвет текста бирюзовым
        self.result_label.config(text="")  # Прячем прошлые результаты

        self.is_running = True  # Включаем флаг "Игра идет"

    def check_typing(self, event):  # Метод проверки введенного текста (вызывается при каждом нажатии)
        if not self.is_running: return  # Если игра не запущена, просто ничего не делаем

        typed = self.entry.get()  # Берем всё, что пользователь уже успел напечатать

        if typed == self.current_text:  # ЕСЛИ ПОЛЬЗОВАТЕЛЬ НАПЕЧАТАЛ ТЕКСТ ПОЛНОСТЬЮ И ВЕРНО
            self.total_chars_typed += len(self.current_text)  # Прибавляем символы к общему счетчику
            self.is_running = False  # Останавливаем игру
            self.entry.config(state='disabled')  # Блокируем поле ввода

            time_taken = time.time() - self.start_time  # Считаем, сколько секунд прошло со старта
            cpm = self.total_chars_typed / (time_taken / 60)  # Высчитываем CPM (символы в минуту)

            self.target_label.config(text="Тренировка завершена!\nОтличная работа.")  # Пишем похвалу
            res_txt = f"Время: {time_taken:.1f} сек | Скорость: {int(cpm)} симв/мин"  # Формируем строку статистики
            self.result_label.config(text=res_txt, fg=self.colors["accent"])  # Выводим статистику бирюзовым цветом

            # Возвращаем кнопку в состояние НОВАЯ ИГРА
            self.start_btn.config(text="НОВАЯ ИГРА", bg=self.colors["accent"], fg="#000000", command=self.start_test)

        elif not self.current_text.startswith(typed):  # ЕСЛИ ГДЕ-ТО ЕСТЬ ОШИБКА (текст не совпадает с началом)
            self.entry.config(fg=self.colors["error"])  # Окрашиваем текст в поле ввода в красный цвет
        else:  # ЕСЛИ ВСЕ ПРАВИЛЬНО (но текст еще не дописан до конца)
            self.entry.config(fg=self.colors["accent"])  # Оставляем текст бирюзовым

    def reset_test(self):  # Метод принудительного сброса игры (если нажали Сброс)
        self.is_running = False  # Выключаем игру
        self.entry.delete(0, tk.END)  # Очищаем поле
        self.entry.config(state='disabled')  # Блокируем поле
        self.target_label.config(text="Тест прерван. Нажмите 'СТАРТ'.")  # Сообщаем об отмене
        self.result_label.config(text="")  # Убираем статистику

        # Возвращаем кнопку СТАРТ
        self.start_btn.config(text="СТАРТ", bg=self.colors["accent"], fg="#000000", command=self.start_test)

    def highlight_key(self, event):  # Метод подсветки кнопки клавиатуры при нажатии на физическую клаву
        char = event.char.lower()  # Берем нажатый символ и переводим в нижний регистр (маленькая буква)
        if event.keysym == 'space': char = 'space'  # Если нажат пробел, устанавливаем имя 'space'

        if char in self.key_buttons:  # Если нажатая буква есть на нашей экранной клавиатуре
            btn, lbl = self.key_buttons[char]  # Достаем рамочку и текст этой кнопки
            btn.config(bg=self.colors["kb_active"])  # Красим рамочку в бирюзовый
            lbl.config(bg=self.colors["kb_active"], fg="#000000")  # Красим фон текста в бирюзовый, а сам текст в черный

    def unhighlight_key(self, event):  # Метод выключения подсветки при отпускании физической клавиши
        char = event.char.lower()  # Снова получаем букву
        if event.keysym == 'space': char = 'space'  # Учитываем пробел

        if char in self.key_buttons:  # Если буква есть в словаре
            btn, lbl = self.key_buttons[char]  # Достаем кнопку
            btn.config(bg=self.colors["kb_bg"])  # Возвращаем рамочке стандартный темно-серый цвет
            lbl.config(bg=self.colors["kb_bg"],
                       fg=self.colors["fg"])  # Возвращаем тексту стандартный фон и светлый цвет


if __name__ == "__main__":
    root = tk.Tk()
    app = TypingTestApp(root)
    root.mainloop()