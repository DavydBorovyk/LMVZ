import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw 
import os
import sys

BASE_IMAGE_PATH = r"C:\Users\User\OneDrive\Робочий стіл\лмвз"
# ------------------------------------------------------------------

# --- 2. БАЗА ДАНИХ ЕКСПОНАТІВ ---
EXHIBITS_DATA = {
    "Тиранозавр Рекс": {
        "image": "trex.jpg",
        "type": "Хижак",
        "period": "Крейдовий",
        "facts": [
            {"title": "Тиск щелепи", "value": "6 тонн", "desc": "Найбільший серед усіх відомих тварин. (Tufte: Data-Ink Ratio)", "visual": "Діаграма"},
            {"title": "Короткі руки", "value": "0.8 м", "desc": "Використовувались для утримання, а не полювання. (Tufte: Layering and Separation)", "visual": "Співвідношення руки до тіла"},
            {"title": "Швидкість бігу", "value": "18 км/год", "desc": "Повільніший, ніж вважалося раніше. (Tufte: Small Multiples)", "visual": "Графік швидкості"},
            {"title": "Тривалість життя", "value": "Прибл. 28 років", "desc": "Визначено за кільцями росту кісток. (Tufte: Максимальне співвідношення даних до чорнил)", "visual": "Таймлайн"},
        ]
    },
    "Анкілозавр": {
        "image": "ankylosaurus.jpg",
        "type": "Травоїдний",
        "period": "Крейдовий",
        "facts": [
            {"title": "Броня", "value": "Кістяні пластини", "desc": "Товста кістяна броня захищала від хижаків.", "visual": "3D-схема броні"},
            {"title": "Вага", "value": "До 8 тонн", "desc": "Важчий за африканського слона.", "visual": "Порівняння ваги"},
            {"title": "Хвіст-молот", "value": "1.5 м", "desc": "Використовувався для активного захисту.", "visual": "Схема удару"},
            {"title": "Захист", "value": "Неперевершений", "desc": "Неможливо перевернути без сторонньої допомоги.", "visual": "Діаграма стійкості"},
        ]
    },
    "Кетцалькоатль": {
        "image": "quetzalcoatl.jpg",
        "type": "Птерозавр",
        "period": "Крейдовий",
        "facts": [
            {"title": "Розмах крил", "value": "10-11 метрів", "desc": "Найбільша відома літаюча тварина.", "visual": "Порівняння з літаком"},
            {"title": "Висота", "value": "Як жирафа", "desc": "Міг ходити на землі на чотирьох кінцівках.", "visual": "Порівняння висоти"},
            {"title": "Вага польоту", "value": "Близько 200 кг", "desc": "Ефективний планер.", "visual": "Аеродинамічна схема"},
            {"title": "Скелет", "value": "Порожнистий", "desc": "Максимальна легкість для польоту.", "visual": "Рентгенівський знімок"},
        ]
    }
}

