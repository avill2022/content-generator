from ollama import chat
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

PROMPT_FILE = "cipwise.gen"

CONTENT_TYPES = [
    "General", "Spiritual / Mayan wisdom", "Ancient civilizations",
    "Personal transformation", "Documentary style"
]

CAMERA_MOVEMENTS = [
    "Slow push in", "Drone reveal", "Orbit shot", "Tracking shot",
    "Handheld documentary", "Cinematic zoom", "Time-lapse", "Hyperlapse"
]

MODELS = [
    "qwen2.5-coder:latest",
    "gemma3:1b",
    "gemma3:1b-it-qat",
    "llama3.2:latest",
]


def load_prompt_template():
    with open(PROMPT_FILE, "r") as f:
        return f.read()


def generate():
    script = script_textbox.get("0.0", "end-1c").strip()
    if not script:
        return

    model = model_dropdown.get()
    content_type = content_dropdown.get()
    camera = camera_dropdown.get()

    template = load_prompt_template()
    prompt = template.replace("[PASTE VIDEO SCRIPT HERE]", script)

    extra = "\n\nAdditional specifications:\n"
    extra += f"- Content Type: {content_type}\n"
    extra += f"- Preferred Camera Movement: {camera}\n"
    prompt += extra

    generate_btn.configure(state="disabled", text="Generating...")
    root.update()

    try:
        response = chat(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        text = response["message"]["content"].strip()
        result_textbox.delete("0.0", "end")
        result_textbox.insert("0.0", text)
    except Exception as e:
        result_textbox.delete("0.0", "end")
        result_textbox.insert("0.0", f"Error: {e}")
    finally:
        generate_btn.configure(state="normal", text="Generate")


def paste_script():
    try:
        text = root.clipboard_get()
        script_textbox.delete("0.0", "end")
        script_textbox.insert("0.0", text)
    except:
        pass

def copy_result():
    text = result_textbox.get("0.0", "end-1c").strip()
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)


root = ctk.CTk()
root.geometry("900x800")
root.title("Clipwise Video Prompt Generator")

title_label = ctk.CTkLabel(root, text="Clipwise Video Prompt Generator", font=ctk.CTkFont(size=28, weight="bold"))
title_label.pack(pady=(15, 5))

frame = ctk.CTkFrame(root)
frame.pack(fill="both", expand=True, padx=15, pady=10)

script_label = ctk.CTkLabel(frame, text="Video Script", font=ctk.CTkFont(weight="bold"))
script_label.pack(anchor="w", padx=10, pady=(10, 2))

script_frame = ctk.CTkFrame(frame, fg_color="transparent")
script_frame.pack(fill="x", padx=10, pady=(0, 10))

script_textbox = ctk.CTkTextbox(script_frame, height=120, font=ctk.CTkFont(size=13))
script_textbox.pack(side="left", fill="x", expand=True)

paste_btn = ctk.CTkButton(script_frame, text="Paste", width=70, command=paste_script)
paste_btn.pack(side="right", padx=(5, 0))

params_frame = ctk.CTkFrame(frame, fg_color="transparent")
params_frame.pack(fill="x", padx=10, pady=5)

ctk.CTkLabel(params_frame, text="Content Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
content_dropdown = ctk.CTkComboBox(params_frame, values=CONTENT_TYPES, width=200)
content_dropdown.set("Spiritual / Mayan wisdom")
content_dropdown.grid(row=1, column=0, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Camera Movement", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
camera_dropdown = ctk.CTkComboBox(params_frame, values=CAMERA_MOVEMENTS, width=200)
camera_dropdown.set("Slow push in")
camera_dropdown.grid(row=1, column=1, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Model", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
model_dropdown = ctk.CTkComboBox(params_frame, values=MODELS, width=200)
model_dropdown.set("gemma3:1b-it-qat")
model_dropdown.grid(row=3, column=0, padx=(0, 15), pady=2)

generate_btn = ctk.CTkButton(frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
generate_btn.pack(fill="x", padx=10, pady=(15, 10))

result_label = ctk.CTkLabel(frame, text="Generated Clipwise Prompt", font=ctk.CTkFont(weight="bold"))
result_label.pack(anchor="w", padx=10, pady=(5, 2))

result_frame = ctk.CTkFrame(frame, fg_color="transparent")
result_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

result_textbox = ctk.CTkTextbox(result_frame, font=ctk.CTkFont(size=13))
result_textbox.pack(side="left", fill="both", expand=True)

copy_btn = ctk.CTkButton(result_frame, text="Copy", width=70, command=copy_result)
copy_btn.pack(side="right", padx=(5, 0))

root.mainloop()
