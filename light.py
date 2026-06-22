import subprocess
import os
from ollama import chat
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COUNTER_FILE = "counter.txt"


def get_ollama_models():
    try:
        result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=10)
        lines = result.stdout.strip().split("\n")
        models = []
        for line in lines[1:]:
            if line.strip():
                parts = line.split()
                if parts:
                    models.append(parts[0])
        return models if models else []
    except:
        return []


def get_next_index():
    idx = 1
    if os.path.exists(COUNTER_FILE):
        with open(COUNTER_FILE, "r") as f:
            try:
                idx = int(f.read().strip()) + 1
            except:
                pass
    with open(COUNTER_FILE, "w") as f:
        f.write(str(idx))
    return idx


root = ctk.CTk()
root.geometry("700x600")
root.title("Ollama Content Generator")

avail_models = get_ollama_models()

model_frame = ctk.CTkFrame(root, fg_color="transparent")
model_frame.pack(fill="x", padx=10, pady=(10, 5))

ctk.CTkLabel(model_frame, text="Model", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 10))
if not avail_models:
    model_dropdown = ctk.CTkComboBox(model_frame, values=["no models"], width=250, state="disabled")
else:
    model_dropdown = ctk.CTkComboBox(model_frame, values=avail_models, width=250)
model_dropdown.pack(side="left")
if avail_models:
    default_model = "gemma3:1b-it-qat" if "gemma3:1b-it-qat" in avail_models else avail_models[0]
    model_dropdown.set(default_model)

ctk.CTkLabel(root, text="Description", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 2))

desc_textbox = ctk.CTkTextbox(root, height=120, font=ctk.CTkFont(size=13))
desc_textbox.pack(fill="x", padx=10, pady=(0, 5))


def paste_desc():
    try:
        text = root.clipboard_get()
        desc_textbox.delete("0.0", "end")
        desc_textbox.insert("0.0", text)
    except:
        pass


paste_btn = ctk.CTkButton(root, text="Paste", width=70, command=paste_desc)
paste_btn.pack(anchor="e", padx=10)

ctk.CTkLabel(root, text="Result", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5, 2))

result_textbox = ctk.CTkTextbox(root, font=ctk.CTkFont(size=13))
result_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 5))


def copy_result():
    text = result_textbox.get("0.0", "end-1c").strip()
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)


def generate():
    desc = desc_textbox.get("0.0", "end-1c").strip()
    if not desc:
        return
    model = model_dropdown.get()
    if model not in avail_models:
        result_textbox.delete("0.0", "end")
        result_textbox.insert("0.0", "Error: no models installed")
        return

    generate_btn.configure(state="disabled", text="Generating...")
    generate_btn.update()

    try:
        response = chat(model=model, messages=[{"role": "user", "content": desc}])
        text = response["message"]["content"].strip()
        result_textbox.delete("0.0", "end")
        result_textbox.insert("0.0", text)

        idx = get_next_index()
        filename = f"{idx:02d}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception as e:
        result_textbox.delete("0.0", "end")
        result_textbox.insert("0.0", f"Error: {e}")
    finally:
        generate_btn.configure(state="normal", text="Generate")


btn_frame = ctk.CTkFrame(root, fg_color="transparent")
btn_frame.pack(fill="x", padx=10, pady=(0, 10))

generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
generate_btn.pack(side="left", fill="x", expand=True)

copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
copy_btn.pack(side="right", padx=(5, 0))

root.mainloop()
