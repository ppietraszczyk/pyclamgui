#!/usr/bin/python3
# pyclamgui - nakładka graficzna na clamav
# Saturnalia 2026 © Przemysław R. Pietraszczyk + QWEN (asystent AI)
# licencja: Public Domain

import os
import sys
import subprocess
import tkinter as tk
from tkinter import font
from tkinter import filedialog, messagebox, ttk
import threading
import time
import shutil
from pathlib import Path

right_click = sys.argv[1:]

user_id = os.getuid()
print(f"UID: {user_id}")

if user_id == 0:
    REPORT_DIR = os.path.join(os.path.expanduser("/var/log"), "pyclamGUI")
    QUARANTINE = os.path.join(os.path.expanduser("/tmp"), "pyclamGUI1")
else:
    REPORT_DIR = os.path.join(os.path.expanduser("/tmp"), "pyclamGUI_raport")
    QUARANTINE = os.path.join(os.path.expanduser("/tmp"), "pyclamGUI2")

os.makedirs(QUARANTINE, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)
LOG = os.path.join(REPORT_DIR, "raport.txt")

class Virus:
    def __init__(self, orig, qwar, f, n, i):
        self.orig_path = orig
        self.qwar_path = qwar
        self.full = f
        self.name = n
        self.myid = i

    def __str__(self):
        return f"Virus(id={self.myid}, name='{self.name}', orig='{self.orig_path}', qwar='{self.qwar_path}')"

    def getName(self):
        return self.name

    def getFull(self):
        return self.full

    def getOrigPath(self):
        return self.orig_path

