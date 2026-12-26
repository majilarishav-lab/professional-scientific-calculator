import tkinter as tk
import math
import ast
import operator

# ================= WINDOW SETTINGS =================

root = tk.Tk()
root.title("Professional Scientific Calculator")
root.geometry("440x720")
root.resizable(False, False)
root.configure(bg="#191B27")

expression = ""
history = []

BG = "#191B27"
DISPLAY_BG = "#252A38"
BUTTON_BG = "#343A4A"
ORANGE = "#E67E22"
HOVER = "#586174"
TEXT = "#FFFFFF"

# ================= SAFE CALCULATION ENGINE =================

operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}

functions = {
    "sqrt": math.sqrt,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log": math.log10,
    "ln": math.log,
    "factorial": math.factorial,
    "abs": abs
}

constants = {
    "pi": math.pi,
    "e": math.e
}


def safe_evaluate(expression_text):

    tree = ast.parse(expression_text, mode="eval")

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):

            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Unsupported operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type == ast.Pow and abs(right) > 1000:
                raise ValueError("Exponent too large")

            result = operators[op_type](left, right)

            if isinstance(result, complex) or not math.isfinite(result):
                raise ValueError("Invalid result")

            return result

        if isinstance(node, ast.UnaryOp):

            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Unsupported operation")

            return operators[op_type](evaluate(node.operand))

        if isinstance(node, ast.Name):

            if node.id in constants:
                return constants[node.id]

            raise ValueError("Unknown constant")

        if isinstance(node, ast.Call):

            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            name = node.func.id

            if name not in functions or node.keywords:
                raise ValueError("Unsupported function")

            if len(node.args) != 1:
                raise ValueError("Function needs one argument")

            argument = evaluate(node.args[0])

            if name == "factorial":

                if not isinstance(argument, int) or argument < 0:
                    raise ValueError("Factorial needs a non-negative integer")

                if argument > 170:
                    raise ValueError("Number too large")

            return functions[name](argument)

        raise ValueError("Invalid expression")

    result = evaluate(tree)

    if isinstance(result, complex) or not math.isfinite(result):
        raise ValueError("Invalid result")

    return result


# ================= DISPLAY =================

display_var = tk.StringVar()
status_var = tk.StringVar(value="Ready")

display = tk.Entry(
    root,
    textvariable=display_var,
    font=("Arial", 25),
    bg=DISPLAY_BG,
    fg=TEXT,
    bd=0,
    justify="right",
    insertbackground=TEXT
)

display.pack(
    fill="x",
    padx=15,
    pady=(18, 8),
    ipady=10
)

status = tk.Label(
    root,
    textvariable=status_var,
    bg=BG,
    fg="#AAB3C5",
    font=("Arial", 10)
)

status.pack(anchor="e", padx=20)


def update_display():
    display_var.set(expression)


def press(value):
    global expression

    if expression == "Error":
        expression = ""

    expression += str(value)
    update_display()
    status_var.set("Ready")


def clear():
    global expression

    expression = ""
    update_display()
    status_var.set("Cleared")


def delete():
    global expression

    expression = expression[:-1]
    update_display()


def scientific(function):
    global expression

    if expression == "Error":
        expression = ""

    expression += function + "("
    update_display()


def insert_square():
    global expression

    if expression:
        expression = "(" + expression + ")**2"
        update_display()


def insert_inverse():
    global expression

    if expression:
        expression = "1/(" + expression + ")"
        update_display()


# ================= CALCULATION =================

def calculate():
    global expression

    if not expression:
        return

    original = expression

    try:

        result = safe_evaluate(expression)

        # Improve floating-point precision
        if isinstance(result, float):
            result = round(result, 10)

            # Remove unnecessary decimal places
            if result == int(result):
                result = int(result)

        history.append(f"{original} = {result}")

        history_box.insert(
            tk.END,
            f"{original} = {result}"
        )

        history_box.yview_moveto(1)

        expression = str(result)
        update_display()

        status_var.set("Calculation successful")

    except ZeroDivisionError:

        expression = ""
        update_display()
        status_var.set("Error: Division by zero")

    except (ValueError, TypeError, SyntaxError, OverflowError):

        expression = ""
        display_var.set("Error")
        status_var.set("Invalid mathematical expression")


