import time
import ast
import autopep8
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from openai import OpenAI

# ---------------- CONFIG ---------------- #
OPENAI_API_KEY = "Your API here"
CHECK_INTERVAL = 1  # seconds

client = OpenAI(api_key=OPENAI_API_KEY)


# ---------- AI Logic + Syntax Fix ---------- #

def ai_fix(code):
    prompt = f"""
    Fix any syntax or logic errors in this Python code.
    Maintain original structure and variable names where possible.

    CODE:
    {code}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content.strip()


# ---------- Syntax Check ---------- #

def check_syntax(code):
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return f"Syntax Error at line {e.lineno}: {e.msg}"


# ---------- Popup Window ---------- #

def popup_fix_window(filepath, original_code):

    def fix_code():
        fixed = autopep8.fix_code(original_code)
        filepath.write_text(fixed, encoding="utf-8")
        messagebox.showinfo("Fixed", "Syntax fix applied.")

    def ai_logic_fix():
        try:
            fixed = ai_fix(original_code)
            filepath.write_text(fixed, encoding="utf-8")
            messagebox.showinfo("AI Fix", "AI logic + syntax fix applied.")
        except Exception as e:
            messagebox.showerror("AI Error", str(e))

    win = tk.Tk()
    win.title("⚠ Python Error Detected")

    tk.Label(win, text="Error Found!", font=("Arial", 14), fg="red").pack(pady=10)
    tk.Button(win, text="Fix Syntax Only", command=fix_code, width=30).pack(pady=5)
    tk.Button(win, text="AI Fix (Logic + Syntax)", command=ai_logic_fix, width=30).pack(pady=5)
    tk.Button(win, text="Ignore", command=win.destroy, width=30).pack(pady=5)

    win.mainloop()


# ---------- Main Monitor Loop ---------- #

def monitor_file(filepath):
    filepath = Path(filepath)

    if not filepath.exists():
        print("❌ File does not exist.")
        return

    print(f"📁 Monitoring: {filepath}")
    last_modified = filepath.stat().st_mtime

    while True:
        time.sleep(CHECK_INTERVAL)
        current_modified = filepath.stat().st_mtime

        if current_modified != last_modified:
            last_modified = current_modified
            print("\n🔍 File changed — checking...")

            code = filepath.read_text(encoding="utf-8")
            error = check_syntax(code)

            if error:
                print(f"❌ {error}")
                popup_fix_window(filepath, code)
            else:
                print("✔ No syntax errors.")


# ---------- Run Program ---------- #

if __name__ == "__main__":
    filename = input("Enter Python file to monitor: ")
    monitor_file(filename)
