import tkinter as tk
from tkinter import messagebox, font
import json
import os
from datetime import datetime

DATA_FILE = "notes.json"


class SimpleMemoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("メモ帳")
        self.root.geometry("900x600")

        self.base_font = font.Font(family="游ゴシック", size=12)
        self.title_font = font.Font(family="游ゴシック", size=13, weight="bold")

        self.notes = []
        self.current_index = None

        # 背景のグラデーションキャンバス
        self.bg_canvas = tk.Canvas(root, width=900, height=600, highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)
        self.draw_gradient("#e3f6ff", "#74c2ff")  # 明るい→濃い水色

        # コンテンツをのせるフレーム（淡いブルー系）
        content = tk.Frame(self.bg_canvas, bg="#f6fbff", relief="flat")
        self.bg_canvas.create_window(0, 0, anchor="nw", window=content, width=900, height=600)

        # 左：メモ一覧
        self.listbox = tk.Listbox(content, width=35, font=self.base_font, bg="#f0fbff")
        self.listbox.grid(row=0, column=0, rowspan=4, sticky="ns", padx=10, pady=10)

        # 右側フレーム
        right = tk.Frame(content, bg="#f6fbff")
        right.grid(row=0, column=1, rowspan=4, sticky="nsew", padx=10, pady=10)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(1, weight=1)

        # タイトル
        tk.Label(right, text="タイトル", font=self.title_font, bg="#f6fbff").grid(row=0, column=0, sticky="w")
        self.title_entry = tk.Entry(right, font=self.base_font, bg="#f9fdff")
        self.title_entry.grid(row=0, column=1, sticky="we", padx=5, pady=5)

        # 本文
        tk.Label(right, text="本文", font=self.title_font, bg="#f6fbff").grid(row=1, column=0, sticky="nw")
        self.body_text = tk.Text(right, width=50, height=20, font=self.base_font, bg="#f9fdff")
        self.body_text.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

        # 文字数表示
        self.count_label = tk.Label(right, text="文字数：0字", font=self.base_font, bg="#f6fbff", anchor="e")
        self.count_label.grid(row=2, column=1, sticky="e", padx=5, pady=(0, 5))

        # ボタン
        btn_frame = tk.Frame(right, bg="#f6fbff")
        btn_frame.grid(row=3, column=1, sticky="e", padx=5, pady=5)

        self.save_button = tk.Button(btn_frame, text="💾 保存", font=self.base_font, command=self.save_note,
                                     bg="#aee3ff", activebackground="#9dd9ff")
        self.save_button.pack(side="left", padx=3)

        self.delete_button = tk.Button(btn_frame, text="🗑 削除", font=self.base_font, command=self.delete_note,
                                       bg="#ffbcbc", activebackground="#ff9d9d")
        self.delete_button.pack(side="left", padx=3)

        self.new_button = tk.Button(btn_frame, text="＋ 新規", font=self.base_font, command=self.clear_form,
                                    bg="#b9f3c2", activebackground="#a2e8ae")
        self.new_button.pack(side="left", padx=3)

        # 本文変更イベント
        self.body_text.bind("<<Modified>>", self.on_body_modified)

        # データ読込
        self.load_notes()
        self.listbox.bind("<<ListboxSelect>>", self.show_selected_note)

    # グラデーション描画
    def draw_gradient(self, start_color, end_color):
        start_rgb = self.root.winfo_rgb(start_color)
        end_rgb = self.root.winfo_rgb(end_color)
        r_ratio = (end_rgb[0] - start_rgb[0]) / 600
        g_ratio = (end_rgb[1] - start_rgb[1]) / 600
        b_ratio = (end_rgb[2] - start_rgb[2]) / 600
        for i in range(600):
            nr = int(start_rgb[0] + (r_ratio * i))
            ng = int(start_rgb[1] + (g_ratio * i))
            nb = int(start_rgb[2] + (b_ratio * i))
            color = f"#{nr//256:02x}{ng//256:02x}{nb//256:02x}"
            self.bg_canvas.create_line(0, i, 900, i, fill=color)

    def on_body_modified(self, event):
        self.body_text.edit_modified(False)
        text = self.body_text.get("1.0", tk.END).rstrip("\n")
        self.count_label.config(text=f"文字数：{len(text)}字")

    def load_notes(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.notes = json.load(f)
            except Exception:
                self.notes = []
        else:
            self.notes = []
        self.refresh_listbox()

    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        for note in self.notes:
            t = note.get("title", "無題")
            d = note.get("updated_at", note.get("created_at", ""))
            self.listbox.insert(tk.END, f"{t} ({d})")

    def save_to_file(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)

    def save_note(self):
        title = self.title_entry.get().strip()
        body = self.body_text.get("1.0", tk.END).rstrip("\n")
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        if not title and not body:
            messagebox.showwarning("注意", "タイトルか本文を入力してください。")
            return
        if self.current_index is not None and 0 <= self.current_index < len(self.notes):
            self.notes[self.current_index].update({
                "title": title or "無題",
                "body": body,
                "updated_at": now
            })
        else:
            self.notes.append({
                "title": title or "無題",
                "body": body,
                "created_at": now,
                "updated_at": now
            })
            self.current_index = len(self.notes) - 1
        self.save_to_file()
        self.refresh_listbox()

    def delete_note(self):
        if self.current_index is None:
            messagebox.showwarning("注意", "削除するメモを選択してください。")
            return
        if messagebox.askyesno("確認", "このメモを削除しますか？"):
            del self.notes[self.current_index]
            self.save_to_file()
            self.refresh_listbox()
            self.clear_form()

    def clear_form(self):
        self.current_index = None
        self.title_entry.delete(0, tk.END)
        self.body_text.delete("1.0", tk.END)
        self.listbox.selection_clear(0, tk.END)
        self.count_label.config(text="文字数：0字")

    def show_selected_note(self, event):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self.current_index = idx
        n = self.notes[idx]
        self.title_entry.delete(0, tk.END)
        self.body_text.delete("1.0", tk.END)
        self.title_entry.insert(0, n.get("title", ""))
        self.body_text.insert("1.0", n.get("body", ""))
        self.on_body_modified(None)


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleMemoApp(root)
    root.mainloop()
