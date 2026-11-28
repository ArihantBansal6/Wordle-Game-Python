import tkinter as tk
from tkinter import simpledialog, messagebox
import random
import requests
import threading
import json
import os



STATS_FILE = "wordle_stats.json"
ALL_WORDS = {4: {}, 5: {}, 6: {}}
DIFFICULTIES = ["easy", "medium", "hard", "extreme"]


def load_all_data():
    fallbacks = ["apple", "grape", "beach", "cloud", "flame", "stone", "water"]
    for length in [4, 5, 6]:
        for diff in DIFFICULTIES:
            try:
                filename = f"{diff}_{length}.txt"
                if os.path.exists(filename):
                    with open(filename, "r") as file:
                        words = [w.strip().lower() for w in file.readlines() if len(w.strip()) == length]
                        ALL_WORDS[length][diff] = words
                
                if diff not in ALL_WORDS[length] or not ALL_WORDS[length][diff]:
                    gen_file = f"{length}.txt"
                    if os.path.exists(gen_file):
                        with open(gen_file, "r") as file:
                            ALL_WORDS[length][diff] = [w.strip().lower() for w in file.readlines() if len(w.strip()) == length]
                
                if diff not in ALL_WORDS[length] or not ALL_WORDS[length][diff]:
                    ALL_WORDS[length][diff] = [w for w in fallbacks if len(w) == length] or ["words"]
            except:
                ALL_WORDS[length][diff] = ["error"]

def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r") as f: return json.load(f)
        except: pass
    return {"wins": 0, "losses": 0, "streak": 0}

def save_stats(won):
    stats = load_stats()
    if won:
        stats["wins"] += 1
        stats["streak"] += 1
    else:
        stats["losses"] += 1
        stats["streak"] = 0
    with open(STATS_FILE, "w") as f: json.dump(stats, f)

load_all_data()

# ---------------- ROOT SETUP ----------------
root = tk.Tk()
root.title("Wordle Ultra-Pro")
root.geometry("550x850")
root.configure(bg="#121213")

current_frame = None

def is_real_word(word, length):
    for d in DIFFICULTIES:
        if word in ALL_WORDS[length][d]: return True
    
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    try:
        res = requests.get(url, timeout=2.5)
        return res.status_code == 200
    except: return False

def clear_screen():
    global current_frame
    if current_frame: current_frame.destroy()

def start_screen():
    clear_screen()
    global current_frame
    current_frame = tk.Frame(root, bg="#121213")
    current_frame.pack(expand=True, fill="both")

    stats = load_stats()
    tk.Label(current_frame, text="WORDLE X", font=("Helvetica", 42, "bold"), bg="#121213", fg="#ffffff").pack(pady=(50, 10))
    tk.Label(current_frame, text=f"Streak: {stats['streak']} | Wins: {stats['wins']}", 
             font=("Helvetica", 12), bg="#121213", fg="#818384").pack(pady=5)

    tk.Button(current_frame, text="SINGLE PLAYER", command=select_length_screen, width=20, height=2,
              bg="#538d4e", fg="white", font=("Helvetica", 12, "bold"), relief="flat").pack(pady=10)
    
    tk.Button(current_frame, text="TWO PLAYER (CUSTOM)", command=two_player_setup, width=20, height=2,
              bg="#3a3a3c", fg="white", font=("Helvetica", 12, "bold"), relief="flat").pack(pady=10)

# Select Number of Letters
def select_length_screen():
    clear_screen()
    global current_frame
    current_frame = tk.Frame(root, bg="#121213")
    current_frame.pack(expand=True)

    tk.Label(current_frame, text="SELECT WORD LENGTH", font=("Helvetica", 18, "bold"), bg="#121213", fg="#ffffff").pack(pady=20)
    
    for length in [4, 5, 6]:
        tk.Button(current_frame, text=f"{length} LETTERS", command=lambda l=length: select_difficulty_screen(l),
                  width=15, bg="#3a3a3c", fg="white", font=("Helvetica", 12, "bold"), relief="flat").pack(pady=8)
    
    tk.Button(current_frame, text="BACK", command=start_screen, bg="#121213", fg="#818384", relief="flat").pack(pady=20)

# Select Difficulty
def select_difficulty_screen(length):
    clear_screen()
    global current_frame
    current_frame = tk.Frame(root, bg="#121213")
    current_frame.pack(expand=True)

    tk.Label(current_frame, text=f"SELECT DIFFICULTY ({length} Letters)", font=("Helvetica", 18, "bold"), bg="#121213", fg="#ffffff").pack(pady=20)
    
    colors = {"easy": "#2ecc71", "medium": "#f1c40f", "hard": "#e67e22", "extreme": "#e74c3c"}
    for diff in DIFFICULTIES:
        tk.Button(current_frame, text=diff.upper(), command=lambda l=length, d=diff: game_screen(l, d),
                  width=15, bg=colors[diff], fg="white", font=("Helvetica", 12, "bold"), relief="flat").pack(pady=8)

    tk.Button(current_frame, text="BACK", command=select_length_screen, bg="#121213", fg="#818384", relief="flat").pack(pady=20)

