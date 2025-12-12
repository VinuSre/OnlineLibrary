import tkinter as tk
from tkinter import messagebox, ttk
import requests

BASE_URL = "http://127.0.0.1:5000"

class LibraryApp:
    def __init__(self, root):
        self.root = root
        root.title("Online Library")

        # Top controls
        top = tk.Frame(root)
        top.pack(fill="x", padx=5, pady=5)

        tk.Button(top, text="Show all", command=self.load_all).pack(side="left")

        tk.Label(top, text="Category:").pack(side="left", padx=5)
        self.cat_var = tk.StringVar(value="All")
        self.cat_box = ttk.Combobox(
            top, textvariable=self.cat_var, values=["All", "Book", "Film", "Magazine"], width=10
        )
        self.cat_box.pack(side="left")
        tk.Button(top, text="Filter", command=self.filter_category).pack(side="left", padx=5)

        tk.Label(top, text="Search name:").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        tk.Entry(top, textvariable=self.search_var, width=20).pack(side="left")
        tk.Button(top, text="Search", command=self.search_name).pack(side="left", padx=5)

        # Listbox
        mid = tk.Frame(root)
        mid.pack(fill="both", expand=True, padx=5, pady=5)

        self.listbox = tk.Listbox(mid)
        self.listbox.pack(side="left", fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.show_details)

        scrollbar = tk.Scrollbar(mid, command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        # Details
        details = tk.Frame(root)
        details.pack(fill="x", padx=5, pady=5)

        self.detail_var = tk.StringVar(value="Select an item to see details")
        tk.Label(details, textvariable=self.detail_var, justify="left").pack(anchor="w")

        # Bottom buttons
        bottom = tk.Frame(root)
        bottom.pack(fill="x", padx=5, pady=5)

        tk.Button(bottom, text="Add media", command=self.add_media_dialog).pack(side="left")
        tk.Button(bottom, text="Delete selected", command=self.delete_selected).pack(side="left", padx=5)

        self.items = []  # list of dicts from backend
        self.load_all()

    def load_all(self):
        try:
            r = requests.get(f"{BASE_URL}/media")
            r.raise_for_status()
            self.items = r.json()
            self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load media:\n{e}")

    def filter_category(self):
        cat = self.cat_var.get()
        params = {} if cat == "All" else {"category": cat}
        try:
            r = requests.get(f"{BASE_URL}/media", params=params)
            r.raise_for_status()
            self.items = r.json()
            self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Could not filter:\n{e}")

    def search_name(self):
        name = self.search_var.get().strip()
        if not name:
            messagebox.showinfo("Info", "Enter a name to search.")
            return
        try:
            r = requests.get(f"{BASE_URL}/media/search", params={"name": name})
            if r.status_code == 404:
                messagebox.showinfo("Not found", "No media with that name.")
                return
            r.raise_for_status()
            item = r.json()
            self.items = [item]
            self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Search failed:\n{e}")

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for item in self.items:
            self.listbox.insert(tk.END, f'{item["id"]}: {item["name"]} ({item["category"]})')
        self.detail_var.set("Select an item to see details")

    def show_details(self, event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        item = self.items[idx]
        text = (
            f'ID: {item["id"]}\n'
            f'Name: {item["name"]}\n'
            f'Author: {item["author"]}\n'
            f'Publication date: {item["publication_date"]}\n'
            f'Category: {item["category"]}'
        )
        self.detail_var.set(text)

    def add_media_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Add media")

        entries = {}
        for i, label in enumerate(["Name", "Author", "Publication date"]):
            tk.Label(win, text=label + ":").grid(row=i, column=0, sticky="e", padx=5, pady=2)
            var = tk.StringVar()
            tk.Entry(win, textvariable=var).grid(row=i, column=1, padx=5, pady=2)

            # FIX: create correct JSON keys like publication_date
            key = label.lower().replace(" ", "_")
            entries[key] = var

        tk.Label(win, text="Category:").grid(row=3, column=0, sticky="e", padx=5, pady=2)
        cat_var = tk.StringVar(value="Book")
        cat_box = ttk.Combobox(win, textvariable=cat_var, values=["Book", "Film", "Magazine"])
        cat_box.grid(row=3, column=1, padx=5, pady=2)

        def submit():
            data = {
                "name": entries["name"].get().strip(),
                "author": entries["author"].get().strip(),
                "publication_date": entries["publication_date"].get().strip(),
                "category": cat_var.get(),
            }
            if not all(data.values()):
                messagebox.showinfo("Info", "All fields are required.")
                return
            try:
                r = requests.post(f"{BASE_URL}/media", json=data)
                r.raise_for_status()
                self.load_all()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not add media:\n{e}")

        tk.Button(win, text="Save", command=submit).grid(row=4, column=0, columnspan=2, pady=5)

    def delete_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Info", "Select an item to delete.")
            return
        idx = sel[0]
        item = self.items[idx]
        if not messagebox.askyesno("Confirm", f'Delete "{item["name"]}"?'):
            return
        try:
            r = requests.delete(f'{BASE_URL}/media/{item["id"]}')
            r.raise_for_status()
            self.load_all()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
