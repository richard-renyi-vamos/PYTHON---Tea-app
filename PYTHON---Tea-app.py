import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import time
import threading
import datetime
import random

# --- Tea Database (Health & Nature Focused) ---
TEA_DATABASE = {
    "Sencha (Green)": {
        "type": "Green",
        "temp_c": 70,
        "temp_f": 158,
        "time_min": 1,
        "time_sec": 0,
        "desc": "A classic Japanese green tea with a grassy, fresh flavor reminding one of spring meadows.",
        "health": "High in catechins and antioxidants. Great for focus and metabolism."
    },
    "Matcha (Green)": {
        "type": "Green",
        "temp_c": 80,
        "temp_f": 175,
        "time_min": 0,
        "time_sec": 0, # Whisking doesn't strictly have a steep time, but we set a pause
        "desc": "Finely ground powder of specially grown and processed green tea leaves.",
        "health": "Contains L-theanine for calm focus. You consume the whole leaf, maximizing nutrient intake."
    },
    "Earl Grey (Black)": {
        "type": "Black",
        "temp_c": 98,
        "temp_f": 208,
        "time_min": 3,
        "time_sec": 30,
        "desc": "Black tea flavored with oil of bergamot. Citrusy and floral.",
        "health": "Good for heart health and digestion. The bergamot aroma is known to calm the mind."
    },
    "Darjeeling (Black)": {
        "type": "Black",
        "temp_c": 90,
        "temp_f": 194,
        "time_min": 3,
        "time_sec": 0,
        "desc": "Often called the 'Champagne of Teas'. Floral, fruity, and complex.",
        "health": "Rich in gut-healthy compounds. Contains moderate caffeine for gentle energy."
    },
    "Silver Needle (White)": {
        "type": "White",
        "temp_c": 75,
        "temp_f": 167,
        "time_min": 4,
        "time_sec": 0,
        "desc": "The most prized white tea. Delicate, sweet, and subtle like morning dew.",
        "health": "Least processed tea, retaining high levels of antioxidants for skin health."
    },
    "Tie Guan Yin (Oolong)": {
        "type": "Oolong",
        "temp_c": 85,
        "temp_f": 185,
        "time_min": 2,
        "time_sec": 30,
        "desc": "Iron Goddess of Mercy. Floral aroma with a creamy texture.",
        "health": "Known to boost metabolism and improve skin vitality."
    },
    "Peppermint (Herbal)": {
        "type": "Herbal",
        "temp_c": 100,
        "temp_f": 212,
        "time_min": 5,
        "time_sec": 0,
        "desc": "Refreshing and cool. A purely natural caffeine-free infusion.",
        "health": "Excellent for digestion and soothing headaches. Naturally vegan and calming."
    },
    "Chamomile (Herbal)": {
        "type": "Herbal",
        "temp_c": 100,
        "temp_f": 212,
        "time_min": 5,
        "time_sec": 0,
        "desc": "Daisy-like flowers making a golden, apple-scented brew.",
        "health": "Renowned for sleep aid, reducing inflammation, and relaxation."
    }
}

class TeaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Richard's Tea Companion")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TFrame", background="#f0f5f0")
        self.style.configure("TLabel", background="#f0f5f0", font=("Helvetica", 11))
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), background="#8fbc8f", foreground="white")
        self.style.map("TButton", background=[("active", "#6b8e6b")])
        self.style.configure("Header.TLabel", font=("Helvetica", 16, "bold"), foreground="#2e8b57")

        self.root.configure(bg="#f0f5f0")

        # Variables
        self.selected_tea = tk.StringVar()
        self.timer_running = False
        self.remaining_time = 0
        
        # Layout
        self.create_tabs()

    def create_tabs(self):
        tab_control = ttk.Notebook(self.root)
        
        self.tab_brew = ttk.Frame(tab_control)
        self.tab_guide = ttk.Frame(tab_control)
        self.tab_journal = ttk.Frame(tab_control)
        
        tab_control.add(self.tab_brew, text='Brew Timer')
        tab_control.add(self.tab_guide, text='Tea Encyclopedia')
        tab_control.add(self.tab_journal, text='My Journal')
        
        tab_control.pack(expand=1, fill="both")
        
        self.setup_brew_tab()
        self.setup_guide_tab()
        self.setup_journal_tab()

    # ---------------- BREW TAB ----------------
    def setup_brew_tab(self):
        # Header
        header = ttk.Label(self.tab_brew, text="It's Tea Time", style="Header.TLabel")
        header.pack(pady=20)

        # Dropdown
        frame_select = ttk.Frame(self.tab_brew)
        frame_select.pack(pady=10)
        
        ttk.Label(frame_select, text="Select your tea:").pack(side="left", padx=5)
        
        tea_names = list(TEA_DATABASE.keys())
        self.tea_combo = ttk.Combobox(frame_select, textvariable=self.selected_tea, values=tea_names, state="readonly", width=30)
        self.tea_combo.pack(side="left", padx=5)
        self.tea_combo.bind("<<ComboboxSelected>>", self.update_brew_info)
        self.tea_combo.current(0)

        # Info Display
        self.info_frame = ttk.LabelFrame(self.tab_brew, text="Brewing Instructions", padding=15)
        self.info_frame.pack(pady=15, padx=20, fill="x")
        
        self.lbl_temp = ttk.Label(self.info_frame, text="Temp: --")
        self.lbl_temp.pack(anchor="w")
        
        self.lbl_time = ttk.Label(self.info_frame, text="Time: --")
        self.lbl_time.pack(anchor="w")
        
        self.lbl_note = ttk.Label(self.info_frame, text="", wraplength=500, font=("Helvetica", 10, "italic"))
        self.lbl_note.pack(pady=(10, 0), anchor="w")

        # Timer Display
        self.lbl_timer = ttk.Label(self.tab_brew, text="00:00", font=("Courier", 36, "bold"), foreground="#2e8b57")
        self.lbl_timer.pack(pady=20)
        
        # Buttons
        btn_frame = ttk.Frame(self.tab_brew)
        btn_frame.pack(pady=10)
        
        self.btn_start = ttk.Button(btn_frame, text="Start Timer", command=self.start_timer)
        self.btn_start.pack(side="left", padx=10)
        
        self.btn_reset = ttk.Button(btn_frame, text="Reset", command=self.reset_timer)
        self.btn_reset.pack(side="left", padx=10)

        # Initialize info
        self.update_brew_info(None)

    def update_brew_info(self, event):
        name = self.selected_tea.get()
        data = TEA_DATABASE[name]
        
        self.lbl_temp.config(text=f"Temperature: {data['temp_c']}°C / {data['temp_f']}°F")
        self.lbl_time.config(text=f"Steep Time: {data['time_min']} min {data['time_sec']} sec")
        self.lbl_note.config(text=f"Note: {data['desc']}")
        
        # Set timer logic (don't start, just prep)
        if not self.timer_running:
            total_seconds = (data['time_min'] * 60) + data['time_sec']
            self.remaining_time = total_seconds
            self.update_timer_display(total_seconds)

    def update_timer_display(self, seconds):
        mins, secs = divmod(seconds, 60)
        self.lbl_timer.config(text=f"{mins:02d}:{secs:02d}")

    def start_timer(self):
        if not self.timer_running and self.remaining_time > 0:
            self.timer_running = True
            self.btn_start.config(state="disabled")
            self.tea_combo.config(state="disabled")
            
            # Start thread to avoid freezing GUI
            t = threading.Thread(target=self.countdown)
            t.daemon = True
            t.start()

    def countdown(self):
        while self.remaining_time > 0 and self.timer_running:
            time.sleep(1)
            self.remaining_time -= 1
            self.update_timer_display(self.remaining_time)
        
        if self.remaining_time <= 0 and self.timer_running:
            self.timer_finished()

    def timer_finished(self):
        self.timer_running = False
        messagebox.showinfo("Tea is Ready!", f"Your {self.selected_tea.get()} is ready to enjoy.")
        self.reset_gui_state()

    def reset_timer(self):
        self.timer_running = False
        self.reset_gui_state()
        self.update_brew_info(None)

    def reset_gui_state(self):
        self.btn_start.config(state="normal")
        self.tea_combo.config(state="readonly")

    # ---------------- GUIDE TAB ----------------
    def setup_guide_tab(self):
        # Listbox of teas
        frame_list = ttk.Frame(self.tab_guide, padding=10)
        frame_list.pack(side="left", fill="y")
        
        self.guide_list = tk.Listbox(frame_list, width=20, font=("Helvetica", 11))
        self.guide_list.pack(fill="y", expand=True)
        for tea in TEA_DATABASE.keys():
            self.guide_list.insert("end", tea)
            
        self.guide_list.bind("<<ListboxSelect>>", self.show_tea_details)
        
        # Details Area
        frame_detail = ttk.Frame(self.tab_guide, padding=20)
        frame_detail.pack(side="right", fill="both", expand=True)
        
        self.detail_title = ttk.Label(frame_detail, text="Select a Tea", style="Header.TLabel")
        self.detail_title.pack(anchor="nw", pady=(0, 10))
        
        self.detail_text = tk.Text(frame_detail, wrap="word", width=30, height=15, bg="#f0f5f0", bd=0, font=("Helvetica", 11))
        self.detail_text.pack(fill="both", expand=True)
        self.detail_text.config(state="disabled")

    def show_tea_details(self, event):
        selection = self.guide_list.curselection()
        if not selection:
            return
        
        tea_name = self.guide_list.get(selection[0])
        data = TEA_DATABASE[tea_name]
        
        content = (
            f"Type: {data['type']}\n\n"
            f"Description:\n{data['desc']}\n\n"
            f"Health & Nature Benefits:\n{data['health']}\n\n"
            f"Ideal Water Temp: {data['temp_c']}°C ({data['temp_f']}°F)"
        )
        
        self.detail_title.config(text=tea_name)
        self.detail_text.config(state="normal")
        self.detail_text.delete(1.0, "end")
        self.detail_text.insert("end", content)
        self.detail_text.config(state="disabled")

    # ---------------- JOURNAL TAB ----------------
    def setup_journal_tab(self):
        frame = ttk.Frame(self.tab_journal, padding=20)
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Tea Journal", style="Header.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Log your thoughts, the flavor, or how you felt.", font=("Helvetica", 10)).pack(anchor="w", pady=(0, 10))
        
        self.journal_entry = scrolledtext.ScrolledText(frame, width=50, height=15, font=("Helvetica", 11))
        self.journal_entry.pack(fill="both", expand=True, pady=10)
        
        btn_save = ttk.Button(frame, text="Save Entry to File", command=self.save_journal)
        btn_save.pack(anchor="e")

    def save_journal(self):
        text = self.journal_entry.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("Empty", "Please write something before saving.")
            return
            
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = f"\n--- Entry: {timestamp} ---\n{text}\n"
        
        try:
            with open("tea_journal.txt", "a") as f:
                f.write(entry)
            messagebox.showinfo("Saved", "Journal entry saved to tea_journal.txt")
            self.journal_entry.delete("1.0", "end")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TeaApp(root)
    root.mainloop()