class DinosaurMuseumApp:
    def __init__(self, master):
        self.master = master
        master.geometry("800x600")
        
        style = ttk.Style()
        style.theme_use('clam')
        master.configure(bg='#F5E5C9') 
        style.configure('TFrame', background='#F5E5C9')
        style.configure('TLabel', background='#F5E5C9', foreground='#3D3D3D', font=('Arial', 10))
        style.configure('Accent.TButton', background='#B85C38', foreground='white', font=('Arial', 10, 'bold'))
        style.map('Accent.TButton', background=[('active', '#CC3333')])
        style.configure('Nav.TButton', font=('Arial', 10, 'bold'), foreground='#3D3D3D', background='#E0D0B5')
        
        style.configure('Placeholder.TEntry', foreground='grey')
        style.configure('Normal.TEntry', foreground='black')

        self.saved_facts = []
        self.photo_references = []
        self.current_dinosaur = None

        self.show_home_screen()

    def clear_screen(self):
        for widget in self.master.winfo_children():
            widget.destroy()
        self.photo_references.clear()

    def on_search_focus_in(self, event):
        if self.entry_search.get() == "Назва...":
            self.entry_search.delete(0, "end")
            self.entry_search.configure(style='Normal.TEntry')

    def on_search_focus_out(self, event):
        if not self.entry_search.get():
            self.entry_search.insert(0, "Назва...")
            self.entry_search.configure(style='Placeholder.TEntry')
  
    def show_home_screen(self):
        self.clear_screen()
        self.master.title("Інтерактивний Археологічний Музей (1/3: Пошук Експоната)")
        
        label_header = ttk.Label(self.master, text="Ласкаво просимо! Знайдіть свій експонат.", font=("Arial", 18, "bold"), background='#889E81', foreground='white', padding=10)
        label_header.pack(fill='x', pady=20)

        search_filter_frame = ttk.Frame(self.master)
        search_filter_frame.pack(pady=10)

        tk.Label(search_filter_frame, text="🔍", font=("Arial", 12), bg='#F5E5C9').pack(side="left") 
        
        # --- ПОЛЕ ПОШУКУ З ФАНТОМНИМ НАПИСОМ (Евристика: Розпізнавання) ---
        self.entry_search = ttk.Entry(search_filter_frame, width=30, font=('Arial', 11), style='Placeholder.TEntry')
        self.entry_search.insert(0, "Назва...")
        self.entry_search.bind('<FocusIn>', self.on_search_focus_in)
        self.entry_search.bind('<FocusOut>', self.on_search_focus_out)
        self.entry_search.bind("<KeyRelease>", self.filter_exhibits)
        self.entry_search.pack(side="left", padx=10)

        ttk.Label(search_filter_frame, text="Тип:").pack(side="left", padx=(20, 5))
        self.filter_var = tk.StringVar(self.master, value="Всі")
        self.filter_type = ttk.Combobox(search_filter_frame, 
                                        textvariable=self.filter_var, 
                                        values=["Всі", "Хижак", "Травоїдний", "Птерозавр"], 
                                        state="readonly", width=15)
        self.filter_type.bind("<<ComboboxSelected>>", self.filter_exhibits)
        self.filter_type.pack(side="left")
        
        self.results_frame = ttk.Frame(self.master)
        self.results_frame.pack(pady=10, fill='x', padx=20)
        
        self.filter_exhibits()

    def filter_exhibits(self, event=None):
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        search_term = self.entry_search.get()
        if search_term == "Назва...":
            search_term = ""
        search_term = search_term.lower()
            
        selected_type = self.filter_var.get()

        for name, data in EXHIBITS_DATA.items():
            search_match = search_term in name.lower() or search_term == ""
            type_match = selected_type == "Всі" or selected_type == data["type"]
            
            if search_match and type_match:
                result_card = ttk.Frame(self.results_frame, relief="sunken", borderwidth=1, padding=10, style='TFrame')
                result_card.pack(fill='x', pady=5)
                
                ttk.Label(result_card, text=name, font=("Arial", 12, "bold")).pack(side="left", padx=10)
                ttk.Label(result_card, text=f"({data['period']}, {data['type']})", foreground="gray").pack(side="left")
                
                ttk.Button(result_card, text="Переглянути", 
                           command=lambda n=name: self.show_dinosaur_page(n)).pack(side="right")


    def show_dinosaur_page(self, name):
        self.current_dinosaur = name
        data = EXHIBITS_DATA[name]
        self.clear_screen()
        self.master.title(f"Інтерактивний Музей (2/3: {name})")
        
        breadcrumbs = ttk.Label(self.master, text=f"🏛️ Головна > 🦖 Динозаври > {name}", foreground="#B85C38", font=('Arial', 9))
        breadcrumbs.pack(anchor="nw", padx=10, pady=5)
        
        ttk.Button(self.master, text="⬅️ Назад", style='Nav.TButton', command=self.show_home_screen).pack(anchor='nw', padx=10, pady=5)


        ttk.Label(self.master, text=name, font=("Arial", 24, "bold")).pack(pady=10)

        try:
            image_path = os.path.join(BASE_IMAGE_PATH, data["image"]) 
            
            img = Image.open(image_path)
            img = img.resize((350, 250), Image.Resampling.LANCZOS)
            
            draw = ImageDraw.Draw(img)
            # Червоний коло як афорданс для інтерактивної точки
            draw.ellipse((300, 30, 330, 60), fill='red', outline='white', width=2)
            
            photo = ImageTk.PhotoImage(img)
            self.photo_references.append(photo)
            
            image_label = tk.Label(self.master, image=photo, relief="ridge", borderwidth=2)
            image_label.pack(pady=10)

        except FileNotFoundError:
            image_label = ttk.Label(self.master, text=f"⚠️ Файл '{data['image']}' не знайдено за шляхом: {image_path}\nБудь ласка, перевірте шлях BASE_IMAGE_PATH.", 
                                    relief="ridge", borderwidth=2, width=50, height=15, foreground='red')
            image_label.pack(pady=10)
        except Exception as e:
            image_label = ttk.Label(self.master, text=f"Помилка завантаження: {e}", 
                                    relief="ridge", borderwidth=2, width=50, height=15)
            image_label.pack(pady=10)

        btn_manipulate = ttk.Button(self.master, text="🔄 Обертати 3D-Модель (Пряме Маніпулювання)", 
                                    command=lambda: messagebox.showinfo("Маніпулювання", f"Ви керуєте моделлю {name}!")).pack(pady=5)
        
        btn_explore = ttk.Button(self.master, text="🔍 Дослідити унікальні факти (Етап 3)", style="Accent.TButton", 
                                 command=lambda: self.show_facts_page(name)).pack(pady=20)
        


    def show_facts_page(self, name):
        data = EXHIBITS_DATA[name]
        self.clear_screen()
        self.master.title(f"Інтерактивний Музей (3/3: Факти про {name})")
        
        breadcrumbs = ttk.Label(self.master, text=f"🏛️ Головна > 🦖 Динозаври > {name} > Факти", foreground="#B85C38", font=('Arial', 9))
        breadcrumbs.pack(anchor="nw", padx=10, pady=5)
        
        ttk.Button(self.master, text="⬅️ Назад до моделі", style='Nav.TButton', command=lambda: self.show_dinosaur_page(name)).pack(anchor='nw', padx=10, pady=5)

        
        ttk.Label(self.master, text=f"Унікальні Факти про {name}", font=("Arial", 18, "bold")).pack(pady=10)
        
        facts_container = ttk.Frame(self.master)
        facts_container.pack(pady=10, padx=20)

        for i, fact in enumerate(data["facts"]):
            fact_card = ttk.Frame(facts_container, relief="groove", borderwidth=1, padding="10 5 10 5", style='TFrame')
            fact_card.pack(fill="x", pady=5)
            
            value_label = ttk.Label(fact_card, text=fact["value"], font=("Arial", 14, "bold"), foreground="#B85C38")
            value_label.pack(side="left", padx=10)
            
            text_frame = ttk.Frame(fact_card)
            text_frame.pack(side="left", fill="x", expand=True)
            ttk.Label(text_frame, text=fact["title"], font=("Arial", 11, "underline")).pack(anchor="w")
            
            ttk.Label(text_frame, text=f"{fact['desc']}", wraplength=450, foreground="darkgreen").pack(anchor="w")

            btn_save = ttk.Button(fact_card, text="🦴 Зберегти", 
                                  command=lambda f=fact: self.save_fact(f))
            btn_save.pack(side="right")
        
        bottom_frame = ttk.Frame(self.master)
        bottom_frame.pack(pady=10)
        
        ttk.Button(bottom_frame, text="✉️ Поділитися знахідкою (Піктограма)", 
                   command=lambda: messagebox.showinfo("Дія", "Посилання скопійовано.")).pack(side="left", padx=10)
        
        ttk.Button(bottom_frame, text="❓ Довідка (Електронна підтримка)", 
                   command=lambda: messagebox.showinfo("Довідка", "Клікніть, щоб отримати інформацію про цей інтерфейс.")).pack(side="left", padx=10)

        ttk.Button(self.master, text="✔️ Переглянути Збережені Факти (Кінець CJM)", 
                   command=self.show_saved_facts).pack(pady=10)


    def delete_fact(self, fact_to_delete):
        """Видаляє факт із self.saved_facts та оновлює екран."""
        try:
            index = self.saved_facts.index(fact_to_delete)
            self.saved_facts.pop(index)
            
            messagebox.showinfo("Видалено", f"Факт про '{fact_to_delete['title']}' видалено.")
            
            self.show_saved_facts()
            
        except ValueError:
            messagebox.showerror("Помилка", "Не вдалося знайти факт для видалення.")


    def save_fact(self, fact):
        if any(f.get('title') == fact['title'] and f.get('dinosaur_name') == self.current_dinosaur for f in self.saved_facts):
            messagebox.showwarning("Попередження", "Цей факт вже збережено.")
            return

        fact_copy = fact.copy()
        fact_copy['dinosaur_name'] = self.current_dinosaur
        self.saved_facts.append(fact_copy)
        messagebox.showinfo("Збережено", f"Факт про '{fact['title']}' додано до вашого блокноту!")


    def show_saved_facts(self):
        self.clear_screen()
        self.master.title("Інтерактивний Музей (Блокнот)")
        
        ttk.Label(self.master, text="✅ Ваш Блокнот: Збережені Факти", font=("Arial", 16, "bold")).pack(pady=20)
        
        nav_frame = ttk.Frame(self.master)
        nav_frame.pack(pady=5, anchor='nw', padx=20) 
        
        if self.current_dinosaur:
             ttk.Button(nav_frame, text=f"⬅️ Назад до {self.current_dinosaur}", 
                        style='Nav.TButton', command=lambda: self.show_dinosaur_page(self.current_dinosaur)).pack(side='left', padx=10)
        
        ttk.Button(nav_frame, text="🏛️ Повернутися до Головної", style='Nav.TButton', command=self.show_home_screen).pack(side='left', padx=10)
        

        if not self.saved_facts:
            ttk.Label(self.master, text="Ваш блокнот порожній.", foreground="red").pack()
        else:
            grouped_facts = {}
            for fact in self.saved_facts:
                dino_name = fact.get('dinosaur_name', 'Невідомий Динозавр')
                if dino_name not in grouped_facts:
                    grouped_facts[dino_name] = []
                grouped_facts[dino_name].append(fact)
            
            scroll_frame = ttk.Frame(self.master)
            scroll_frame.pack(pady=10, fill='both', expand=True, padx=20) 

            canvas = tk.Canvas(scroll_frame, bg='#F5E5C9')
            canvas.pack(side="left", fill="both", expand=True)

            scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
            scrollbar.pack(side="right", fill="y")

            canvas.configure(yscrollcommand=scrollbar.set)
            
            content_frame = ttk.Frame(canvas)
            canvas.create_window((0, 0), window=content_frame, anchor="nw", tags="content_frame")
            
            content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            
            for dino_name, facts in grouped_facts.items():
                ttk.Label(content_frame, text=f"--- 🦖 {dino_name} ---", font=("Arial", 14, "bold"), foreground="#B85C38").pack(pady=(10, 5), anchor='w', padx=20)
                
                for i, fact in enumerate(facts):
                    fact_row = ttk.Frame(content_frame)
                    fact_row.pack(anchor='w', padx=40, fill='x')
                    
                    fact_text = f'{i+1}. {fact["title"]} ({fact["value"]})'
                    ttk.Label(fact_row, text=fact_text, font=("Arial", 12)).pack(side="left", fill='x', expand=True)
                    
                    btn_delete = ttk.Button(fact_row, text="🗑️ Видалити", style='Nav.TButton', 
                                            command=lambda f=fact: self.delete_fact(f))
                    btn_delete.pack(side="right", padx=5)


if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = DinosaurMuseumApp(root)
        root.mainloop()
    except ImportError:
        messagebox.showerror("Помилка", "Не встановлено бібліотеку Pillow (PIL). Виконайте: python -m pip install Pillow")
    except Exception as e:
         messagebox.showerror("Помилка запуску", f"Сталася помилка: {e}")