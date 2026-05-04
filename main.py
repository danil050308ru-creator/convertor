import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import threading
import urllib.request

API_KEY = 'YOUR_API_KEY_HERE'  # <-- Замените на ваш API-ключ

def get_rates(base_currency):
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{base_currency}"
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
        if data['result'] == 'success':
            return data['conversion_rates']
        else:
            return None
    except Exception as e:
        print(f"Error fetching rates: {e}")
        return None

def load_history():
    if os.path.exists('history.json'):
        with open('history.json', 'r', encoding='utf-8') as file:
            return json.load(file)
    return []

def save_history(history, filename='history.json'):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

class CurrencyConverterApp:
    def __init__(self, master):
        self.master = master
        master.title("Currency Converter")
        master.geometry("640x480")
        self.history = load_history()
        self.currencies = ['USD', 'EUR', 'RUB', 'GBP', 'JPY']

        # UI Elements
        ttk.Label(master, text="Из валюты:").grid(row=0, column=0, padx=5, pady=5)
        self.from_var = tk.StringVar(value='USD')
        ttk.Combobox(master, textvariable=self.from_var, values=self.currencies, state='readonly').grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(master, text="В валюту:").grid(row=0, column=2, padx=5, pady=5)
        self.to_var = tk.StringVar(value='EUR')
        ttk.Combobox(master, textvariable=self.to_var, values=self.currencies, state='readonly').grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(master, text="Сумма:").grid(row=1, column=0, padx=5, pady=5)
        self.amount_entry = tk.Entry(master)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)

        # Кнопка конвертации
        self.btn_convert = tk.Button(master, text="Конвертировать", command=self.start_conversion_thread)
        self.btn_convert.grid(row=1, column=2, padx=5, pady=5)

        # Кнопка сохранить историю
        ttk.Button(master, text="Сохранить историю", command=self.save_history_dialog).grid(row=1, column=3, padx=5, pady=5)

        # Результат
        self.result_lbl = tk.Label(master, text="", font=("Arial", 14))
        self.result_lbl.grid(row=2, column=0, columnspan=4, padx=5, pady=10)

        # Таблица истории
        self.tree = ttk.Treeview(master, columns=('from', 'to', 'amount', 'result', 'date'), show='headings')
        self.tree.heading('from', text='Из')
        self.tree.heading('to', text='В')
        self.tree.heading('amount', text='Сумма')
        self.tree.heading('result', text='Результат')
        self.tree.heading('date', text='Дата')
        self.tree.pack(fill='both', expand=True, padx=5, pady=5)

        self.load_history_into_table()

    def load_history_into_table(self):
        for item in self.history:
            self.tree.insert('', 'end', values=(
                item['from'], item['to'], item['amount'], item['result'], item['date']
            ))

    def save_history_dialog(self):
        save_history(self.history)
        messagebox.showinfo("Сохранение", "История успешно сохранена.")

    def start_conversion_thread(self):
        print("Запуск потока конвертации")  # Для отладки
        threading.Thread(target=self._do_conversion).start()

    def _do_conversion(self):
        # Только вычисления и API-запросы
        try:
            from_curr = self.from_var.get()
            to_curr = self.to_var.get()
            amount_str = self.amount_entry.get().replace(',', '.').strip()
            print(f"Обработка: {from_curr} {to_curr} {amount_str}")
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except Exception:
            # Вызываем корректное сообщение в основном потоке
            self.master.after(0, lambda: messagebox.showerror("Ошибка", "Введите положительное число в поле суммы."))
            return

        rates = get_rates(from_curr)
        if rates is None:
            self.master.after(0, lambda: messagebox.showerror("Ошибка API", "Не удалось получить курс валют."))
            return

        try:
            rate = rates[to_curr]
        except KeyError:
            self.master.after(0, lambda: messagebox.showerror("Ошибка курса", f"Курс для {to_curr} недоступен."))
            return

        result_amount = amount * rate

        # Обновляем UI в основном потоке
        self.master.after(0, self.update_ui, amount, from_curr, to_curr, result_amount)

    def update_ui(self, amount, from_curr, to_curr, result_amount):
        self.result_lbl.config(text=f"{amount} {from_curr} = {result_amount:.2f} {to_curr}")
        # Добавляем в историю
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            'from': from_curr,
            'to': to_curr,
            'amount': amount,
            'result': f"{result_amount:.2f}",
            'date': now_str
        }
        self.history.append(entry)
        self.tree.insert('', 'end', values=(from_curr, to_curr, amount, f"{result_amount:.2f}", now_str))


if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()
