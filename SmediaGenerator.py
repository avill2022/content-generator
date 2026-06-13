from ollama import chat
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

PROMPT_FILE = "smediaGenerator.gen"

TONES = ["Professional", "Friendly", "Inspirational", "Educational", "Humorous"]
LENGTHS = ["Short", "Medium", "Long"]
LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
AUDIENCES = [
    "General", "Spiritual seekers", "Personal growth enthusiasts",
    "Ancient wisdom followers", "Entrepreneurs", "Creatives"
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
    topic = topic_textbox.get("0.0", "end-1c").strip()
    if not topic:
        return

    model = model_dropdown.get()
    audience = audience_dropdown.get()
    tone = tone_dropdown.get()
    length = length_dropdown.get()
    lang = language_dropdown.get()

    template = load_prompt_template()
    prompt = template.replace("[TOPIC]", topic)
    prompt = prompt.replace("[AUDIENCE]", audience)
    prompt = prompt.replace("[Professional / Friendly / Inspirational / Educational / Humorous]", tone)
    prompt = prompt.replace("[Short / Medium / Long]", length)
    prompt += f"\n\nThe content must be in {lang}."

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


def paste_topic():
    try:
        text = root.clipboard_get()
        topic_textbox.delete("0.0", "end")
        topic_textbox.insert("0.0", text)
    except:
        pass

def copy_result():
    text = result_textbox.get("0.0", "end-1c").strip()
    if text:
        root.clipboard_clear()
        root.clipboard_append(text)


root = ctk.CTk()
root.geometry("900x800")
root.title("Facebook Content Generator")

title_label = ctk.CTkLabel(root, text="Facebook Content Generator", font=ctk.CTkFont(size=28, weight="bold"))
title_label.pack(pady=(15, 5))

frame = ctk.CTkFrame(root)
frame.pack(fill="both", expand=True, padx=15, pady=10)

topic_label = ctk.CTkLabel(frame, text="Topic", font=ctk.CTkFont(weight="bold"))
topic_label.pack(anchor="w", padx=10, pady=(10, 2))

topic_frame = ctk.CTkFrame(frame, fg_color="transparent")
topic_frame.pack(fill="x", padx=10, pady=(0, 10))

topic_textbox = ctk.CTkTextbox(topic_frame, height=80, font=ctk.CTkFont(size=13))
topic_textbox.pack(side="left", fill="x", expand=True)

paste_btn = ctk.CTkButton(topic_frame, text="Paste", width=70, command=paste_topic)
paste_btn.pack(side="right", padx=(5, 0))

params_frame = ctk.CTkFrame(frame, fg_color="transparent")
params_frame.pack(fill="x", padx=10, pady=5)

ctk.CTkLabel(params_frame, text="Target Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
audience_dropdown = ctk.CTkComboBox(params_frame, values=AUDIENCES, width=200)
audience_dropdown.set("Spiritual seekers")
audience_dropdown.grid(row=1, column=0, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Tone", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
tone_dropdown = ctk.CTkComboBox(params_frame, values=TONES, width=200)
tone_dropdown.set("Inspirational")
tone_dropdown.grid(row=1, column=1, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Post Length", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
length_dropdown = ctk.CTkComboBox(params_frame, values=LENGTHS, width=200)
length_dropdown.set("Medium")
length_dropdown.grid(row=3, column=0, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=1, sticky="w", pady=(10, 2))
language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=200)
language_dropdown.set("Spanish")
language_dropdown.grid(row=3, column=1, padx=(0, 15), pady=2)

ctk.CTkLabel(params_frame, text="Model", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, sticky="w", pady=(10, 2))
model_dropdown = ctk.CTkComboBox(params_frame, values=MODELS, width=200)
model_dropdown.set("gemma3:1b-it-qat")
model_dropdown.grid(row=5, column=0, padx=(0, 15), pady=2)

generate_btn = ctk.CTkButton(frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
generate_btn.pack(fill="x", padx=10, pady=(15, 10))

result_label = ctk.CTkLabel(frame, text="Generated Content", font=ctk.CTkFont(weight="bold"))
result_label.pack(anchor="w", padx=10, pady=(5, 2))

result_frame = ctk.CTkFrame(frame, fg_color="transparent")
result_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

result_textbox = ctk.CTkTextbox(result_frame, font=ctk.CTkFont(size=13))
result_textbox.pack(side="left", fill="both", expand=True)

copy_btn = ctk.CTkButton(result_frame, text="Copy", width=70, command=copy_result)
copy_btn.pack(side="right", padx=(5, 0))

root.mainloop()
