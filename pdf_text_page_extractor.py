from __future__ import annotations

import re
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from pypdf import PdfReader, PdfWriter


def normalise(value: str) -> str:
    return " ".join(value.split())


def find_matching_pages(reader: PdfReader, query: str, whole_word: bool) -> list[int]:
    needle = normalise(query)
    if not needle:
        return []
    matches = []
    for index, page in enumerate(reader.pages):
        text = normalise(page.extract_text() or "")
        if whole_word:
            found = re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", text, flags=re.IGNORECASE) is not None
        else:
            found = needle.casefold() in text.casefold()
        if found:
            matches.append(index)
    return matches


class ExtractorApp:
    def __init__(self, source: Path) -> None:
        self.source = source
        self.reader: PdfReader | None = None
        self.matches: list[int] = []
        self.root = tk.Tk()
        self.root.title("Extract PDF Pages by Text")
        self.root.resizable(False, False)
        self.query = tk.StringVar()
        self.whole_word = tk.BooleanVar(value=False)

        ttk.Label(self.root, text=f"PDF: {source.name}").grid(row=0, column=0, columnspan=3, padx=12, pady=(12, 6), sticky="w")
        ttk.Label(self.root, text="Word or phrase:").grid(row=1, column=0, padx=(12, 6), pady=6, sticky="w")
        entry = ttk.Entry(self.root, textvariable=self.query, width=52)
        entry.grid(row=1, column=1, padx=6, pady=6, sticky="ew")
        entry.focus()
        ttk.Button(self.root, text="Find pages", command=self.search).grid(row=1, column=2, padx=(6, 12), pady=6)
        ttk.Checkbutton(self.root, text="Match whole words only", variable=self.whole_word).grid(row=2, column=1, padx=6, pady=(0, 6), sticky="w")
        ttk.Label(self.root, text="Matching pages:").grid(row=3, column=0, padx=(12, 6), pady=(6, 0), sticky="nw")
        self.pages = tk.Listbox(self.root, selectmode=tk.EXTENDED, width=58, height=12)
        self.pages.grid(row=3, column=1, columnspan=2, padx=(6, 12), pady=(6, 0), sticky="ew")
        ttk.Button(self.root, text="Create PDF from selected pages", command=self.extract).grid(row=4, column=1, columnspan=2, padx=6, pady=12, sticky="e")
        self.root.bind("<Return>", lambda _: self.search())

    def search(self) -> None:
        query = self.query.get().strip()
        if not query:
            messagebox.showwarning("Extract PDF Pages", "Enter a word or phrase to search for.", parent=self.root)
            return
        try:
            self.reader = PdfReader(str(self.source))
            self.matches = find_matching_pages(self.reader, query, self.whole_word.get())
        except Exception as exc:
            messagebox.showerror("Extract PDF Pages - Error", str(exc), parent=self.root)
            return
        self.pages.delete(0, tk.END)
        for page_number in self.matches:
            self.pages.insert(tk.END, f"Page {page_number + 1}")
        if self.matches:
            self.pages.selection_set(0, tk.END)
        else:
            messagebox.showinfo("Extract PDF Pages", "No matching pages were found. If this is a scanned PDF, it may need OCR first.", parent=self.root)

    def extract(self) -> None:
        selected = self.pages.curselection()
        if self.reader is None or not selected:
            messagebox.showwarning("Extract PDF Pages", "Search first, then select at least one page.", parent=self.root)
            return
        default_name = f"{self.source.stem}_matching-pages.pdf"
        destination = filedialog.asksaveasfilename(parent=self.root, title="Save extracted pages", initialdir=str(self.source.parent), initialfile=default_name, defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if not destination:
            return
        try:
            writer = PdfWriter()
            for list_index in selected:
                writer.add_page(self.reader.pages[self.matches[list_index]])
            with open(destination, "wb") as output:
                writer.write(output)
            messagebox.showinfo("Extract PDF Pages", f"Created PDF with {len(selected)} page(s):\n{destination}", parent=self.root)
        except Exception as exc:
            messagebox.showerror("Extract PDF Pages - Error", str(exc), parent=self.root)

    def run(self) -> None:
        self.root.mainloop()


def main() -> int:
    if len(sys.argv) != 2:
        root = tk.Tk(); root.withdraw(); messagebox.showerror("Extract PDF Pages", "No PDF file was selected.", parent=root); root.destroy(); return 1
    source = Path(sys.argv[1]).resolve()
    if not source.is_file():
        root = tk.Tk(); root.withdraw(); messagebox.showerror("Extract PDF Pages", f"File not found:\n{source}", parent=root); root.destroy(); return 1
    ExtractorApp(source).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
