import tkinter as tk
from tkinter import ttk

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("计算器")
        self.root.resizable(False, False)

        self.expression = ""
        self.history = []  # 历史记录列表，元素为 (表达式, 结果)

        # 主容器
        main_frame = ttk.Frame(root)
        main_frame.pack(fill="both", expand=True)

        # ===== 左侧：计算器 =====
        calc_frame = ttk.Frame(main_frame)
        calc_frame.pack(side="left", fill="both", padx=(5, 2), pady=5)

        # 显示区域
        self.display_var = tk.StringVar(value="0")
        self.display = ttk.Entry(
            calc_frame, textvariable=self.display_var,
            font=("Consolas", 20), justify="right",
            state="readonly"
        )
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=2, pady=(0, 5), ipady=10)

        # 按钮布局
        buttons = [
            ("C", 1, 0), ("±", 1, 1), ("%", 1, 2), ("÷", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("×", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("-", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("+", 4, 3),
            ("0", 5, 0), (".", 5, 2), ("=", 5, 3),
        ]

        for i in range(6):
            calc_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            calc_frame.grid_columnconfigure(i, weight=1)

        for text, row, col in buttons:
            if text == "0":
                btn = ttk.Button(calc_frame, text=text, command=lambda t=text: self.on_click(t))
                btn.grid(row=row, column=col, columnspan=2, sticky="nsew", padx=1, pady=1)
            elif text == "=":
                btn = ttk.Button(calc_frame, text=text, command=self.on_equal)
                btn.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
            else:
                btn = ttk.Button(calc_frame, text=text, command=lambda t=text: self.on_click(t))
                btn.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)

        self.op_buttons = {"÷": "/", "×": "*", "-": "-", "+": "+", "%": "%"}

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Consolas", 14), padding=5)

        # ===== 右侧：历史记录 =====
        history_frame = ttk.Frame(main_frame, width=200)
        history_frame.pack(side="right", fill="both", expand=True, padx=(2, 5), pady=5)
        history_frame.pack_propagate(False)

        # 标题行
        title_frame = ttk.Frame(history_frame)
        title_frame.pack(fill="x", pady=(0, 3))

        ttk.Label(title_frame, text="历史记录", font=("微软雅黑", 11, "bold")).pack(side="left")
        clear_btn = ttk.Button(title_frame, text="清空", command=self.clear_history, width=5)
        clear_btn.pack(side="right")

        # 历史列表
        self.history_listbox = tk.Listbox(
            history_frame, font=("Consolas", 10),
            selectmode="single", activestyle="none",
            borderwidth=1, relief="solid"
        )
        self.history_listbox.pack(fill="both", expand=True)
        self.history_listbox.bind("<Double-Button-1>", self.on_history_select)

        # 键盘绑定
        root.bind("<Key>", self.on_key)

    def add_history(self, expr, result):
        """添加一条历史记录"""
        display_expr = expr.replace("/", "÷").replace("*", "×")
        self.history.append((expr, result))
        text = f"{display_expr} = {result}"
        self.history_listbox.insert(0, text)  # 最新的在顶部

    def clear_history(self):
        self.history.clear()
        self.history_listbox.delete(0, "end")

    def on_history_select(self, event):
        """双击历史记录，把结果填入显示区"""
        selection = self.history_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        # listbox 是倒序的，需要映射回 self.history 的索引
        expr, result = self.history[len(self.history) - 1 - index]
        self.expression = str(result)
        self.display_var.set(self.expression)

    def on_click(self, char):
        if char == "C":
            self.expression = ""
            self.display_var.set("0")
        elif char == "±":
            if self.expression and self.expression[0] == "-":
                self.expression = self.expression[1:]
            else:
                self.expression = "-" + self.expression
            self.display_var.set(self.expression or "0")
        elif char == ".":
            parts = self.expression.replace("+", " ").replace("-", " ").replace("*", " ").replace("/", " ").split()
            if parts and "." in parts[-1]:
                return
            self.expression += char
            self.display_var.set(self.expression)
        elif char in self.op_buttons:
            self.expression += self.op_buttons[char]
            self.display_var.set(self.expression)
        else:
            if self.expression == "0":
                self.expression = ""
            self.expression += char
            self.display_var.set(self.expression)

    def on_equal(self):
        if not self.expression:
            return
        try:
            exp = self.expression
            result = eval(exp)
            if isinstance(result, float) and result == int(result):
                result = int(result)
            self.add_history(exp, result)
            self.display_var.set(str(result))
            self.expression = str(result)
        except Exception:
            self.display_var.set("错误")
            self.expression = ""

    def on_key(self, event):
        key = event.char
        mapping = {"/": "÷", "*": "×", "\r": "=", "\x08": "C"}
        if key in "0123456789.":
            self.on_click(key)
        elif key in "+-*/":
            self.on_click(key)
        elif key in mapping:
            mapped = mapping[key]
            if mapped == "=":
                self.on_equal()
            else:
                self.on_click(mapped)
        elif key == "\x1b":
            self.on_click("C")

if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
