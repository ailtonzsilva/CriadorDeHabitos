# app.py
import tkinter as tk
from tkinter import simpledialog, ttk, messagebox
import shutil
import subprocess
import sys
import os

# Beep cross-platform (Windows winsound, then sox/paplay/aplay, then Tk bell / terminal BEL)
try:
    import winsound
    def beep():
        try:
            winsound.Beep(1000, 500)
        except Exception:
            try:
                print("\a", end="", flush=True)
            except Exception:
                pass
except Exception:
    def _run_cmd(cmd):
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            return True
        except Exception:
            return False

    def beep():
        # 1) sox 'play' synth tone
        if shutil.which("play"):
            _run_cmd(["play", "-q", "-n", "synth", "0.15", "sine", "1000"])
            return
        # 2) paplay with freedesktop sound
        if shutil.which("paplay"):
            cand = "/usr/share/sounds/freedesktop/stereo/complete.oga"
            if os.path.exists(cand):
                _run_cmd(["paplay", cand])
                return
        # 3) aplay with common wav
        if shutil.which("aplay"):
            cand_wav = "/usr/share/sounds/alsa/Front_Center.wav"
            if os.path.exists(cand_wav):
                _run_cmd(["aplay", cand_wav])
                return
        # 4) fallback to terminal bell
        try:
            print("\a", end="", flush=True)
        except Exception:
            pass

from engine import PomodoroEngine, PomodoroConfig
from habits import HabitManager

class PomodoroApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Criando de hábitos com pomodoro digital")

        # Persistência
        self.habits = HabitManager()

        # Estado exibido
        self.habito_atual = "Nenhum hábito selecionado"
        self.ciclo_atual = 0
        self.ciclos_total = None

        # Relógio digital
        self.label = tk.Label(root, text="00:00", font=("Helvetica", 64), fg="red")
        self.label.pack(pady=20)

        # Título do hábito
        self.habito_label = tk.Label(root, text=self.habito_atual, font=("Helvetica", 18, "bold"))
        self.habito_label.pack(pady=5)

        # Ciclos abaixo do título
        self.ciclos_label = tk.Label(root, text="Ciclos: 0 / --", font=("Helvetica", 14))
        self.ciclos_label.pack(pady=2)

        # Barra de progresso
        self.progress = ttk.Progressbar(root, orient="horizontal", length=420, mode="determinate")
        self.progress.pack(pady=10)

        # Status
        self.status = tk.Label(root, text="Pronto para começar!", font=("Helvetica", 14))
        self.status.pack(pady=10)

        # Botões principais
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=8)

        self.start_button = tk.Button(btn_frame, text="Iniciar Estudos (25/5)", command=self.start_estudos)
        self.start_button.grid(row=0, column=0, padx=5)

        self.habito_button = tk.Button(btn_frame, text="Criar Novo Hábito", command=self.criar_habito)
        self.habito_button.grid(row=0, column=1, padx=5)

        self.stop_button = tk.Button(btn_frame, text="Parar", command=self.stop)
        self.stop_button.grid(row=0, column=2, padx=5)

        # Combobox de hábitos
        self.habito_var = tk.StringVar()
        self.habito_combo = ttk.Combobox(root, textvariable=self.habito_var, state="readonly", width=40)
        self.habito_combo['values'] = self.habits.list_names()
        self.habito_combo.pack(pady=6)

        # Botões de gerenciamento
        mgmt_frame = tk.Frame(root)
        mgmt_frame.pack(pady=6)

        self.selecionar_button = tk.Button(mgmt_frame, text="Iniciar Hábito Selecionado", command=self.selecionar_habito)
        self.selecionar_button.grid(row=0, column=0, padx=5)

        self.editar_button = tk.Button(mgmt_frame, text="Editar Hábito Selecionado", command=self.editar_habito)
        self.editar_button.grid(row=0, column=1, padx=5)

        self.excluir_button = tk.Button(mgmt_frame, text="Excluir Hábito Selecionado", command=self.excluir_habito)
        self.excluir_button.grid(row=0, column=2, padx=5)

        # Engine
        self.engine = PomodoroEngine(
            config=PomodoroConfig(25, 5, None),
            scheduler=lambda ms, fn: self.root.after(ms, fn),
            on_tick=self.on_tick,
            on_phase_change=self.on_phase_change,
            on_cycle_update=self.on_cycle_update,
            on_complete=self.on_complete,
            on_beep=self.on_beep
        )

        # ---------- Atalhos de teclado ----------
        self.root.bind("<Control-s>", lambda e: self.start_estudos())       # Ctrl+S → Iniciar Estudos
        self.root.bind("<Control-n>", lambda e: self.criar_habito())        # Ctrl+N → Criar Novo Hábito
        self.root.bind("<Control-p>", lambda e: self.stop())                # Ctrl+P → Parar
        self.root.bind("<Control-h>", lambda e: self.selecionar_habito())   # Ctrl+H → Iniciar Hábito Selecionado
        self.root.bind("<Control-e>", lambda e: self.editar_habito())       # Ctrl+E → Editar Hábito
        self.root.bind("<Control-d>", lambda e: self.excluir_habito())      # Ctrl+D → Excluir Hábito

    # ---------- Callbacks do motor ----------
    def on_tick(self, seg_restantes: int, seg_total: int):
        m, s = divmod(seg_restantes, 60)
        self.label.config(text=f"{m:02d}:{s:02d}")
        self.progress["maximum"] = seg_total
        self.progress["value"] = seg_total - seg_restantes

    def on_phase_change(self, phase: str):
        if phase == "Foco":
            self.status.config(text=f"Ciclo {self.engine.ciclo_atual}: {self.engine.config.foco_min} min de foco")
        else:
            self.status.config(text=f"{self.engine.config.descanso_min} min de descanso")

    def on_cycle_update(self, ciclo_atual: int, ciclos_total: int | None):
        self.ciclo_atual = ciclo_atual
        self.ciclos_total = ciclos_total
        total_text = ciclos_total if ciclos_total is not None else "infinito"
        self.ciclos_label.config(text=f"Ciclos: {self.ciclo_atual} / {total_text}")

    def on_complete(self):
        self.status.config(text="✅ Todos os ciclos concluídos!")
        self.engine.stop()

    def on_beep(self):
        try:
            self.root.bell()
        except Exception:
            pass
        beep()

    # ---------- Ações de UI ----------
    def start_estudos(self):
        cfg = PomodoroConfig(25, 5, None)
        self._apply_config_and_start(cfg, "Estudos (25/5)")

    def criar_habito(self):
        nome = simpledialog.askstring("Novo Hábito", "Digite o nome do hábito:")
        if not nome:
            return
        foco = simpledialog.askinteger("Novo Hábito", "Tempo de foco (minutos):", minvalue=1)
        descanso = simpledialog.askinteger("Novo Hábito", "Tempo de descanso (minutos):", minvalue=1)
        ciclos = simpledialog.askinteger("Novo Hábito", "Quantidade de ciclos (deixe em branco para infinito):", minvalue=1)
        if foco and descanso:
            self.habits.upsert(nome, foco, descanso, ciclos if ciclos else None)
            self.habito_combo['values'] = self.habits.list_names()
            self.habito_var.set(nome)
            cfg = PomodoroConfig(foco, descanso, ciclos if ciclos else None)
            self._apply_config_and_start(cfg, nome)

    def selecionar_habito(self):
        escolha = self.habito_var.get()
        h = self.habits.get(escolha)
        if h:
            cfg = PomodoroConfig(h["foco"], h["descanso"], h["ciclos"])
            self._apply_config_and_start(cfg, escolha)
        else:
            self.status.config(text="Nenhum hábito selecionado.")

    def editar_habito(self):
        escolha = self.habito_var.get()
        h = self.habits.get(escolha)
        if not h:
            messagebox.showwarning("Editar Hábito", "Nenhum hábito selecionado.")
            return
        foco = simpledialog.askinteger("Editar Hábito", f"Tempo de foco atual ({h['foco']} min):", minvalue=1)
        descanso = simpledialog.askinteger("Editar Hábito", f"Tempo de descanso atual ({h['descanso']} min):", minvalue=1)
        ciclos = simpledialog.askinteger("Editar Hábito", f"Ciclos atuais ({h['ciclos'] if h['ciclos'] else 'infinito'}):", minvalue=1)
        if foco and descanso:
            self.habits.upsert(escolha, foco, descanso, ciclos if ciclos else None)
            if self.habito_atual == escolha:
                cfg = PomodoroConfig(foco, descanso, ciclos if ciclos else None)
                self._apply_config_and_start(cfg, escolha)
            messagebox.showinfo("Editar Hábito", f"Hábito '{escolha}' atualizado com sucesso!")

    def excluir_habito(self):
        escolha = self.habito_var.get()
        h = self.habits.get(escolha)
        if not h:
            messagebox.showwarning("Excluir Hábito", "Nenhum hábito selecionado.")
            return
        if messagebox.askyesno("Excluir Hábito", f"Tem certeza que deseja excluir '{escolha}'?"):
            self.habits.delete(escolha)
            self.habito_combo['values'] = self.habits.list_names()
            self.habito_var.set("")
            if self.habito_atual == escolha:
                self.habito_atual = "Nenhum hábito selecionado"
                self.habito_label.config(text=self.habito_atual)
                self.ciclos_label.config(text="Ciclos: 0 / --")
            messagebox.showinfo("Excluir Hábito", f"Hábito '{escolha}' excluído com sucesso!")

    def stop(self):
        self.engine.stop()
        self.status.config(text="Timer parado.")
        self.label.config(text="00:00")
        self.progress["value"] = 0

    # ---------- Utilitário ----------
    def _apply_config_and_start(self, cfg: PomodoroConfig, habit_title: str):
        self.engine.stop()  # garante reinício limpo
        self.engine.set_config(cfg)
        self.habito_atual = habit_title
        self.habito_label.config(text=self.habito_atual)
        self.ciclo_atual = 0
        self.on_cycle_update(self.ciclo_atual, cfg.ciclos)  # atualiza label de ciclos
        self.engine.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroApp(root)
    root.mainloop()
