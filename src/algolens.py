"""AlgoLens - compare Brute-Force and KMP string search across multiple text files."""

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

HELP_TEXT = """AlgoLens - User Guide

1. Getting Started:
   - Launch the application
   - Click "Select Files" to choose text files for searching
   - You can select multiple files at once

2. Search Options:
   - Enter your search term in the "Search Term" field
   - Whole Word option:
     - When unchecked: Finds partial matches (e.g., "pak" finds "pakistan")
     - When checked: Only finds exact word matches

   - Case Sensitive option:
     - When unchecked: Ignores case ("bilal" finds "Bilal", "BILAL")
     - When checked: Matches exact case only

3. Performing a Search:
   - After entering your search term and setting options
   - Click the "Search" button
   - Results will appear in the table below showing:
     - File name
     - Row number
     - Column number
     - The complete line containing the match

4. Understanding Results:
   - The application uses two search algorithms:
     - Brute Force
     - KMP (Knuth-Morris-Pratt)
   - Performance times for both algorithms are displayed
   - Results can be scrolled if many matches are found

5. Error Handling:
   - The application will show error messages if:
     - No search term is entered
     - No files are selected
     - Files cannot be read
     - Invalid file formats are selected

6. Tips:
   - You can select multiple files at once
   - Use case sensitivity for more precise searches
   - Compare algorithm performance times for different searches
   - Clear previous results by performing a new search"""


class HelpWindow:
    def __init__(self, parent):
        self.help_window = tk.Toplevel(parent)
        self.help_window.title("User Guide")
        self.help_window.geometry("600x400")

        frame = ttk.Frame(self.help_window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")

        text = tk.Text(frame, wrap=tk.WORD, yscrollcommand=scrollbar.set)
        text.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=text.yview)

        text.insert("1.0", HELP_TEXT)
        text.config(state="disabled")


class WordSearchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AlgoLens")
        self.root.geometry("800x600")

        self.whole_word_var = tk.BooleanVar()
        self.case_sensitive_var = tk.BooleanVar()
        self.files = []

        self.create_gui()

    def create_gui(self):
        search_frame = ttk.LabelFrame(self.root, text="Search Options", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Search Term:").pack(side="left")
        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.pack(side="left", padx=5)

        ttk.Checkbutton(search_frame, text="Whole Word", variable=self.whole_word_var).pack(side="left", padx=5)
        ttk.Checkbutton(search_frame, text="Case Sensitive", variable=self.case_sensitive_var).pack(side="left", padx=5)

        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(button_frame, text="Select Files", command=self.select_files).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Search", command=self.perform_search).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Help", command=self.show_help).pack(side="right", padx=5)

        results_frame = ttk.LabelFrame(self.root, text="Search Results", padding="10")
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.performance_label = ttk.Label(results_frame, text="")
        self.performance_label.pack(fill="x")

        columns = ("File", "Row", "Column", "Line")
        self.tree = ttk.Treeview(results_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def show_help(self):
        HelpWindow(self.root)

    # -- Search algorithms ---------------------------------------------

    def kmp_preprocess(self, pattern):
        m = len(pattern)
        lps = [0] * m
        length = 0
        i = 1

        while i < m:
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        return lps

    def kmp_search(self, text, pattern):
        matches = []
        if not pattern:
            return matches

        n, m = len(text), len(pattern)
        lps = self.kmp_preprocess(pattern)
        i = j = 0

        while i < n:
            if pattern[j] == text[i]:
                i += 1
                j += 1

            if j == m:
                matches.append(i - j)
                j = lps[j - 1]
            elif i < n and pattern[j] != text[i]:
                if j != 0:
                    j = lps[j - 1]
                else:
                    i += 1
        return matches

    def brute_force_search(self, text, pattern):
        matches = []
        if not pattern:
            return matches

        n, m = len(text), len(pattern)
        for i in range(n - m + 1):
            j = 0
            while j < m and text[i + j] == pattern[j]:
                j += 1
            if j == m:
                matches.append(i)
        return matches

    @staticmethod
    def is_word_boundary_match(text, start, length):
        end = start + length
        before_ok = start == 0 or not text[start - 1].isalnum()
        after_ok = end == len(text) or not text[end].isalnum()
        return before_ok and after_ok

    # -- File / search handling ------------------------------------------

    def select_files(self):
        self.files = filedialog.askopenfilenames(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        messagebox.showinfo("Files Selected", f"Selected {len(self.files)} files")

    def perform_search(self):
        search_term = self.search_entry.get()
        if not search_term:
            messagebox.showerror("Error", "Please enter a search term")
            return

        if not self.files:
            messagebox.showerror("Error", "Please select files to search")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        case_sensitive = self.case_sensitive_var.get()
        whole_word = self.whole_word_var.get()

        bf_total_time = 0.0
        kmp_total_time = 0.0

        for file_path in self.files:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    lines = file.readlines()

                for row_num, line in enumerate(lines, 1):
                    search_line = line if case_sensitive else line.lower()
                    pattern = search_term if case_sensitive else search_term.lower()

                    start_time = time.perf_counter()
                    bf_matches = self.brute_force_search(search_line, pattern)
                    bf_total_time += time.perf_counter() - start_time

                    start_time = time.perf_counter()
                    kmp_matches = self.kmp_search(search_line, pattern)
                    kmp_total_time += time.perf_counter() - start_time

                    matches = set(bf_matches + kmp_matches)
                    if whole_word:
                        matches = {
                            m for m in matches
                            if self.is_word_boundary_match(search_line, m, len(pattern))
                        }

                    for match in matches:
                        self.tree.insert("", "end", values=(
                            os.path.basename(file_path),
                            row_num,
                            match + 1,
                            line.strip(),
                        ))

            except Exception as e:
                messagebox.showerror("Error", f"Error processing file {file_path}: {str(e)}")

        self.performance_label.config(
            text=f"Brute Force Time: {bf_total_time:.4f} seconds\n"
                 f"KMP Time: {kmp_total_time:.4f} seconds"
        )


def main():
    root = tk.Tk()
    WordSearchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