def two_player_setup():
    word = simpledialog.askstring("Player 1", "Enter secret word (4-6 letters):", show='*')
    if word:
        word = word.strip().lower()
        if 4 <= len(word) <= 6:
            game_screen(len(word), "custom", custom_word=word)
        else:
            messagebox.showwarning("Invalid", "Word must be 4-6 letters!")

# ---------------- CORE GAME ----------------
def game_screen(word_len, difficulty, custom_word=None):
    clear_screen()
    global current_frame
    current_frame = tk.Frame(root, bg="#121213")
    current_frame.pack(expand=True, fill="both")

    ATTEMPTS = 6
    if custom_word:
        target = custom_word
    else:
        target = random.choice(ALL_WORDS[word_len][difficulty])
    
    row_idx = [0]
    key_btns = {}
    
    info = tk.Label(current_frame, text=f"{difficulty.upper()} MODE - {word_len} LETTERS", font=("Helvetica", 10, "bold"), bg="#121213", fg="#818384")
    info.pack(pady=10)

    grid_frame = tk.Frame(current_frame, bg="#121213")
    grid_frame.pack(pady=10)

    cells = []
    for i in range(ATTEMPTS):
        r = []
        for j in range(word_len):
            lbl = tk.Label(grid_frame, text="", width=3, height=1, font=("Helvetica", 24, "bold"),
                           bg="#121213", fg="white", highlightthickness=2, highlightbackground="#3a3a3c", relief="flat")
            lbl.grid(row=i, column=j, padx=3, pady=3)
            r.append(lbl)
        cells.append(r)

    entry = tk.Entry(current_frame, width=0, borderwidth=0, highlightthickness=0, bg="#121213", fg="#121213", insertbackground="#121213")
    entry.pack()
    entry.focus_set()

    def on_key_release(event):
        guess = entry.get()[:word_len]
        curr_row = row_idx[0]
        if curr_row < ATTEMPTS:
            for i in range(word_len):
                char = guess[i].upper() if i < len(guess) else ""
                cells[curr_row][i].config(text=char, highlightbackground="#565758" if char else "#3a3a3c")

    entry.bind("<KeyRelease>", on_key_release)

    # Keyboard
    kb_frame = tk.Frame(current_frame, bg="#121213")
    kb_frame.pack(pady=20)
    for line in ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]:
        f = tk.Frame(kb_frame, bg="#121213")
        f.pack()
        for char in line:
            b = tk.Button(f, text=char, width=3, height=2, bg="#818384", fg="white", font=("Helvetica", 10, "bold"),
                          relief="flat", command=lambda c=char: [entry.insert(tk.END, c.lower()), on_key_release(None)])
            b.pack(side=tk.LEFT, padx=2, pady=2)
            key_btns[char.lower()] = b

    def animate_reveal(row, guess, colors):
        for i in range(word_len):
            def paint(idx=i):
                cells[row][idx].config(bg=colors[idx], highlightbackground=colors[idx], text=guess[idx].upper())
                char = guess[idx].lower()
                if key_btns[char].cget("bg") != "#538d4e":
                    key_btns[char].config(bg=colors[idx])
            root.after(i * 200, paint)

    def process_guess(guess):
        r = row_idx[0]
        t_list = list(target)
        res_colors = ["#3a3a3c"] * word_len

        for i in range(word_len):
            if guess[i] == target[i]:
                res_colors[i] = "#538d4e"
                t_list[i] = None

        for i in range(word_len):
            if res_colors[i] != "#538d4e" and guess[i] in t_list:
                res_colors[i] = "#b59f3b"
                t_list[t_list.index(guess[i])] = None

        animate_reveal(r, guess, res_colors)

        if guess == target:
            if not custom_word: save_stats(True)
            root.after(1200, lambda: winner_screen("BRILLIANT!"))
        elif r == ATTEMPTS - 1:
            if not custom_word: save_stats(False)
            root.after(1200, lambda: winner_screen(f"WORD WAS: {target.upper()}"))
        
        row_idx[0] += 1
        entry.delete(0, tk.END)

    def run_check(event=None):
        guess = entry.get().lower().strip()[:word_len]
        if len(guess) != word_len: return
        
        def thread_task():
            valid = True if custom_word else is_real_word(guess, word_len)
            if valid:
                root.after(0, lambda: process_guess(guess))
            else:
                root.after(0, lambda: messagebox.showinfo("Wordle", "Not a valid word!"))

        threading.Thread(target=thread_task, daemon=True).start()

    root.bind('<Return>', run_check)

def winner_screen(msg):
    clear_screen()
    root.unbind('<Return>')
    global current_frame
    current_frame = tk.Frame(root, bg="#121213")
    current_frame.pack(expand=True)
    tk.Label(current_frame, text=msg, font=("Helvetica", 24, "bold"), bg="#121213", fg="white").pack(pady=40)
    tk.Button(current_frame, text="MAIN MENU", command=start_screen, bg="#538d4e", fg="white", font=("Helvetica", 12, "bold"), relief="flat", width=15, height=2).pack()

# ---------------- START ----------------
start_screen()
root.mainloop()