class ClamAVScanner:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyClamGUI - Skaner antywirusowy")
        self.root.geometry("1152x650")
        self.root.resizable(True, True)

        # Zmienne GUI
        self.scan_dir = tk.StringVar()
        self.progress = tk.DoubleVar()
        self.status_text = tk.StringVar(value="Gotowy do skanowania...")

        icon = tk.PhotoImage(file='/usr/local/share/pyclamgui/icon.png')
        self.root.iconphoto(True, icon)
        
        self.infected_names = []
        self.viruses = []
        self.myid = 0
        self.setup_ui()

    def apply_scaling(self):
        # 1. Skalowanie silnika Tk (poprawia proporcje i odstępy)
        current_scaling = self.root.tk.call('tk', 'scaling')
        self.root.tk.call('tk', 'scaling', current_scaling * self.scale_factor)

        # 2. Powiększenie domyślnych czcionek dla Label, Button i Entry
        for font_name in ["TkDefaultFont", "TkTextFont"]:
            f = font.nametofont(font_name)
            new_size = int(abs(f.cget("size")) * self.scale_factor)
            f.configure(family="Open Sans", size=new_size)

    def setup_ui(self):
        self.scale_factor = 1.5  # Współczynnik powiększenia
        self.apply_scaling()
        # Nagłówek
        header_frame = tk.Frame(self.root)
        header_frame.pack(pady=10, fill=tk.X)

        tk.Label(header_frame, text="GUI dla ClamAV od Prymula", font=("Arial", 16,"bold")).pack()

        # Wybór katalogu
        dir_frame = tk.Frame(self.root)
        dir_frame.pack(pady=10, padx=20, fill=tk.X)

        if right_click:
            tk.Label(dir_frame, text="Zaznaczone pliki:").pack(anchor=tk.W)
            selected_frame = tk.Frame(self.root)
            selected_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

            selected_log= tk.Text(selected_frame, height=2, wrap=tk.NONE, font=("TkDefaultFont", 16))

            s_scrollbar_y = tk.Scrollbar(selected_frame, orient=tk.VERTICAL, command=selected_log.yview)
            s_scrollbar_x = tk.Scrollbar(selected_frame, orient=tk.HORIZONTAL, command=selected_log.xview)

            selected_log.config(yscrollcommand=s_scrollbar_y.set, xscrollcommand=s_scrollbar_x.set)

            selected_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            s_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
            s_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
            
            for rc in right_click:
                selected_log.insert(tk.END, f"{rc}\n")
            #selected_log.see(tk.END)

        else:
            tk.Label(dir_frame, text="Katalog do skanowania:").pack(anchor=tk.W)
            tk.Entry(dir_frame, textvariable=self.scan_dir, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
            tk.Button(dir_frame, text="Wybierz", command=self.browse_directory).pack(side=tk.RIGHT, padx=(10, 0))

        # Przycisk start
        start_frame = tk.Frame(self.root)
        start_frame.pack(pady=10)

        self.start_button = tk.Button(start_frame, text="Rozpocznij skanowanie", command=self.start_scan)
        self.start_button.pack()

        # Status i pasek postępu
        status_frame = tk.Frame(self.root)
        status_frame.pack(pady=10, padx=20, fill=tk.X)

        tk.Label(status_frame, textvariable=self.status_text).pack(anchor=tk.W)

        self.progress_bar = ttk.Progressbar(
            status_frame,
            variable=self.progress,
            maximum=100,
            mode="determinate"
        )
        self.progress_bar.pack(fill=tk.X, pady=5)

        # Logi
        log_frame = tk.Frame(self.root)
        log_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        tk.Label(log_frame, text="Log skanowania:").pack(anchor=tk.W)

        #self.log_text = tk.Text(log_frame, height=10, wrap=tk.NONE)
        self.log_text = tk.Text(log_frame, height=10, wrap=tk.NONE, font=("TkDefaultFont", 16))

        scrollbar_y = tk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar_x = tk.Scrollbar(log_frame, orient=tk.HORIZONTAL, command=self.log_text.xview)

        self.log_text.config(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.root.bind("<Configure>", self.on_resize)

    # Na piksalizację w starszych wydaniacj Tk
    def on_resize(self, event):
        # Wymusza natychmiastową aktualizację geometrii i przerysowanie widżetów
        self.root.update_idletasks()


    def browse_directory(self):
        directory = filedialog.askdirectory(
            title="Wybierz katalog do skanowania",
            initialdir=os.path.expanduser("~")
        )
        if directory:
            self.scan_dir.set(directory)

    def show_infected_resum(self):
        #global id  # Używamy globalnego id
        self.log_text.insert(tk.END, "❌ Wykryto zagrożenie !\n")

        for n in self.infected_names:
            self.log_text.insert(tk.END, n)

        self.log_text.see(tk.END)

        # Tworzenie checkboxów
        self.selected = []
        self.virus_list = self.viruses  # Zapisujemy listę wirusów

        self.modal_window = tk.Toplevel(self.root)
        self.modal_window.title("Aranżacja wirusów w kwarantannie")
        self.modal_window.geometry("600x500")
        self.modal_window.resizable(True, True)

        # Zrobimy to modalne - blokujemy główne okno
        self.modal_window.transient(self.root)  # Powiązanie z głównym oknem
        self.modal_window.grab_set()  # Zablokowanie głównego okna

        # Nagłówek modalnego okna
        modal_frame = tk.Frame(self.modal_window)
        modal_frame.pack(pady=10, fill=tk.X)

        tk.Label(modal_frame, text="Wybierz wirusy do przywrócenia:",font=("Arial", 12,"bold")).pack()

        # Frame dla checkboxów
        checkbox_frame = tk.Frame(self.modal_window)
        checkbox_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)


        # Tworzenie scrollbar'a dla checkboxów
        canvas = tk.Canvas(checkbox_frame)
        scrollbar = tk.Scrollbar(checkbox_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        for i, op in enumerate(self.viruses):
            var = tk.BooleanVar()
            self.selected.append(var)
            self.selected_items.append(op)
            chk = tk.Checkbutton(scrollable_frame, text=op.getOrigPath(), variable=var, anchor='w')

            chk.pack(fill=tk.X, pady=2)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Ramka dla przycisków
        button_frame = tk.Frame(self.modal_window)
        button_frame.pack(pady=10)

        # Przyciski
        tk.Button(button_frame, text="Przywróć z kwarantanny", command=self.restore_viruses).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Zamknij i usuń", command=self.delete_all_viruses).pack(side=tk.LEFT, padx=5)

        self.modal_window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def start_scan(self):
        global right_click

        if right_click:
            directory = ""
        else:
            directory = self.scan_dir.get()
            if not directory:
                messagebox.showwarning("Błąd", "Proszę wybrać katalog do skanowania!")
                return

        # Wyświetlenie informacji
        self.status_text.set("Przygotowanie do skanowania...")
        self.progress.set(0)
        self.log_text.delete(1.0, tk.END)

        # Uruchomienie skanowania w osobnym wątku
        thread = threading.Thread(target=self.run_scan, args=(directory,))
        thread.daemon = True
        thread.start()

    def run_scan(self, scan_dir):
        global right_click
        self.selected_items = []

		##########################################################
		#             Zaznaczenie z menu - prawo klik            #
		##########################################################
        if right_click:
            total_files = len(right_click)
    
            # Ustawienie początkowego postępu
            #self.progress.set(0)
            #self.status_text.set(f"Przeskanowano: 0/{total_files} (0%)")
            #self.root.update_idletasks()
            scanned = 0
            infected = False
            last_update_time = time.time()
            update_interval = 0.3
            # Czas startowy
            start_time = time.time()
            
            view = "\n".join(right_click) + "\n"

            with open(LOG, "a") as log_file:
                log_file.write("PLIKI: " + ", ".join(right_click) + "\n")
                log_file.flush()

            if 1 > 0:
                try:
                    with open(LOG, "w") as log_file:
                        log_file.write(f"Rozpoczynam skanowanie zaznaczonych plików: {view}\n")
                        log_file.flush()

                    self.log_text.insert(tk.END, f"Rozpoczynam skanowanie zaznaczonych plików:\n {view}\n")
                    self.log_text.see(tk.END)
                    self.root.update_idletasks()
                    #single = os.path.basename(right_click[0])
                    #single = SINGLE

                    cmd = [
                        "clamscan",
                        "--heuristic-scan-precedence=yes",
                        "--phishing-scan-urls=yes",
                        "--detect-pua=yes",
                        "--move=" + QUARANTINE,
                        "--exclude-dir=" + QUARANTINE,
                        "--exclude-dir=/.snapshots",
                        "--recursive",
                        "--verbose",
                        "--infected",
                        *right_click # <-- Rozpakowuje listę, dodając każdy plik jako osobny element cmd
                    ]
                    process = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        universal_newlines=True,
                        bufsize=1
                    )

                    # Ustawienie początkowego postępu
                    self.progress.set(0)
                    self.status_text.set(f"Przeskanowano: 0/{total_files} (0%)")
                    self.root.update_idletasks()

                    for line in process.stdout:
                        # Debugowanie - wyświetl wszystkie linie
                        print(f"DEBUG LINE: {line.strip()}")

                        # Dodaj linię do loga
                        self.log_text.insert(tk.END, line)
                        self.log_text.see(tk.END)
                        self.root.update_idletasks()

                        # Zapisz do pliku logu
                        with open(LOG, "a") as log_file:
                            log_file.write(line)
                            log_file.flush()

                        # Sprawdź różne typy linii
                        #line_stripped = line
                        line_stripped = line.strip()
                        with open(LOG, "a") as log_file:
                            log_file.write("Line Stripped: " + line_stripped + "\n")
                            log_file.flush()
                        # Szukaj linii z wynikami
                        if " FOUND" in line_stripped:
                            infected = True
                      
                            full_name_virus = line_stripped.rsplit('/', 1)[1]
                            name_virus = full_name_virus.split(':')[0]
                            orig_path= line_stripped.split(':')[0]
                            qwar = QUARANTINE +"/" + name_virus
                            v = Virus(orig_path, qwar, full_name_virus, name_virus, self.myid)
                                
                            with open(LOG, "a") as log_file:
                                log_file.write(" full_name_virus: " +  full_name_virus + "\n")
                                log_file.write("orig_path: " + orig_path + "\n")
                                log_file.write("line_stripped" + line_stripped + "\n")

                                log_file.flush()
                        
                            self.myid += 1
                            self.viruses.append(v)

                            self.log_text.insert(tk.END, f"Znaleziono wirusa w: {line_stripped}\n")
                            self.infected_names.append(line_stripped)
                            self.root.update_idletasks()

                        elif "OK" in line_stripped:
                            scanned += 1
                            pct = min(99, int(scanned * 100 / total_files)) if total_files > 0 else 0
                            self.progress.set(pct)
                            self.status_text.set(f"Przeskanowano: {scanned}/{total_files} ({pct}%)")
                            self.root.update_idletasks()

                        elif line_stripped and not line_stripped.startswith("-----------") and not line_stripped.startswith("LibClamAV"):
                            # Sprawdź czy to linia z plikiem
                            if scan_dir in line_stripped:
                                scanned += 1
                                pct = min(99, int(scanned * 100 / total_files)) if total_files > 0 else 0
                                self.progress.set(pct)
                                self.status_text.set(f"Przeskanowano: {scanned}/{total_files} ({pct}%)")
                                self.root.update_idletasks()
                    # Poczekaj na zakończenie procesu
                    process.wait()

                    # Zakończenie skanowania
                    self.progress.set(100)
                    self.status_text.set("Skanowanie zakończone.")
                    self.root.update_idletasks()

                    with open(LOG, "a") as log_file:
                        log_file.write("Skanowanie zakończone.\n")
                        log_file.flush()

                    # Wyświetlenie wyniku
                    if infected:
                        self.show_infected_resum()
                    else:
                        self.log_text.insert(tk.END, "✅ Brak zagrożeń.\n")

                    self.root.update_idletasks()

                except Exception as e:
                    self.log_text.insert(tk.END, f"Błąd podczas skanowania: {str(e)}\n")
                    self.progress.set(0)
                    self.status_text.set("Błąd skanowania")
                    self.root.update_idletasks()

		##########################################################
		#             Zaznaczony katalog z aplikacji             #
		##########################################################
        else:
            try:
                # Otwórz plik logu do zapisu
                with open(LOG, "w") as log_file:
                    log_file.write(f"Rozpoczynam skanowanie katalogu: {scan_dir}\n")
                    log_file.flush()

                self.log_text.insert(tk.END, f"Rozpoczynam skanowanie katalogu: {scan_dir}\n")
                self.log_text.see(tk.END)
                self.root.update_idletasks()

                # Liczenie plików
                result = subprocess.run(
                    ["find", scan_dir, "-type", "f"],
                    stdout=subprocess.PIPE,
                    text=True,
                    check=True
                )
                files = result.stdout.strip().split('\n')
                total_files = len(files) if files != [''] else 0

                with open(LOG, "a") as log_file:
                    log_file.write(f"Liczba plików do sprawdzenia: {total_files}\n")
                    log_file.flush()

                self.log_text.insert(tk.END, f"Liczba plików do sprawdzenia: {total_files}\n")
                self.log_text.see(tk.END)
                self.root.update_idletasks()

                cmd = [
                    "clamscan",
                    "--heuristic-scan-precedence=yes",
                    "--phishing-scan-urls=yes",
                    "--detect-pua=yes",
                    "--move=" + QUARANTINE,
                    "--exclude-dir=" + QUARANTINE,
                    "--exclude-dir=/.snapshots",
                    "--recursive",
                    "--verbose",
                    "--infected",
                    scan_dir
                ]

                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )

                scanned = 0
                infected = False
                last_update_time = time.time()
                update_interval = 0.3

                # Ustawienie początkowego postępu
                self.progress.set(0)
                self.status_text.set(f"Przeskanowano: 0/{total_files} (0%)")
                self.root.update_idletasks()

                # Czas startowy
                start_time = time.time()

                for line in process.stdout:
                    # Debugowanie - wyświetl wszystkie linie
                    print(f"DEBUG LINE: {line.strip()}")

                    # Dodaj linię do loga
                    self.log_text.insert(tk.END, line)
                    self.log_text.see(tk.END)
                    self.root.update_idletasks()

                    # Zapisz do pliku logu
                    with open(LOG, "a") as log_file:
                        log_file.write(line)
                        log_file.flush()

                    # Sprawdź różne typy linii
                    line_stripped = line.strip()

                    # Szukaj linii z wynikami
                    if " FOUND" in line_stripped:
                        infected = True
                        #name_virus = line_stripped
                        full_name_virus = line_stripped.rsplit('/', 1)[1]
                        name_virus = full_name_virus.split(':')[0]
                        orig_path= line_stripped.split(':')[0]
                        qwar = QUARANTINE +"/" + name_virus
                        v = Virus(orig_path, qwar, full_name_virus, name_virus, self.myid)

                        self.myid += 1
                        self.viruses.append(v)

                        self.log_text.insert(tk.END, f"Znaleziono wirusa w: {line_stripped}\n")
                        self.infected_names.append(line_stripped)
                        self.root.update_idletasks()


                    elif "OK" in line_stripped:
                        scanned += 1
                        pct = min(99, int(scanned * 100 / total_files)) if total_files > 0 else 0
                        self.progress.set(pct)
                        self.status_text.set(f"Przeskanowano: {scanned}/{total_files} ({pct}%)")
                        self.root.update_idletasks()

                    elif line_stripped and not line_stripped.startswith("-----------") and not line_stripped.startswith("LibClamAV"):
                        # Sprawdź czy to linia z plikiem
                        if scan_dir in line_stripped:
                            scanned += 1
                            pct = min(99, int(scanned * 100 / total_files)) if total_files > 0 else 0
                            self.progress.set(pct)
                            self.status_text.set(f"Przeskanowano: {scanned}/{total_files} ({pct}%)")
                            self.root.update_idletasks()
                    # Sztuczna aktualizacja postępu co czas
                    current_time = time.time()
                    if current_time - last_update_time > update_interval:
                        if scanned < total_files and total_files > 0:
                            pct = min(99, int(scanned * 100 / total_files))
                            self.progress.set(pct)
                            self.status_text.set(f"Przeskanowano: {scanned}/{total_files} ({pct}%)")
                            self.root.update_idletasks()
                        last_update_time = current_time

                # Poczekaj na zakończenie procesu
                process.wait()

                # Zakończenie skanowania
                self.progress.set(100)
                self.status_text.set("Skanowanie zakończone.")
                self.root.update_idletasks()

                with open(LOG, "a") as log_file:
                    log_file.write("Skanowanie zakończone.\n")
                    log_file.flush()


                # Wyświetlenie wyniku
                if infected:
                    self.show_infected_resum()
                else:
                    self.log_text.insert(tk.END, "✅ Brak zagrożeń.\n")

                self.root.update_idletasks()

            except Exception as e:
                self.log_text.insert(tk.END, f"Błąd podczas skanowania: {str(e)}\n")
                self.progress.set(0)
                self.status_text.set("Błąd skanowania")
                self.root.update_idletasks()


    def delete_all_viruses(self):
        shutil.rmtree(QUARANTINE)
        os.makedirs(QUARANTINE, exist_ok=True)
        self.log_text.insert(tk.END, "Kwarantanna wyczyszczona !\n")
        self.root.update_idletasks()
        self.on_closing()


    def restore_viruses(self):
        wynik = []
        for i, var in enumerate(self.selected):
            if var.get():
                try:
                    item = self.selected_items[-1].getName()
                    df = QUARANTINE + "/" + item
                    orig = self.selected_items[-1].getOrigPath()
                    #os.remove(df)
                    shutil.move(df, orig)
                    self.selected_items.pop() # usuwa ostatni
                    print(f"Plik {df} został przeniesiony do {orig} !")
                    self.log_text.insert(tk.END, f"Plik został przywrócony do: {orig}\n")
                except FileNotFoundError:
                    print(f"Plik {df} lub {orig} nie istnieje")
                self.root.update_idletasks()
        shutil.rmtree(QUARANTINE)
        os.makedirs(QUARANTINE, exist_ok=True)
        self.on_closing()

    def on_closing(self):
        self.viruses = []
        self.modal_window.destroy()
        #self.root.quit()  # Zamknięcie głównego okna po zamknięciu modalnego

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ClamAVScanner()
    app.run()
