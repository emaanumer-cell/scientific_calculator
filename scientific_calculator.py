import tkinter as tk
from tkinter import font
import math
import re


class ScientificCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Scientific Calculator")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.expression = ""
        self.display_expr = ""
        self.result_shown = False
        self.angle_mode = "DEG"  # DEG or RAD
        self.memory = 0.0

        self._build_ui()

    # ── UI Construction ────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── fonts ──
        self.disp_font   = font.Font(family="Consolas", size=26, weight="bold")
        self.expr_font   = font.Font(family="Consolas", size=11)
        self.btn_font    = font.Font(family="Segoe UI",  size=11, weight="bold")
        self.btn_sm_font = font.Font(family="Segoe UI",  size=10)

        # ── display panel ──
        disp_frame = tk.Frame(self.root, bg="#1e1e2e", padx=12, pady=8)
        disp_frame.grid(row=0, column=0, columnspan=6, sticky="ew")

        self.mode_var = tk.StringVar(value="DEG")
        self.mode_label = tk.Label(
            disp_frame, textvariable=self.mode_var,
            bg="#1e1e2e", fg="#89dceb", font=self.btn_sm_font
        )
        self.mode_label.pack(anchor="ne")

        self.expr_var = tk.StringVar(value="")
        self.expr_label = tk.Label(
            disp_frame, textvariable=self.expr_var,
            bg="#1e1e2e", fg="#6c7086", font=self.expr_font,
            anchor="e", width=30
        )
        self.expr_label.pack(fill="x")

        self.result_var = tk.StringVar(value="0")
        self.result_label = tk.Label(
            disp_frame, textvariable=self.result_var,
            bg="#1e1e2e", fg="#cdd6f4", font=self.disp_font,
            anchor="e", width=30
        )
        self.result_label.pack(fill="x")

        # ── separator ──
        sep = tk.Frame(self.root, bg="#313244", height=1)
        sep.grid(row=1, column=0, columnspan=6, sticky="ew", padx=8)

        # ── button grid ──
        # (label, colspan, row, col, style)
        buttons = [
            # Row 2 — mode / memory / clear
            ("DEG",  1, 2, 0, "mode"),
            ("MC",   1, 2, 1, "mem"),
            ("MR",   1, 2, 2, "mem"),
            ("MS",   1, 2, 3, "mem"),
            ("M+",   1, 2, 4, "mem"),
            ("M-",   1, 2, 5, "mem"),
            # Row 3 — scientific top
            ("2nd",  1, 3, 0, "sci"),
            ("x²",   1, 3, 1, "sci"),
            ("xʸ",   1, 3, 2, "sci"),
            ("√x",   1, 3, 3, "sci"),
            ("∛x",   1, 3, 4, "sci"),
            ("1/x",  1, 3, 5, "sci"),
            # Row 4 — trig
            ("sin",  1, 4, 0, "sci"),
            ("cos",  1, 4, 1, "sci"),
            ("tan",  1, 4, 2, "sci"),
            ("log",  1, 4, 3, "sci"),
            ("ln",   1, 4, 4, "sci"),
            ("eˣ",   1, 4, 5, "sci"),
            # Row 5 — parentheses / factorial / π / e
            ("(",    1, 5, 0, "op"),
            (")",    1, 5, 1, "op"),
            ("n!",   1, 5, 2, "sci"),
            ("π",    1, 5, 3, "sci"),
            ("e",    1, 5, 4, "sci"),
            ("mod",  1, 5, 5, "op"),
            # Row 6 — standard top
            ("C",    1, 6, 0, "clear"),
            ("⌫",    1, 6, 1, "del"),
            ("%",    1, 6, 2, "op"),
            ("÷",    1, 6, 3, "op"),
            # Row 7
            ("7",    1, 7, 0, "num"),
            ("8",    1, 7, 1, "num"),
            ("9",    1, 7, 2, "num"),
            ("×",    1, 7, 3, "op"),
            # Row 8
            ("4",    1, 8, 0, "num"),
            ("5",    1, 8, 1, "num"),
            ("6",    1, 8, 2, "num"),
            ("−",    1, 8, 3, "op"),
            # Row 9
            ("1",    1, 9, 0, "num"),
            ("2",    1, 9, 1, "num"),
            ("3",    1, 9, 2, "num"),
            ("+",    1, 9, 3, "op"),
            # Row 10 — bottom row (0 spans 2 cols)
            ("+/−",  1, 10, 0, "op"),
            ("0",    1, 10, 1, "num"),
            (".",    1, 10, 2, "num"),
            ("=",    1, 10, 3, "eq"),
        ]

        # colour map
        colours = {
            "num":   ("#313244", "#cdd6f4", "#45475a"),
            "op":    ("#45475a", "#89b4fa", "#585b70"),
            "eq":    ("#89b4fa", "#1e1e2e", "#74c7ec"),
            "sci":   ("#1e1e2e", "#a6e3a1", "#313244"),
            "clear": ("#f38ba8", "#1e1e2e", "#eb6f92"),
            "del":   ("#fab387", "#1e1e2e", "#e89e63"),
            "mem":   ("#1e1e2e", "#f9e2af", "#313244"),
            "mode":  ("#1e1e2e", "#89dceb", "#313244"),
        }

        for (label, colspan, row, col, style) in buttons:
            bg, fg, active = colours[style]
            cmd = lambda l=label: self._on_button(l)
            btn = tk.Button(
                self.root, text=label, command=cmd,
                bg=bg, fg=fg, activebackground=active,
                activeforeground=fg,
                font=self.btn_font if style in ("num", "eq", "op") else self.btn_sm_font,
                relief="flat", bd=0, cursor="hand2",
                width=5, height=2,
                padx=4, pady=4,
            )
            btn.grid(row=row, column=col, columnspan=colspan,
                     padx=3, pady=3, sticky="nsew")

        # make columns / rows equal weight
        for c in range(6):
            self.root.columnconfigure(c, weight=1)
        for r in range(2, 11):
            self.root.rowconfigure(r, weight=1)

        # keyboard binding
        self.root.bind("<Key>", self._on_key)
        self.root.focus_set()

    # ── Button / key dispatch ───────────────────────────────────────────────

    def _on_button(self, label):
        dispatch = {
            "C":    self._clear,
            "⌫":    self._backspace,
            "=":    self._calculate,
            "DEG":  self._toggle_angle,
            "MC":   lambda: self._memory_op("MC"),
            "MR":   lambda: self._memory_op("MR"),
            "MS":   lambda: self._memory_op("MS"),
            "M+":   lambda: self._memory_op("M+"),
            "M-":   lambda: self._memory_op("M-"),
            "+/−":  self._negate,
            "x²":   lambda: self._append("²"),
            "xʸ":   lambda: self._append("^"),
            "√x":   lambda: self._append("√("),
            "∛x":   lambda: self._append("∛("),
            "1/x":  lambda: self._wrap_with("1/(", ")"),
            "sin":  lambda: self._append("sin("),
            "cos":  lambda: self._append("cos("),
            "tan":  lambda: self._append("tan("),
            "log":  lambda: self._append("log("),
            "ln":   lambda: self._append("ln("),
            "eˣ":   lambda: self._append("e^("),
            "n!":   lambda: self._append("!"),
            "π":    lambda: self._append("π"),
            "e":    lambda: self._append("ℯ"),
            "mod":  lambda: self._append(" mod "),
            "÷":    lambda: self._append("÷"),
            "×":    lambda: self._append("×"),
            "−":    lambda: self._append("−"),
            "+":    lambda: self._append("+"),
            "%":    lambda: self._append("%"),
            "(":    lambda: self._append("("),
            ")":    lambda: self._append(")"),
            ".":    lambda: self._append("."),
            "2nd":  self._toggle_2nd,
        }
        action = dispatch.get(label)
        if action:
            action()
        elif label.lstrip("-").isdigit():
            self._append(label)

    def _on_key(self, event):
        key = event.char
        keysym = event.keysym
        mapping = {
            "\r": "=", "\n": "=",
            "\x08": "⌫",   # backspace
            "c": "C", "C": "C",
            "/": "÷", "*": "×", "-": "−",
        }
        if keysym == "Escape":
            self._clear(); return
        if key in mapping:
            self._on_button(mapping[key]); return
        if key in "0123456789.+()%":
            self._on_button(key); return

    # ── Core logic ──────────────────────────────────────────────────────────

    def _append(self, ch):
        if self.result_shown:
            # start a new expression only for operators; otherwise fresh start
            if ch in "÷×−+^%²":
                self.expression = self.result_var.get()
                self.display_expr = self.result_var.get()
            else:
                self.expression = ""
                self.display_expr = ""
            self.result_shown = False
        self.expression += ch
        self.display_expr += ch
        self.result_var.set(self.display_expr or "0")
        self.expr_var.set("")

    def _clear(self):
        self.expression = ""
        self.display_expr = ""
        self.result_shown = False
        self.result_var.set("0")
        self.expr_var.set("")

    def _backspace(self):
        if self.result_shown:
            self._clear(); return
        self.expression = self.expression[:-1]
        self.display_expr = self.display_expr[:-1]
        self.result_var.set(self.display_expr or "0")

    def _negate(self):
        txt = self.result_var.get()
        if txt and txt != "0":
            if txt.startswith("−") or txt.startswith("-"):
                txt = txt.lstrip("−").lstrip("-")
            else:
                txt = "−" + txt
            self.expression = txt
            self.display_expr = txt
            self.result_var.set(txt)

    def _toggle_angle(self):
        self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
        self.mode_var.set(self.angle_mode)

    def _toggle_2nd(self):
        pass  # placeholder for shifted functions

    def _wrap_with(self, prefix, suffix):
        current = self.result_var.get()
        if self.result_shown and current not in ("0", "Error"):
            self.expression = prefix + current + suffix
            self.display_expr = prefix + current + suffix
        else:
            self.expression += prefix
            self.display_expr += prefix
        self.result_shown = False
        self.result_var.set(self.display_expr)

    def _memory_op(self, op):
        try:
            current = float(self._clean_result(self.result_var.get()))
        except ValueError:
            current = 0.0
        if op == "MC":
            self.memory = 0.0
        elif op == "MR":
            val = self._format(self.memory)
            self.expression = str(self.memory)
            self.display_expr = val
            self.result_var.set(val)
            self.result_shown = True
        elif op == "MS":
            self.memory = current
        elif op == "M+":
            self.memory += current
        elif op == "M-":
            self.memory -= current

    def _calculate(self):
        if not self.expression:
            return
        self.expr_var.set(self.display_expr + " =")
        try:
            result = self._evaluate(self.expression)
            self.result_var.set(self._format(result))
        except ZeroDivisionError:
            self.result_var.set("Division by zero")
        except OverflowError:
            self.result_var.set("Overflow")
        except Exception:
            self.result_var.set("Error")
        self.expression = ""
        self.display_expr = ""
        self.result_shown = True

    # ── Expression evaluator ────────────────────────────────────────────────

    def _evaluate(self, expr: str) -> float:
        """Translate display expression to a Python-evaluable string and eval it."""
        e = expr.strip()

        # Trig helpers respect angle_mode
        if self.angle_mode == "DEG":
            def _sin(x): return math.sin(math.radians(x))
            def _cos(x): return math.cos(math.radians(x))
            def _tan(x): return math.tan(math.radians(x))
        else:
            _sin = math.sin
            _cos = math.cos
            _tan = math.tan

        def _factorial(x):
            n = int(x)
            if n < 0:
                raise ValueError("Factorial undefined for negative integers")
            return float(math.factorial(n))

        # Replace display symbols with Python equivalents
        replacements = [
            ("π",   str(math.pi)),
            ("ℯ",   str(math.e)),
            ("÷",   "/"),
            ("×",   "*"),
            ("−",   "-"),
            ("²",   "**2"),
            ("^",   "**"),
            ("√(",  "_sqrt("),
            ("∛(",  "_cbrt("),
            ("mod", "%"),
            ("sin(", "_sin("),
            ("cos(", "_cos("),
            ("tan(", "_tan("),
            ("log(", "_log10("),
            ("ln(",  "_log("),
            ("e^(",  "_exp("),
            ("!",    "_fact_prev"),   # handled below
            ("%",    "/100"),
        ]
        for old, new in replacements:
            e = e.replace(old, new)

        # Handle factorial — replace "number_fact_prev" pattern
        e = re.sub(r"(\d+(?:\.\d+)?)_fact_prev", r"_factorial(\1)", e)

        safe_env = {
            "__builtins__": {},
            "_sin": _sin, "_cos": _cos, "_tan": _tan,
            "_sqrt": math.sqrt,
            "_cbrt": lambda x: math.copysign(abs(x) ** (1/3), x),
            "_log10": math.log10,
            "_log": math.log,
            "_exp": math.exp,
            "_factorial": _factorial,
            "pi": math.pi, "e": math.e,
        }
        result = eval(e, safe_env)  # noqa: S307 — expression is sanitised above
        return result

    @staticmethod
    def _clean_result(txt: str) -> str:
        return txt.replace("−", "-").replace(",", "")

    @staticmethod
    def _format(value: float) -> str:
        if value == int(value) and abs(value) < 1e15:
            return str(int(value))
        formatted = f"{value:.10g}"
        return formatted


def main():
    root = tk.Tk()
    ScientificCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
