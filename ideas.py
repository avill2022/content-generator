import subprocess
import json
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
root.title("Content Ideas Generator")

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


def build_ideas_tab(tab):
    ctk.CTkLabel(tab, text="Enter your content description:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

    desc_textbox = ctk.CTkTextbox(tab, height=120, font=ctk.CTkFont(size=13))
    desc_textbox.pack(fill="x", padx=10, pady=(0, 5))

    def paste_desc():
        try:
            text = tab.winfo_toplevel().clipboard_get()
            desc_textbox.delete("0.0", "end")
            desc_textbox.insert("0.0", text)
        except:
            pass

    paste_btn = ctk.CTkButton(tab, text="Paste", width=70, command=paste_desc)
    paste_btn.pack(anchor="e", padx=10)

    ctk.CTkLabel(tab, text="Generated Ideas:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 5))

    def save_ideas(new_ideas):
        existing = load_existing_ideas()
        max_id = 0
        for idea in existing:
            max_id = max(max_id, idea.get('id', 0))
        for idea in new_ideas:
            max_id += 1
            idea['id'] = max_id
        existing.extend(new_ideas)
        with open("ideas.json", "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=4)

    def display_ideas():
        ideas = load_existing_ideas()
        result_textbox.delete("0.0", "end")
        if not ideas:
            result_textbox.insert("0.0", "No ideas yet. Generate some ideas first.")
            return
        for idea in ideas:
            result_textbox.insert("end", f"ID: {idea.get('id', 'N/A')} | {idea.get('name', 'N/A')}\n")
            result_textbox.insert("end", f"   {idea.get('description', 'N/A')}\n\n")

    def generate():
        description = desc_textbox.get("0.0", "end-1c").strip()
        if not description:
            return
        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return

        generate_btn.configure(state="disabled", text="Analyzing...")
        generate_btn.update()

        try:
            count_prompt = f"""Based on the following content description, determine how many content ideas can be created (minimum 1, maximum 10). 

Description: {description}

Respond ONLY with a number (1-10). No other text."""

            count_response = chat(model=model, messages=[{"role": "user", "content": count_prompt}])
            count_text = count_response["message"]["content"].strip()

            try:
                num_ideas = int(''.join(filter(str.isdigit, count_text)))
                num_ideas = max(1, min(10, num_ideas))
            except:
                num_ideas = 3

            ideas_prompt = f"""Generate {num_ideas} content ideas based on this description. For each idea, provide:
1. A short name/title (max 5 words)
2. A brief description (2-3 sentences)

Description: {description}

Format your response as a numbered list where each item follows this exact format:
1. NAME: [name]
   DESCRIPTION: [description]

Do not include any other text or explanations."""

            ideas_response = chat(model=model, messages=[{"role": "user", "content": ideas_prompt}])
            ideas_text = ideas_response["message"]["content"].strip()

            ideas = []
            current_idea = {}
            for line in ideas_text.split('\n'):
                line = line.strip()
                if line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.')):
                    if current_idea:
                        ideas.append(current_idea)
                    current_idea = {}
                elif line.startswith('NAME:') or line.startswith('NAME '):
                    current_idea['name'] = line.split(':', 1)[1].strip()
                elif line.startswith('DESCRIPTION:') or line.startswith('DESCRIPTION '):
                    current_idea['description'] = line.split(':', 1)[1].strip()

            if current_idea:
                ideas.append(current_idea)

            if not ideas:
                result_textbox.delete("0.0", "end")
                result_textbox.insert("0.0", "Error: could not parse ideas from response")
                generate_btn.configure(state="normal", text="Generate Ideas")
                return

            save_ideas(ideas)

            display_ideas()

            print('\a', end='', flush=True)

        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate Ideas")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate Ideas", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)

    display_ideas()


def build_facebook_image_tab(tab):
    ctk.CTkLabel(tab, text="Configure Facebook Post and Image Generation", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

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

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    fb_audience = ctk.CTkComboBox(params_frame, values=FB_AUDIENCES, width=180)
    fb_audience.set("Spiritual seekers")
    fb_audience.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Tone", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    fb_tone = ctk.CTkComboBox(params_frame, values=FB_TONES, width=180)
    fb_tone.set("Inspirational")
    fb_tone.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Length", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, sticky="w", pady=2)
    fb_length = ctk.CTkComboBox(params_frame, values=FB_LENGTHS, width=180)
    fb_length.set("Medium")
    fb_length.grid(row=1, column=2, pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    fb_lang = ctk.CTkComboBox(params_frame, values=FB_LANGUAGES, width=180)
    fb_lang.set("Spanish")
    fb_lang.grid(row=3, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Style", font=ctk.CTkFont(weight="bold")).grid(row=2, column=1, sticky="w", pady=(10, 2))
    img_style = ctk.CTkComboBox(params_frame, values=IMG_STYLES, width=180)
    img_style.set("Cinematic")
    img_style.grid(row=3, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Shot Type", font=ctk.CTkFont(weight="bold")).grid(row=2, column=2, sticky="w", pady=(10, 2))
    img_shot = ctk.CTkComboBox(params_frame, values=IMG_SHOT_TYPES, width=180)
    img_shot.set("Ultra wide cinematic shot")
    img_shot.grid(row=3, column=2, pady=2)

    ctk.CTkLabel(params_frame, text="Lighting", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, sticky="w", pady=(10, 2))
    img_lighting = ctk.CTkComboBox(params_frame, values=IMG_LIGHTING, width=180)
    img_lighting.set("Golden hour")
    img_lighting.grid(row=5, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Aspect Ratio", font=ctk.CTkFont(weight="bold")).grid(row=4, column=1, sticky="w", pady=(10, 2))
    img_ratio = ctk.CTkComboBox(params_frame, values=IMG_RATIOS, width=180)
    img_ratio.set("4:5 (Facebook/Instagram)")
    img_ratio.grid(row=5, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Image Language", font=ctk.CTkFont(weight="bold")).grid(row=4, column=2, sticky="w", pady=(10, 2))
    img_lang = ctk.CTkComboBox(params_frame, values=IMG_LANGUAGES, width=180)
    img_lang.set("English")
    img_lang.grid(row=5, column=2, pady=2)

    ctk.CTkLabel(tab, text="Results:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 5))

    def load_ideas():
        try:
            with open("ideas.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                max_id = 0
                for idea in data:
                    if 'id' not in idea:
                        idea['id'] = max_id + 1
                    max_id = max(max_id, idea.get('id', 0))
                return data
            return []
        except:
            return []

    def save_ideas(updated_ideas):
        with open("ideas.json", "w", encoding="utf-8") as f:
            json.dump(updated_ideas, f, ensure_ascii=False, indent=4)

    def generate():
        ideas = load_ideas()
        if not ideas:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no ideas found in ideas.json")
            return

        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            updated_count = 0
            for i, idea in enumerate(ideas):
                if idea.get("published", False):
                    continue
                if 'post' in idea and 'image' in idea:
                    continue

                topic = idea.get('description', '')
                if not topic:
                    continue

                fb_prompt = fb_template.replace("[TOPIC]", topic)
                fb_prompt = fb_prompt.replace("[AUDIENCE]", fb_audience.get())
                fb_prompt = fb_prompt.replace("[Professional / Friendly / Inspirational / Educational / Humorous]", fb_tone.get())
                fb_prompt = fb_prompt.replace("[Short / Medium / Long]", fb_length.get())
                fb_prompt = fb_prompt.replace("[LANGUAGE]", fb_lang.get())

                fb_resp = chat(model=model, messages=[{"role": "user", "content": fb_prompt}])
                fb_text = fb_resp["message"]["content"].strip()
                idea['post'] = fb_text

                img_prompt = img_template.replace("[INSERT THEME, SCRIPT, IDEA, OR DESCRIPTION]", topic)
                img_prompt = img_prompt.replace("[LANGUAGE]", img_lang.get())
                img_prompt += f"\n\nAdditional specifications:\n- Preferred Style: {img_style.get()}\n- Shot Type: {img_shot.get()}\n- Lighting: {img_lighting.get()}\n- Aspect Ratio: {img_ratio.get()}"

                img_resp = chat(model=model, messages=[{"role": "user", "content": img_prompt}])
                img_text = img_resp["message"]["content"].strip()
                idea['image'] = img_text

                updated_count += 1
                result_textbox.delete("0.0", "end")
                result_textbox.insert("0.0", f"Generated {i+1}/{len(ideas)}: {idea.get('name', 'N/A')}")
                result_textbox.update()

            save_ideas(ideas)

            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Completed! Updated {updated_count} ideas in ideas.json")
            print('\a', end='', flush=True)

        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate Facebook & Image")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate Facebook & Image", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)


def build_viral_clipwise_tab(tab):
    ctk.CTkLabel(tab, text="Configure Viral Reel and Clipwise Generation", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

    with open("viralReelGenerator.gen") as f:
        viral_template = f.read()
    with open("clipwiseGenerator.gen") as f:
        clipwise_template = f.read()

    VIRAL_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]
    VIRAL_AUDIENCES = ["General", "Spiritual seekers", "Personal growth enthusiasts", "Ancient wisdom followers", "Entrepreneurs", "Creatives"]

    CLIPWISE_CONTENT_TYPES = ["General", "Spiritual / Mayan wisdom", "Ancient civilizations", "Personal transformation", "Documentary style"]
    CLIPWISE_CAMERA_MOVEMENTS = ["Slow push in", "Drone reveal", "Orbit shot", "Tracking shot", "Handheld documentary", "Cinematic zoom", "Time-lapse", "Hyperlapse"]
    CLIPWISE_LANGUAGES = ["Spanish", "English", "Japanese", "Chinese", "French", "German", "Portuguese"]

    params_frame = ctk.CTkFrame(tab, fg_color="transparent")
    params_frame.pack(fill="x", padx=10, pady=5)

    ctk.CTkLabel(params_frame, text="Audience", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=2)
    viral_audience = ctk.CTkComboBox(params_frame, values=VIRAL_AUDIENCES, width=180)
    viral_audience.set("Spiritual seekers")
    viral_audience.grid(row=1, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Language", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=2)
    viral_lang = ctk.CTkComboBox(params_frame, values=VIRAL_LANGUAGES, width=180)
    viral_lang.set("Spanish")
    viral_lang.grid(row=1, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Content Type", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, sticky="w", pady=(10, 2))
    clipwise_content = ctk.CTkComboBox(params_frame, values=CLIPWISE_CONTENT_TYPES, width=180)
    clipwise_content.set("Spiritual / Mayan wisdom")
    clipwise_content.grid(row=3, column=0, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Camera Movement", font=ctk.CTkFont(weight="bold")).grid(row=2, column=1, sticky="w", pady=(10, 2))
    clipwise_camera = ctk.CTkComboBox(params_frame, values=CLIPWISE_CAMERA_MOVEMENTS, width=180)
    clipwise_camera.set("Slow push in")
    clipwise_camera.grid(row=3, column=1, padx=(0, 10), pady=2)

    ctk.CTkLabel(params_frame, text="Clipwise Language", font=ctk.CTkFont(weight="bold")).grid(row=2, column=2, sticky="w", pady=(10, 2))
    clipwise_lang = ctk.CTkComboBox(params_frame, values=CLIPWISE_LANGUAGES, width=180)
    clipwise_lang.set("English")
    clipwise_lang.grid(row=3, column=2, pady=2)

    ctk.CTkLabel(tab, text="Results:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))

    result_textbox = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
    result_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 5))

    def load_ideas():
        try:
            with open("ideas.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                max_id = 0
                for idea in data:
                    if 'id' not in idea:
                        idea['id'] = max_id + 1
                    max_id = max(max_id, idea.get('id', 0))
                return data
            return []
        except:
            return []

    def save_ideas(updated_ideas):
        with open("ideas.json", "w", encoding="utf-8") as f:
            json.dump(updated_ideas, f, ensure_ascii=False, indent=4)

    def generate():
        ideas = load_ideas()
        if not ideas:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no ideas found in ideas.json")
            return

        model = model_dropdown.get()
        print(f"Selected model: {model}")
        if model not in avail_models:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", "Error: no models installed")
            return

        generate_btn.configure(state="disabled", text="Generating...")
        generate_btn.update()

        try:
            updated_count = 0
            for i, idea in enumerate(ideas):
                topic = idea.get('description', '')
                if not topic:
                    continue

                viral_prompt = viral_template.replace("[INSERT TOPIC]", topic)
                viral_prompt = viral_prompt.replace("[DESCRIBE AUDIENCE]", viral_audience.get())
                viral_prompt = viral_prompt.replace("[SPANISH OR ENGLISH]", viral_lang.get())
                viral_prompt = viral_prompt.replace("[LANGUAGE]", viral_lang.get())

                viral_resp = chat(model=model, messages=[{"role": "user", "content": viral_prompt}])
                viral_text = viral_resp["message"]["content"].strip()
                idea['viral'] = viral_text

                clipwise_prompt = clipwise_template.replace("[PASTE VIDEO SCRIPT HERE]", topic)
                clipwise_prompt = clipwise_prompt.replace("[LANGUAGE]", clipwise_lang.get())
                clipwise_prompt += f"\n\nAdditional specifications:\n- Content Type: {clipwise_content.get()}\n- Preferred Camera Movement: {clipwise_camera.get()}"

                clipwise_resp = chat(model=model, messages=[{"role": "user", "content": clipwise_prompt}])
                clipwise_text = clipwise_resp["message"]["content"].strip()
                idea['clipwise'] = clipwise_text

                updated_count += 1
                result_textbox.delete("0.0", "end")
                result_textbox.insert("0.0", f"Generated {i+1}/{len(ideas)}: {idea.get('name', 'N/A')}")
                result_textbox.update()

            save_ideas(ideas)

            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Completed! Updated {updated_count} ideas in ideas.json")
            print('\a', end='', flush=True)

        except Exception as e:
            result_textbox.delete("0.0", "end")
            result_textbox.insert("0.0", f"Error: {e}")
        finally:
            generate_btn.configure(state="normal", text="Generate Viral & Clipwise")

    btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    generate_btn = ctk.CTkButton(btn_frame, text="Generate Viral & Clipwise", command=generate, height=40, font=ctk.CTkFont(size=15, weight="bold"))
    generate_btn.pack(side="left", fill="x", expand=True)


def build_ideas_list_tab(tab):
    scroll_frame = ctk.CTkScrollableFrame(tab)
    scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh_list():
        for widget in scroll_frame.winfo_children():
            widget.destroy()
        
        ideas = load_existing_ideas()
        for idea in ideas:
            frame = ctk.CTkFrame(scroll_frame)
            frame.pack(fill="x", pady=5, padx=5)

            published = idea.get("published", False)
            status_color = "green" if published else "gray"
            status_text = "✓ Published" if published else "Not published"

            ctk.CTkLabel(frame, text=f"ID {idea.get('id', 'N/A')}: {idea.get('description', '')[:60]}...", 
                        font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))
            
            ctk.CTkLabel(frame, text=status_text, text_color=status_color, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=10)

            def copy_post(idea=idea):
                text = idea.get("post", "").strip()
                if text:
                    root.clipboard_clear()
                    root.clipboard_append(text)

            def copy_image(idea=idea):
                text = idea.get("image", "").strip()
                if text:
                    root.clipboard_clear()
                    root.clipboard_append(text)

            def toggle_published(idea=idea):
                idea["published"] = not idea.get("published", False)
                save_all_ideas(ideas)
                refresh_list()

            btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
            btn_frame.pack(anchor="e", padx=10, pady=(0, 10))

            ctk.CTkButton(btn_frame, text="Copy Post", width=90, command=copy_post).pack(side="left", padx=3)
            ctk.CTkButton(btn_frame, text="Copy Image", width=90, command=copy_image).pack(side="left", padx=3)
            
            btn_color = "green" if not published else "gray"
            ctk.CTkButton(btn_frame, text="Published", width=80, fg_color=btn_color, command=toggle_published).pack(side="left", padx=3)

    refresh_list()


def build_add_idea_tab(tab):
    ctk.CTkLabel(tab, text="Description", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(10, 2))
    desc_entry = ctk.CTkEntry(tab, font=ctk.CTkFont(size=13))
    desc_entry.pack(fill="x", padx=10, pady=(0, 10))

    ctk.CTkLabel(tab, text="Facebook Post", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5, 2))
    post_textbox = ctk.CTkTextbox(tab, height=150, font=ctk.CTkFont(size=12))
    post_textbox.pack(fill="x", padx=10, pady=(0, 10))

    ctk.CTkLabel(tab, text="Image Prompt", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5, 2))
    img_textbox = ctk.CTkTextbox(tab, height=200, font=ctk.CTkFont(size=12))
    img_textbox.pack(fill="x", padx=10, pady=(0, 10))

    def add_idea():
        desc = desc_entry.get().strip()
        post = post_textbox.get("0.0", "end-1c").strip()
        img = img_textbox.get("0.0", "end-1c").strip()
        
        if not desc or not post or not img:
            return
        
        ideas = load_existing_ideas()
        new_id = max([i.get("id", 0) for i in ideas], default=0) + 1
        new_idea = {
            "id": new_id,
            "description": desc,
            "post": post,
            "image": img,
            "published": False
        }
        ideas.append(new_idea)
        save_all_ideas(ideas)
        
        desc_entry.delete(0, "end")
        post_textbox.delete("0.0", "end")
        img_textbox.delete("0.0", "end")

    ctk.CTkButton(tab, text="Add Idea", command=add_idea, height=40, font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)


def load_existing_ideas():
    try:
        with open("ideas.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            max_id = 0
            for idea in data:
                if 'id' not in idea:
                    idea['id'] = max_id + 1
                max_id = max(max_id, idea.get('id', 0))
            return data
        return []
    except:
        return []

def save_all_ideas(updated_ideas):
    with open("ideas.json", "w", encoding="utf-8") as f:
        json.dump(updated_ideas, f, ensure_ascii=False, indent=4)


build_ideas_list_tab(tabview.add("Ideas List"))
build_add_idea_tab(tabview.add("Add Idea"))
build_ideas_tab(tabview.add("Generate Ideas"))
build_facebook_image_tab(tabview.add("Facebook and Image"))
build_viral_clipwise_tab(tabview.add("Viral and Clipwise"))

root.mainloop()