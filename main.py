import subprocess
from datetime import datetime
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


root = ctk.CTk()
root.geometry("950x850")
root.title("Content Generator Suite")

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
    default_model = "gemma3:1b-it-qat" if "gemma3:1b-it-qat" in avail_models else avail_models[0]
    model_dropdown.set(default_model)

tabview = ctk.CTkTabview(root)
tabview.pack(fill="both", expand=True, padx=10, pady=10)


def build_smedia_tab(tab):
    with open("smediaGenerator.gen") as f:
        template = f.read()

    TONES = ["Professional", "Friendly", "Inspirational", "Educational", "Humorous"]
    LENGTHS = ["Short", "Medium", "Long"]
    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
    AUDIENCES = ["General", "Spiritual seekers", "Personal growth enthusiasts", "Ancient wisdom followers", "Entrepreneurs", "Creatives"]

    topic_textbox = ctk.CTkTextbox(tab, height=80, font=ctk.CTkFont(size=13))
    topic_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_topic():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            topic_textbox.delete("0.0", "end")
            topic_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_topic)
    paste_btn.pack(anchor="e", padx=10)

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    audience_dropdown = ctk.CTkComboBox(params_frame, values=AUDIENCES, width=180)
    audience_dropdown.set("Spiritual seekers")
    audience_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Tone", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    tone_dropdown = ctk.CTkComboBox(params_frame, values=TONES, width=180)
    tone_dropdown.set("Inspirational")
    tone_dropdown.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Length", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, sticky="w", pady=2)
    length_dropdown = ctk.CTkComboBox(params_frame, values=LENGTHS, width=180)
    length_dropdown.set("Medium")
    length_dropdown.grid(row=1, column=2, pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=3, column=0, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        topic = topic_textbox.get("0.0", "end-1c").strip()
        if not topic:
            return
        model = model_dropdown.get()
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        audience = audience_dropdown.get()
        tone = tone_dropdown.get()
        length = length_dropdown.get()
        lang = language_dropdown.get()

        prompt = template.replace("[TOPIC]", topic)
        prompt = prompt.replace("[AUDIENCE]", audience)
        prompt = prompt.replace("[Professional / Friendly / Inspirational / Educational / Humorous]", tone)
        prompt = prompt.replace("[Short / Medium / Long]", length)
        prompt = prompt.replace("[LANGUAGE]", lang)

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"facebook-posts-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_image_tab(tab):
    with open("imagePromptGenerator.gen") as f:
        template = f.read()

    STYLES = ["Cinematic", "Hyperrealistic", "Fantasy", "Mystical", "Ancient", "Documentary", "Spiritual", "Futuristic", "Surreal", "Photorealistic"]
    SHOT_TYPES = ["Close-up", "Medium shot", "Wide shot", "Aerial shot", "Drone perspective", "Low angle", "Ultra wide cinematic shot"]
    LIGHTING_OPTIONS = ["Golden hour", "Moonlight", "Volumetric lighting", "Rim lighting", "Soft diffused light", "Dramatic shadows", "Torchlight", "Ethereal glow"]
    ASPECT_RATIOS = ["9:16 (Reels/TikTok)", "16:9 (YouTube)", "1:1 (Social posts)", "4:5 (Facebook/Instagram)"]
    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    desc_textbox = ctk.CTkTextbox(tab, height=80, font=ctk.CTkFont(size=13))
    desc_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(anchor="e", padx=10)

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Style", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    style_dropdown = ctk.CTkComboBox(params_frame, values=STYLES, width=180)
    style_dropdown.set("Cinematic")
    style_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Shot Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    shot_dropdown = ctk.CTkComboBox(params_frame, values=SHOT_TYPES, width=180)
    shot_dropdown.set("Ultra wide cinematic shot")
    shot_dropdown.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Lighting", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, sticky="w", pady=2)
    lighting_dropdown = ctk.CTkComboBox(params_frame, values=LIGHTING_OPTIONS, width=180)
    lighting_dropdown.set("Golden hour")
    lighting_dropdown.grid(row=1, column=2, pady=2)

    ctk.CTkLabel(params_frame, text="Aspect Ratio", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    ratio_dropdown = ctk.CTkComboBox(params_frame, values=ASPECT_RATIOS, width=180)
    ratio_dropdown.set("4:5 (Facebook/Instagram)")
    ratio_dropdown.grid(row=3, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=2, sticky="w", pady=(10, 2))
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=3, column=2, pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        topic = desc_textbox.get("0.0", "end-1c").strip()
        if not topic:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        style = style_dropdown.get()
        shot = shot_dropdown.get()
        lighting = lighting_dropdown.get()
        ratio = ratio_dropdown.get()

        lang = language_dropdown.get()
        prompt = template.replace("[INSERT THEME, SCRIPT, IDEA, OR DESCRIPTION]", topic)
        prompt = prompt.replace("[LANGUAGE]", lang)
        prompt += f"\n\nAdditional specifications:\n- Preferred Style: {style}\n- Shot Type: {shot}\n- Lighting: {lighting}\n- Aspect Ratio: {ratio}"

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"image-prompts-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_viral_tab(tab):
    with open("viralReelGenerator.gen") as f:
        template = f.read()

    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
    AUDIENCES = ["General", "Spiritual seekers", "Personal growth enthusiasts", "Ancient wisdom followers", "Entrepreneurs", "Creatives"]

    topic_textbox = ctk.CTkTextbox(tab, height=80, font=ctk.CTkFont(size=13))
    topic_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_topic():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            topic_textbox.delete("0.0", "end")
            topic_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_topic)
    paste_btn.pack(anchor="e", padx=10)

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    audience_dropdown = ctk.CTkComboBox(params_frame, values=AUDIENCES, width=180)
    audience_dropdown.set("Spiritual seekers")
    audience_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=1, column=1, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        topic = topic_textbox.get("0.0", "end-1c").strip()
        if not topic:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        audience = audience_dropdown.get()
        lang = language_dropdown.get()

        prompt = template.replace("[INSERT TOPIC]", topic)
        prompt = prompt.replace("[DESCRIBE AUDIENCE]", audience)
        prompt = prompt.replace("[SPANISH OR ENGLISH]", lang)
        prompt = prompt.replace("[LANGUAGE]", lang)

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"viral-reels-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_clipwise_tab(tab):
    with open("clipwiseGenerator.gen") as f:
        template = f.read()

    CONTENT_TYPES = ["General", "Spiritual / Mayan wisdom", "Ancient civilizations", "Personal transformation", "Documentary style"]
    CAMERA_MOVEMENTS = ["Slow push in", "Drone reveal", "Orbit shot", "Tracking shot", "Handheld documentary", "Cinematic zoom", "Time-lapse", "Hyperlapse"]
    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    script_textbox = ctk.CTkTextbox(tab, height=100, font=ctk.CTkFont(size=13))
    script_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_script():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            script_textbox.delete("0.0", "end")
            script_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_script)
    paste_btn.pack(anchor="e", padx=10)

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Content Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    content_dropdown = ctk.CTkComboBox(params_frame, values=CONTENT_TYPES, width=180)
    content_dropdown.set("Spiritual / Mayan wisdom")
    content_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Camera Movement", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    camera_dropdown = ctk.CTkComboBox(params_frame, values=CAMERA_MOVEMENTS, width=180)
    camera_dropdown.set("Slow push in")
    camera_dropdown.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=3, column=0, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        script = script_textbox.get("0.0", "end-1c").strip()
        if not script:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        content_type = content_dropdown.get()
        camera = camera_dropdown.get()

        lang = language_dropdown.get()
        prompt = template.replace("[PASTE VIDEO SCRIPT HERE]", script)
        prompt = prompt.replace("[LANGUAGE]", lang)
        prompt += f"\n\nAdditional specifications:\n- Content Type: {content_type}\n- Preferred Camera Movement: {camera}"

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"clipwise-videos-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_store_tab(tab):
    with open("completeStore.gen") as f:
        template = f.read()

    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    app_textbox = ctk.CTkTextbox(tab, height=100, font=ctk.CTkFont(size=13))
    app_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_app():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            app_textbox.delete("0.0", "end")
            app_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_app)
    paste_btn.pack(anchor="e", padx=10)

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        app_info = app_textbox.get("0.0", "end-1c").strip()
        if not app_info:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        lang = language_dropdown.get()
        prompt = template.replace("[PASTE APP DESCRIPTION]", app_info)
        prompt = prompt.replace("[LANGUAGE]", lang)

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"store-listing-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_feature_tab(tab):
    with open("featuregraphics.gen") as f:
        template = f.read()

    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    ctk.CTkLabel(tab, text="App Name", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 2))
    name_entry = ctk.CTkEntry(tab, font=ctk.CTkFont(size=13))
    name_entry.pack(fill="x", padx=10, pady=(0, 5))

    ctk.CTkLabel(tab, text="App Description", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5, 2))

    desc_frame = ctk.CTkFrame(tab, fg_color="transparent")
    desc_frame.pack(fill="x", padx=10, pady=(0, 5))

    desc_textbox = ctk.CTkTextbox(desc_frame, height=80, font=ctk.CTkFont(size=13))
    desc_textbox.pack(side="left", fill="x", expand=True)

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(desc_frame, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(side="right", padx=(5, 0))

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        name = name_entry.get().strip()
        desc = desc_textbox.get("0.0", "end-1c").strip()
        if not name or not desc:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        lang = language_dropdown.get()
        prompt = template.replace("[APP NAME]", name)
        prompt = prompt.replace("[APP DESCRIPTION]", desc)
        prompt = prompt.replace("[LANGUAGE]", lang)

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"feature-graphics-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_screenshots_tab(tab):
    with open("screenshots.gen") as f:
        template = f.read()

    LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    ctk.CTkLabel(tab, text="App Name", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 2))
    name_entry = ctk.CTkEntry(tab, font=ctk.CTkFont(size=13))
    name_entry.pack(fill="x", padx=10, pady=(0, 5))

    ctk.CTkLabel(tab, text="App Description", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5, 2))

    desc_frame = ctk.CTkFrame(tab, fg_color="transparent")
    desc_frame.pack(fill="x", padx=10, pady=(0, 5))

    desc_textbox = ctk.CTkTextbox(desc_frame, height=80, font=ctk.CTkFont(size=13))
    desc_textbox.pack(side="left", fill="x", expand=True)

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(desc_frame, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(side="right", padx=(5, 0))

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    language_dropdown = ctk.CTkComboBox(params_frame, values=LANGUAGES, width=180)
    language_dropdown.set("Spanish")
    language_dropdown.grid(row=1, column=0, padx=(0, 10), pady=2)

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    def copy_result():
        text = result_textbox.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    def generate():
        name = name_entry.get().strip()
        desc = desc_textbox.get("0.0", "end-1c").strip()
        if not name or not desc:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return
        lang = language_dropdown.get()
        prompt = template.replace("[APP NAME]", name)
        prompt = template.replace("[PASTE DESCRIPTION]", desc)
        prompt = prompt.replace("[LANGUAGE]", lang)

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            response = chat(model=model, messages=[{"role": "user", "content": prompt}])
            text = response["message"]["content"].strip()
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"screenshots-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    copy_btn = ctk.CTkButton(btn_frame, text="Copy", width=70, command=copy_result)
    copy_btn.pack(side="right", padx=(5, 0))


def build_facebook_and_image_tab(tab):
    with open("smediaGenerator.gen") as f:
        fb_template = f.read()
    with open("imagePromptGenerator.gen") as f:
        img_template = f.read()

    FB_TONES = ["Professional", "Friendly", "Inspirational", "Educational", "Humorous"]
    FB_LENGTHS = ["Short", "Medium", "Long"]
    FB_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
    FB_AUDIENCES = ["General", "Spiritual seekers", "Personal growth enthusiasts", "Ancient wisdom followers", "Entrepreneurs", "Creatives"]

    IMG_STYLES = ["Cinematic", "Hyperrealistic", "Fantasy", "Mystical", "Ancient", "Documentary", "Spiritual", "Futuristic", "Surreal", "Photorealistic"]
    IMG_SHOT_TYPES = ["Close-up", "Medium shot", "Wide shot", "Aerial shot", "Drone perspective", "Low angle", "Ultra wide cinematic shot"]
    IMG_LIGHTING = ["Golden hour", "Moonlight", "Volumetric lighting", "Rim lighting", "Soft diffused light", "Dramatic shadows", "Torchlight", "Ethereal glow"]
    IMG_RATIOS = ["9:16 (Reels/TikTok)", "16:9 (YouTube)", "1:1 (Social posts)", "4:5 (Facebook/Instagram)"]
    IMG_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    desc_textbox = ctk.CTkTextbox(tab, height=80, font=ctk.CTkFont(size=13))
    desc_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(anchor="e", padx=10)

    inner = ctk.CTkTabview(tab)
    inner.pack(fill="both", expand=True, padx=10, pady=5)

    fb_tab = inner.add("Facebook Posts")
    fb_params = ctk.CTkFrame(fb_tab, fg_color="transparent")
    fb_params.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(fb_params, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    fb_audience = ctk.CTkComboBox(fb_params, values=FB_AUDIENCES, width=180)
    fb_audience.set("Spiritual seekers")
    fb_audience.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(fb_params, text="Tone", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    fb_tone = ctk.CTkComboBox(fb_params, values=FB_TONES, width=180)
    fb_tone.set("Inspirational")
    fb_tone.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(fb_params, text="Length", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, sticky="w", pady=2)
    fb_length = ctk.CTkComboBox(fb_params, values=FB_LENGTHS, width=180)
    fb_length.set("Medium")
    fb_length.grid(row=1, column=2, pady=2)

    ctk.CTkLabel(fb_params, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    fb_lang = ctk.CTkComboBox(fb_params, values=FB_LANGUAGES, width=180)
    fb_lang.set("Spanish")
    fb_lang.grid(row=3, column=0, padx=(0, 10), pady=2)

    fb_result = ctk.CTkTextbox(fb_tab, font=ctk.CTkFont(size=13))
    fb_result.pack(fill="both", expand=True, padx=10, pady=5)

    def fb_copy():
        text = fb_result.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    fb_copy_btn = ctk.CTkButton(fb_tab, text="Copy", width=70, command=fb_copy)
    fb_copy_btn.pack(anchor="e", padx=10, pady=(0, 5))

    img_tab = inner.add("Image Prompts")
    img_params = ctk.CTkFrame(img_tab, fg_color="transparent")
    img_params.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(img_params, text="Style", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    img_style = ctk.CTkComboBox(img_params, values=IMG_STYLES, width=180)
    img_style.set("Cinematic")
    img_style.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(img_params, text="Shot Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    img_shot = ctk.CTkComboBox(img_params, values=IMG_SHOT_TYPES, width=180)
    img_shot.set("Ultra wide cinematic shot")
    img_shot.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(img_params, text="Lighting", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, sticky="w", pady=2)
    img_lighting = ctk.CTkComboBox(img_params, values=IMG_LIGHTING, width=180)
    img_lighting.set("Golden hour")
    img_lighting.grid(row=1, column=2, pady=2)

    ctk.CTkLabel(img_params, text="Aspect Ratio", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    img_ratio = ctk.CTkComboBox(img_params, values=IMG_RATIOS, width=180)
    img_ratio.set("4:5 (Facebook/Instagram)")
    img_ratio.grid(row=3, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(img_params, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=2, sticky="w", pady=(10, 2))
    img_lang = ctk.CTkComboBox(img_params, values=IMG_LANGUAGES, width=180)
    img_lang.set("Spanish")
    img_lang.grid(row=3, column=2, pady=2)

    img_result = ctk.CTkTextbox(img_tab, font=ctk.CTkFont(size=13))
    img_result.pack(fill="both", expand=True, padx=10, pady=5)

    def img_copy():
        text = img_result.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    img_copy_btn = ctk.CTkButton(img_tab, text="Copy", width=70, command=img_copy)
    img_copy_btn.pack(anchor="e", padx=10, pady=(0, 5))

    def generate():
        description = desc_textbox.get("0.0", "end-1c").strip()
        if not description:
            return

        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            fb_result.delete("0.0", "end")
            fb_result.insert("0.0", "Error: no models installed")
            img_result.delete("0.0", "end")
            img_result.insert("0.0", "Error: no models installed")
            return

        fb_prompt = fb_template.replace("[TOPIC]", description)
        fb_prompt = fb_prompt.replace("[AUDIENCE]", fb_audience.get())
        fb_prompt = fb_prompt.replace("[Professional / Friendly / Inspirational / Educational / Humorous]", fb_tone.get())
        fb_prompt = fb_prompt.replace("[Short / Medium / Long]", fb_length.get())
        fb_prompt = fb_prompt.replace("[LANGUAGE]", fb_lang.get())

        generate_btn.configure(state="disabled", text="Generating Facebook Posts...")
        generate_btn.update()

        try:
            fb_resp = chat(model=model, messages=[{"role": "user", "content": fb_prompt}])
            fb_text = fb_resp["message"]["content"].strip()
            fb_result.delete("0.0", "end")
            fb_result.insert("0.0", fb_text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"facebook-posts-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(fb_text)
        except Exception as e:
            fb_result.delete("0.0", "end")
            fb_result.insert("0.0", f"Error: {e}")

        generate_btn.configure(text="Generating Image Prompts...")
        generate_btn.update()

        img_prompt = img_template.replace("[INSERT THEME, SCRIPT, IDEA, OR DESCRIPTION]", description)
        img_prompt = img_prompt.replace("[LANGUAGE]", img_lang.get())
        img_prompt += f"\n\nAdditional specifications:\n- Preferred Style: {img_style.get()}\n- Shot Type: {img_shot.get()}\n- Lighting: {img_lighting.get()}\n- Aspect Ratio: {img_ratio.get()}"

        try:
            img_resp = chat(model=model, messages=[{"role": "user", "content": img_prompt}])
            img_text = img_resp["message"]["content"].strip()
            img_result.delete("0.0", "end")
            img_result.insert("0.0", img_text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"image-prompts-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(img_text)
        except Exception as e:
            img_result.delete("0.0", "end")
            img_result.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(5, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)


build_facebook_and_image_tab(tabview.add("Facebook and Image"))
def build_viral_and_clipwise_tab(tab):
    with open("viralReelGenerator.gen") as f:
        viral_template = f.read()
    with open("clipwiseGenerator.gen") as f:
        clipwise_template = f.read()

    VIRAL_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
    VIRAL_AUDIENCES = ["General", "Spiritual seekers", "Personal growth enthusiasts", "Ancient wisdom followers", "Entrepreneurs", "Creatives"]

    CLIPWISE_CONTENT_TYPES = ["General", "Spiritual / Mayan wisdom", "Ancient civilizations", "Personal transformation", "Documentary style"]
    CLIPWISE_CAMERA_MOVEMENTS = ["Slow push in", "Drone reveal", "Orbit shot", "Tracking shot", "Handheld documentary", "Cinematic zoom", "Time-lapse", "Hyperlapse"]
    CLIPWISE_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    desc_textbox = ctk.CTkTextbox(tab, height=80, font=ctk.CTkFont(size=13))
    desc_textbox.pack(fill="x", padx=10, pady=(10, 5))

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(anchor="e", padx=10)

    inner = ctk.CTkTabview(tab)
    inner.pack(fill="both", expand=True, padx=10, pady=5)

    viral_tab = inner.add("Viral Reels")
    viral_params = ctk.CTkFrame(viral_tab, fg_color="transparent")
    viral_params.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(viral_params, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    viral_audience = ctk.CTkComboBox(viral_params, values=VIRAL_AUDIENCES, width=180)
    viral_audience.set("Spiritual seekers")
    viral_audience.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(viral_params, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    viral_lang = ctk.CTkComboBox(viral_params, values=VIRAL_LANGUAGES, width=180)
    viral_lang.set("Spanish")
    viral_lang.grid(row=1, column=1, padx=(0, 10), pady=2)

    viral_result = ctk.CTkTextbox(viral_tab, font=ctk.CTkFont(size=13))
    viral_result.pack(fill="both", expand=True, padx=10, pady=5)

    def viral_copy():
        text = viral_result.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    viral_copy_btn = ctk.CTkButton(viral_tab, text="Copy", width=70, command=viral_copy)
    viral_copy_btn.pack(anchor="e", padx=10, pady=(0, 5))

    clipwise_tab = inner.add("Clipwise Videos")
    clipwise_params = ctk.CTkFrame(clipwise_tab, fg_color="transparent")
    clipwise_params.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(clipwise_params, text="Content Type", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    clipwise_content = ctk.CTkComboBox(clipwise_params, values=CLIPWISE_CONTENT_TYPES, width=180)
    clipwise_content.set("Spiritual / Mayan wisdom")
    clipwise_content.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(clipwise_params, text="Camera Movement", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    clipwise_camera = ctk.CTkComboBox(clipwise_params, values=CLIPWISE_CAMERA_MOVEMENTS, width=180)
    clipwise_camera.set("Slow push in")
    clipwise_camera.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(clipwise_params, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    clipwise_lang = ctk.CTkComboBox(clipwise_params, values=CLIPWISE_LANGUAGES, width=180)
    clipwise_lang.set("Spanish")
    clipwise_lang.grid(row=3, column=0, padx=(0, 10), pady=2)

    clipwise_result = ctk.CTkTextbox(clipwise_tab, font=ctk.CTkFont(size=13))
    clipwise_result.pack(fill="both", expand=True, padx=10, pady=5)

    def clipwise_copy():
        text = clipwise_result.get("0.0", "end-1c").strip()
        if text:
            w = tab.winfo_toplevel()
            w.clipboard_clear()
            w.clipboard_append(text)

    clipwise_copy_btn = ctk.CTkButton(clipwise_tab, text="Copy", width=70, command=clipwise_copy)
    clipwise_copy_btn.pack(anchor="e", padx=10, pady=(0, 5))

    def generate():
        description = desc_textbox.get("0.0", "end-1c").strip()
        if not description:
            return

        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            viral_result.delete("0.0", "end")
            viral_result.insert("0.0", "Error: no models installed")
            clipwise_result.delete("0.0", "end")
            clipwise_result.insert("0.0", "Error: no models installed")
            return

        viral_prompt = viral_template.replace("[INSERT TOPIC]", description)
        viral_prompt = viral_prompt.replace("[DESCRIBE AUDIENCE]", viral_audience.get())
        viral_prompt = viral_prompt.replace("[SPANISH OR ENGLISH]", viral_lang.get())
        viral_prompt = viral_prompt.replace("[LANGUAGE]", viral_lang.get())

        generate_btn.configure(state="disabled", text="Generating Viral Reels...")
        generate_btn.update()

        try:
            viral_resp = chat(model=model, messages=[{"role": "user", "content": viral_prompt}])
            viral_text = viral_resp["message"]["content"].strip()
            viral_result.delete("0.0", "end")
            viral_result.insert("0.0", viral_text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"viral-reels-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(viral_text)
        except Exception as e:
            viral_result.delete("0.0", "end")
            viral_result.insert("0.0", f"Error: {e}")

        generate_btn.configure(text="Generating Clipwise Videos...")
        generate_btn.update()

        clipwise_prompt = clipwise_template.replace("[PASTE VIDEO SCRIPT HERE]", description)
        clipwise_prompt = clipwise_prompt.replace("[LANGUAGE]", clipwise_lang.get())
        clipwise_prompt += f"\n\nAdditional specifications:\n- Content Type: {clipwise_content.get()}\n- Preferred Camera Movement: {clipwise_camera.get()}"

        try:
            clipwise_resp = chat(model=model, messages=[{"role": "user", "content": clipwise_prompt}])
            clipwise_text = clipwise_resp["message"]["content"].strip()
            clipwise_result.delete("0.0", "end")
            clipwise_result.insert("0.0", clipwise_text)
            print('\a', end='', flush=True)
            now = datetime.now()
            with open(f"clipwise-videos-{now.second}-{now.minute}-{now.hour}.txt", "w", encoding="utf-8") as f:
                f.write(clipwise_text)
        except Exception as e:
            clipwise_result.delete("0.0", "end")
            clipwise_result.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(5, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)


build_viral_and_clipwise_tab(tabview.add("Viral and Clipwise"))
build_store_tab(tabview.add("Store Listing"))
build_feature_tab(tabview.add("Feature Graphics"))
build_screenshots_tab(tabview.add("Screenshots"))

root.mainloop()