# ================= CALCULATION HISTORY =================

history_frame = tk.Frame(root, bg=BG)
history_frame.pack(fill="x", padx=15, pady=8)

tk.Label(
    history_frame,
    text="CALCULATION HISTORY",
    bg=BG,
    fg="#AAB3C5",
    font=("Arial", 10, "bold")
).pack(anchor="w")

history_box = tk.Listbox(
    history_frame,
    height=3,
    bg=DISPLAY_BG,
    fg=TEXT,
    font=("Arial", 10),
    bd=0,
    selectbackground=ORANGE
)

history_box.pack(fill="x", pady=5)


def clear_history():

    history.clear()
    history_box.delete(0, tk.END)


tk.Button(
    history_frame,
    text="Clear History",
    command=clear_history,
    bg=BUTTON_BG,
    fg=TEXT,
    bd=0,
    padx=10,
    pady=4
).pack(anchor="e")


# ================= BUTTON FUNCTIONS =================

buttons = [
    ["AC", "DEL", "(", ")", "/"],
    ["sin", "cos", "tan", "log", "*"],
    ["7", "8", "9", "^", "-"],
    ["4", "5", "6", "sqrt", "+"],
    ["1", "2", "3", "pi", "%"],
    ["0", ".", "e", "!", "="],
    ["x²", "1/x", "ln", "abs", "mod"]
]


def button_command(item):

    if item == "AC":
        return clear

    if item == "DEL":
        return delete

    if item == "=":
        return calculate

    if item in ["sin", "cos", "tan", "log", "sqrt", "ln", "abs"]:
        return lambda x=item: scientific(x)

    if item == "^":
        return lambda: press("**")

    if item == "pi":
        return lambda: press("pi")

    if item == "e":
        return lambda: press("e")

    if item == "%":
        return lambda: press("/100")

    if item == "!":
        return lambda: scientific("factorial")

    if item == "x²":
        return insert_square

    if item == "1/x":
        return insert_inverse

    if item == "mod":
        return lambda: press("%")

    return lambda x=item: press(x)


# ================= CREATE BUTTONS =================

def create_button(frame, item):

    color = (
        ORANGE
        if item in ["=", "+", "-", "*", "/", "^"]
        else BUTTON_BG
    )

    button = tk.Button(
        frame,
        text=item,
        font=("Arial", 13, "bold"),
        bg=color,
        fg=TEXT,
        activebackground=HOVER,
        activeforeground=TEXT,
        bd=0,
        command=button_command(item)
    )

    button.pack(
        side="left",
        expand=True,
        fill="both",
        padx=3,
        pady=3
    )

    button.bind(
        "<Enter>",
        lambda event: button.config(bg=HOVER)
    )

    button.bind(
        "<Leave>",
        lambda event: button.config(bg=color)
    )


for row in buttons:

    frame = tk.Frame(root, bg=BG)

    frame.pack(
        expand=True,
        fill="both",
        padx=10
    )

    for item in row:
        create_button(frame, item)


# ================= KEYBOARD SUPPORT =================

def keyboard_input(event):

    key = event.keysym

    if key in ["Return", "KP_Enter"]:
        calculate()
        return "break"

    if key == "BackSpace":
        delete()
        return "break"

    if key == "Escape":
        clear()
        return "break"

    if event.char in "0123456789.+-*/()%":
        press(event.char)
        return "break"

    if event.char == "^":
        press("**")
        return "break"


root.bind_all("<Key>", keyboard_input)

# ================= RUN APPLICATION =================

root.mainloop()
