# coding=utf-8
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import random
import os
from PIL import Image, ImageTk
from auth import AuthService
from database import execute_query
from config import DB_CONFIG

class CaptchaWidget(tk.LabelFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, text="Соберите изображение", **kwargs)
        self.image_dir = "puzzle_pieces"
        self.correct_order = ["1.png", "2.png", "3.png", "4.png"]
        self.current_tiles = list(self.correct_order)
        random.shuffle(self.current_tiles)
        
        self.buttons = []
        self.photo_images = {}
        self.selected_idx = None
        self.is_solved = False
        
        self._load_and_create()

    def _load_and_create(self):
        for i in range(4):
            img_name = self.current_tiles[i]
            img_path = os.path.join(self.image_dir, img_name)
            
            img = Image.open(img_path).resize((80, 80))
            photo = ImageTk.PhotoImage(img)
            self.photo_images[img_name] = photo
            
            btn = tk.Button(self, image=photo, command=lambda idx=i: self._swap(idx))
            btn.grid(row=i//2, column=i%2, padx=2, pady=2)
            self.buttons.append(btn)

    def _swap(self, idx):
        if self.selected_idx is None:
            self.selected_idx = idx
            self.buttons[idx].config(relief="sunken", bg="gold")
        else:
            self.current_tiles[self.selected_idx], self.current_tiles[idx] = \
                self.current_tiles[idx], self.current_tiles[self.selected_idx]
            self.selected_idx = None
            self._refresh()

    def _refresh(self):
        for i in range(4):
            img_name = self.current_tiles[i]
            self.buttons[i].config(image=self.photo_images[img_name], relief="raised", bg="SystemButtonFace")
        
        # ← ИСПРАВЛЕНИЕ: теперь проверяем состояние каждый раз
        self.is_solved = (self.current_tiles == self.correct_order)

    # ← НОВЫЙ МЕТОД: полный сброс капчи после каждой попытки
    def reset(self):
        self.current_tiles = list(self.correct_order)
        random.shuffle(self.current_tiles)
        self.is_solved = False
        self.selected_idx = None
        self._refresh()

class AdminDashboard(tk.Toplevel):
    def __init__(self):
        super().__init__()
        self.title("Управление персоналом - Молочный комбинат 'Полесье'")
        self.geometry("800x500")
        self.minsize(700, 400) # Ограничение на минимальный размер окна

        # Верхняя панель управления
        top_frame = tk.Frame(self, pady=10)
        top_frame.pack(fill="x", padx=20)
        
        tk.Button(top_frame, text="+ Добавить пользователя", 
                  command=self.open_add_window, bg="#e1e1e1").pack(side="left", padx=5)
        tk.Button(top_frame, text="Обновить список", 
                  command=self.refresh_list).pack(side="left", padx=5)

        # Контейнер для таблицы (масштабируемый)
        tree_frame = tk.Frame(self)
        tree_frame.pack(expand=True, fill="both", padx=20, pady=10)

        # Настройка таблицы
        columns = ("id", "login", "password", "role", "blocked")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        # Определяем заголовки столбцов
        self.tree.heading("id", text="ID")
        self.tree.heading("login", text="Логин")
        self.tree.heading("password", text="Пароль")
        self.tree.heading("role", text="Роль")
        self.tree.heading("blocked", text="Блокировка")

        # Настраиваем ширину и растяжение
        self.tree.column("id", width=50, stretch=False, anchor="center")
        self.tree.column("login", width=150, stretch=True)
        self.tree.column("password", width=150, stretch=True)
        self.tree.column("role", width=120, stretch=True)
        self.tree.column("blocked", width=100, stretch=True, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", expand=True, fill="both")
        scrollbar.pack(side="right", fill="y")

        # Кнопки действий под таблицей
        bottom_frame = tk.Frame(self, pady=10)
        bottom_frame.pack(fill="x", padx=20)

        tk.Button(bottom_frame, text="Редактировать выбранного", 
                  command=self.open_edit_window, width=25).pack(side="left", padx=5)
        tk.Button(bottom_frame, text="Удалить", fg="white", bg="#d9534f",
                  command=self.delete_selected, width=15).pack(side="right", padx=5)

        self.refresh_list()

    def refresh_list(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        query = f"SELECT id_пользователя, логин, пароль, роль, заблокирован FROM {DB_CONFIG['database']}.Пользователи ORDER BY id_пользователя"
        users = execute_query(query, fetch=True)
        
        if users:
            for u in users:
                status = "Да (Заблок.)" if u['заблокирован'] else "Нет (Активен)"
                self.tree.insert("", tk.END, values=(
                    u['id_пользователя'], 
                    u['логин'], 
                    u['пароль'], 
                    u['роль'], 
                    status
                ))

    def get_selected_user(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Выбор", "Пожалуйста, выберите пользователя из списка")
            return None
        return self.tree.item(selected_item)['values']

    def open_add_window(self):
        self.show_user_form(None)

    def open_edit_window(self):
        data = self.get_selected_user()
        if data:
            # словарь
            user_dict = {
                'id_пользователя': data[0],
                'логин': data[1],
                'пароль': data[2],
                'роль': data[3],
                'заблокирован': True if "Да" in data[4] else False
            }
            self.show_user_form(user_dict)

    def delete_selected(self):
        data = self.get_selected_user()
        if data:
            if messagebox.askyesno("Удаление", f"Вы уверены, что хотите удалить пользователя {data[1]}?"):
                execute_query(f"DELETE FROM {DB_CONFIG['database']}.Пользователи WHERE id_пользователя = %s", (data[0],))
                self.refresh_list()

    def show_user_form(self, user_data):
        win = tk.Toplevel(self)
        win.title("Карточка пользователя")
        win.geometry("350x400")
        win.resizable(False, False)

        frame = tk.LabelFrame(win, text="Параметры учетной записи", padx=10, pady=10)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        tk.Label(frame, text="Логин:").pack(anchor="w")
        ent_l = tk.Entry(frame)
        ent_l.insert(0, user_data['логин'] if user_data else "")
        ent_l.pack(fill="x", pady=5)

        tk.Label(frame, text="Пароль:").pack(anchor="w")
        ent_p = tk.Entry(frame)
        ent_p.insert(0, user_data['пароль'] if user_data else "")
        ent_p.pack(fill="x", pady=5)

        tk.Label(frame, text="Роль:").pack(anchor="w")
        combo_r = ttk.Combobox(frame, values=["Администратор", "Пользователь"], state="readonly")
        combo_r.set(user_data['роль'] if user_data else "Пользователь")
        combo_r.pack(fill="x", pady=5)

        var_b = tk.BooleanVar(value=user_data['заблокирован'] if user_data else False)
        tk.Checkbutton(frame, text="Аккаунт заблокирован", variable=var_b).pack(pady=10)

        def save():
            l = ent_l.get().strip()
            p = ent_p.get().strip()
            r = combo_r.get()
            b = var_b.get()
            
            if not l or not p:
                messagebox.showwarning("Ошибка", "Заполните обязательные поля!")
                return
            
            if user_data:  # ← Редактирование существующего пользователя
                query = f"""
                    UPDATE {DB_CONFIG['database']}.Пользователи 
                    SET логин = %s, 
                        пароль = %s, 
                        роль = %s, 
                        заблокирован = %s,
                        неудачные_попытки = CASE WHEN %s = FALSE THEN 0 ELSE неудачные_попытки END
                    WHERE id_пользователя = %s
                """
                execute_query(query, (l, p, r, b, b, user_data['id_пользователя']))
            else:  # ← Создание нового пользователя
                # проверка на уникальность логина
                if execute_query(f"SELECT 1 FROM {DB_CONFIG['database']}.Пользователи WHERE логин=%s", (l,), fetch=True):
                    messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует!")
                    return
                
                query = f"""
                    INSERT INTO {DB_CONFIG['database']}.Пользователи 
                    (логин, пароль, роль, заблокирован, неудачные_попытки) 
                    VALUES (%s, %s, %s, %s, 0)
                """
                execute_query(query, (l, p, r, b))
            
            win.destroy()
            self.refresh_list()

        tk.Button(win, text="Сохранить", command=save, bg="#5cb85c", fg="white", height=2).pack(fill="x", padx=20, pady=10)

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.auth_service = AuthService()
        self.title("Вход - Молочный комбинат 'Полесье'")
        self.geometry("500x550")
        self.minsize(350, 500)
        
        self._build_ui()

    def _build_ui(self):
        # Группировка элементов 
        tk.Label(self, text="Авторизация", font=("Arial", 14, "bold")).pack(pady=15)
        
        tk.Label(self, text="Логин:").pack()
        self.ent_login = tk.Entry(self)
        self.ent_login.pack(pady=5)
        
        tk.Label(self, text="Пароль:").pack()
        self.ent_pass = tk.Entry(self, show="*")
        self.ent_pass.pack(pady=5)
        
        self.captcha_ui = CaptchaWidget(self)
        self.captcha_ui.pack(pady=20)

        self.btn_enter = tk.Button(self, text="Войти", width=15, command=self.attempt_login)
        self.btn_enter.pack(pady=10)

    def attempt_login(self):
        login = self.ent_login.get()
        password = self.ent_pass.get()
        
        res = self.auth_service.login(login, password, self.captcha_ui.is_solved)
        
        # ← ВАЖНО: сбрасываем капчу после КАЖДОЙ попытки (успех или провал)
        self.captcha_ui.reset()
        
        if res["success"]:
            messagebox.showinfo("Система", res["message"])
            if res["role"] == "Администратор":
                self.withdraw()
                AdminDashboard()
            # для обычных пользователей окно остаётся открытым, но капча уже новая
        else:
            messagebox.showerror("Ошибка доступа", res["message"])

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
