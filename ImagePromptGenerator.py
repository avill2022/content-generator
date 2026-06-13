from ollama import chat
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

PROMPT_FILE = "AI Image Prompt Generator.gen"

STYLES = [
    "Cinematic", "Hyperrealistic", "Fantasy", "Mystical", "Ancient",
    "Documentary", "Spiritual", "Futuristic", "Surreal", "Photorealistic"
]

SHOT_TYPES = [
    "Close-up", "Medium shot", "Wide shot", "Aerial shot",
    "Drone perspective", "Low angle", "Ultra wide cinematic shot"
]

LIGHTING_OPTIONS = [
    "Golden hour", "Moonlight", "Volumetric lighting", "Rim lighting",
    "Soft diffused light", "Dramatic shadows", "Torchlight", "Ethereal glow"
]

ASPECT_RATIOS = ["9:16 (Reels/TikTok)", "16:9 (YouTube)", "1:1 (Social posts)", "4:5 (Facebook/Instagram)"]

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
    topic = description_textbox.get("0.0", "end-1c").strip()
    if not topic:
        return

    model = model_dropdown.get()
    style = style_dropdown.get()
    shot = shot_dropdown.get()
    lighting = lighting_dropdown.get()
    ratio = ratio_dropdown.get()

    template = load_prompt_template()
    prompt = template.replace("[INSERT THEME, SCRIPT, IDEA, OR DESCRIPTION]", topic)

    extra = "\n\nAdditional specifications:\n"
    extra += f"- Preferred Style: {style}\n"
    extra += f"- Shot Type: {shot}\n"
    extra += f"- Lighting: {lighting}\n"
    extra += f"- Aspect Ratio: {ratio}\n"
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


def paste_description():
    try:
        text = root.clipboard_get()
        description_textbox.delete("0.0", "end")
        description_textbox.insert("0.0", text)
    except:
        pass

def copy_result():
    text = result_textbox.get("0.0", "end-1c").strip()
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)


root = ctk.CTk()
root.geometry("900x800")
root.title("AI Image Prompt Generator")

title_label = ctk.CTkLabel(root, text="AI Image Prompt Generator", font=ctk.CTkFont(size=28, weight="bold"))
title_label.pack(pady=(15, 5))

frame = ctk.CTkFrame(root)
frame.pack(fill="both", expand=True, padx=15, pady=10)

description_label = ctk.CTkLabel(frame, text="Theme / Description", font=ctk.CTkFont(weight="bold"))
description_label.pack(anchor="w", padx=10, pady=(10, 2))

desc_frame = ctk.CTkFrame(frame, fg_color="transparent")
desc_frame.pack(fill="x", padx=10, pady=(0, 10))

description_textbox = ctk.CTkTextbox(desc_frame, height=100, font=ctk.CTkFont(size=13))
description_textbox.pack(side="left", fill="x", expand=True)

paste_btn = ctk.CTkButton(desc_frame, text="Paste", width=70, command=paste_description)
paste_btn.pack(side="right", padx=(5, 0))

params_frame = ctk.CTkFrame(frame, fg_color="transparent")
params_frame.pack(fill="x", padx=10, pady=5)

ctk.CTkLabel(params_frame, text="Style", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
style_dropdown = ctk.CTkComboBox(params_frame, values=STYLES, width=200)
style_dropdown.set("Cinematic")
style_dropdown.grid(row=1, column=0, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Shot Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
shot_dropdown = ctk.CTkComboBox(params_frame, values=SHOT_TYPES, width=200)
shot_dropdown.set("Ultra wide cinematic shot")
shot_dropdown.grid(row=1, column=1, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Lighting", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
lighting_dropdown = ctk.CTkComboBox(params_frame, values=LIGHTING_OPTIONS, width=200)
lighting_dropdown.set("Golden hour")
lighting_dropdown.grid(row=3, column=0, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Aspect Ratio", font=ctk.CTkFont(weight="bold")).grid(row=2, column=1, sticky="w", pady=(10, 2))
ratio_dropdown = ctk.CTkComboBox(params_frame, values=ASPECT_RATIOS, width=200)
ratio_dropdown.set("4:5 (Facebook/Instagram)")
ratio_dropdown.grid(row=3, column=1, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Model", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, sticky="w", pady=(10, 2))
model_dropdown = ctk.CTkComboBox(params_frame, values=MODELS, width=200)
model_dropdown.set("gemma3:1b-it-qat")
model_dropdown.grid(row=5, column=0, padx=(0, 15), pady=2)

generate_btn = ctk.CTkButton(frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
generate_btn.pack(fill="x", padx=10, pady=(15, 10))

result_label = ctk.CTkLabel(frame, text="Generated Prompt", font=ctk.CTkFont(weight="bold"))
result_label.pack(anchor="w", padx=10, pady=(5, 2))

result_frame = ctk.CTkFrame(frame, fg_color="transparent")
result_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

result_textbox = ctk.CTkTextbox(result_frame, font=ctk.CTkFont(size=13))
result_textbox.pack(side="left", fill="both", expand=True)

copy_btn = ctk.CTkButton(result_frame, text="Copy", width=70, command=copy_result)
copy_btn.pack(side="right", padx=(5, 0))

root.mainloop()
