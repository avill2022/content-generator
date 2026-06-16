import subprocess
import json
from ollama import chat
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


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


def load_responses():
    try:
        with open("responses.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except:
        return []


def save_response(description, response):
    responses = load_responses()
    new_id = max([r.get("id", 0) for r in responses], default=0) + 1
    responses.append({"id": new_id, "description": description, "response": response})
    with open("responses.json", "w", encoding="utf-8") as f:
        json.dump(responses, f, ensure_ascii=False, indent=4)
    return new_id


root = ctk.CTk()
root.geometry("800x600")
root.title("Ask Ollama")

top_frame = ctk.CTkFrame(root, fg_color="transparent")
top_frame.pack(fill="x", padx=10, pady=(10, 0))

avail_models = get_ollama_models()
ctk.CTkLabel(top_frame, text="Model", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 10))
if not avail_models:
    model_dropdown = ctk.CTkComboBox(top_frame, values=["no models"], width=250, state="disabled")
else:
    model_dropdown = ctk.CTkComboBox(top_frame, values=avail_models, width=250)
model_dropdown.pack(side="left")
if avail_models:
    model_dropdown.set(avail_models[0])

main_frame = ctk.CTkFrame(root, fg_color="transparent")
main_frame.pack(fill="both", expand=True, padx=10, pady=10)

ctk.CTkLabel(main_frame, text="Description", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=5, pady=(5, 2))

desc_textbox = ctk.CTkTextbox(main_frame, height=100, font=ctk.CTkFont(size=13))
desc_textbox.pack(fill="x", padx=5, pady=(0, 5))

def paste_desc():
    try:
        text = root.clipboard_get()
        desc_textbox.delete("0.0", "end")
        desc_textbox.insert("0.0", text)
    except:
        pass

def copy_response():
    text = resp_textbox.get("0.0", "end-1c").strip()
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)

def ask_ollama():
    description = desc_textbox.get("0.0", "end-1c").strip()
    if not description:
        return
    model = model_dropdown.get()
    if model not in avail_models:
        resp_textbox.delete("0.0", "end")
        resp_textbox.insert("0.0", "Error: no models installed")
        return

    ask_btn.configure(state="disabled", text="Asking...")
    ask_btn.update()

    try:
        result = chat(model=model, messages=[{"role": "user", "content": description}])
        response_text = result["message"]["content"].strip()

        resp_textbox.delete("0.0", "end")
        resp_textbox.insert("0.0", response_text)

        save_response(description, response_text)
    except Exception as e:
        resp_textbox.delete("0.0", "end")
        resp_textbox.insert("0.0", f"Error: {e}")
    finally:
        ask_btn.configure(state="normal", text="Ask")

btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
btn_frame.pack(fill="x", padx=5, pady=5)

ctk.CTkButton(btn_frame, text="Paste", width=70, command=paste_desc).pack(side="left", padx=(0, 5))
ask_btn = ctk.CTkButton(btn_frame, text="Ask", command=ask_ollama, height=35, font=ctk.CTkFont(size=14, weight="bold"))
ask_btn.pack(side="left", fill="x", expand=True)

ctk.CTkLabel(main_frame, text="Response", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=5, pady=(5, 2))

resp_textbox = ctk.CTkTextbox(main_frame, font=ctk.CTkFont(size=13))
resp_textbox.pack(fill="both", expand=True, padx=5, pady=(0, 5))

ctk.CTkButton(main_frame, text="Copy", width=70, command=copy_response).pack(anchor="e", padx=5, pady=(0, 5))

root.mainloop()
