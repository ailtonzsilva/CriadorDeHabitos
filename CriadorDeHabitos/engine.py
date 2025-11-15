from dataclasses import dataclass
from typing import Optional, Callable

@dataclass
class PomodoroConfig:
    foco_min: int
    descanso_min: int
    ciclos: Optional[int] = None  # None = infinito

class PomodoroEngine:
    """
    Motor do Pomodoro, agnóstico de UI.
    Requer um scheduler (callable delay_ms, func) para agendar ticks.
    Ex.: no Tkinter use root.after(ms, func).
    """
    def __init__(
        self,
        config: PomodoroConfig,
        scheduler: Callable[[int, Callable], None],
        on_tick: Optional[Callable[[int, int], None]] = None,              # (seg_restantes, seg_total)
        on_phase_change: Optional[Callable[[str], None]] = None,           # "Foco" | "Descanso"
        on_cycle_update: Optional[Callable[[int, Optional[int]], None]] = None,  # (ciclo_atual, ciclos_total)
        on_complete: Optional[Callable[[], None]] = None,
        on_beep: Optional[Callable[[], None]] = None
    ):
        self.scheduler = scheduler
        self.on_tick = on_tick
        self.on_phase_change = on_phase_change
        self.on_cycle_update = on_cycle_update
        self.on_complete = on_complete
        self.on_beep = on_beep

        self.set_config(config)

        self.running = False
        self.phase = "Foco"  # "Foco" ou "Descanso"
        self.ciclo_atual = 1

    def set_config(self, config: PomodoroConfig):
        self.config = config
        # segundos totais por fase
        self.seg_foco_total = config.foco_min * 60
        self.seg_descanso_total = config.descanso_min * 60

    def start(self):
        if self.running:
            return
        self.running = True
        self.ciclo_atual = 1
        self.phase = "Foco"
        self._start_phase()

    def stop(self):
        self.running = False

    def _start_phase(self):
        if not self.running:
            return
        # define segundos restantes conforme fase
        self.seg_total = self.seg_foco_total if self.phase == "Foco" else self.seg_descanso_total
        self.seg_restantes = self.seg_total

        if self.on_phase_change:
            self.on_phase_change(self.phase)
        if self.on_cycle_update:
            self.on_cycle_update(self.ciclo_atual, self.config.ciclos)

        # dispara primeiro tick
        self._tick()

    def _tick(self):
        if not self.running:
            return

        # emite estado atual
        if self.on_tick:
            self.on_tick(self.seg_restantes, self.seg_total)

        if self.seg_restantes > 0:
            self.seg_restantes -= 1
            self.scheduler(1000, self._tick)
            return

        # fim da fase: emite beep
        if self.on_beep:
            self.on_beep()

        if self.phase == "Foco":
            # muda para descanso
            self.phase = "Descanso"
            self._start_phase()
        else:
            # fim do ciclo (foco + descanso)
            self.ciclo_atual += 1

            # 🔧 Atualiza contador ANTES de verificar se terminou
            if self.on_cycle_update:
                self.on_cycle_update(self.ciclo_atual, self.config.ciclos)

            # verifica conclusão de ciclos finitos
            if self.config.ciclos is not None and self.ciclo_atual >= self.config.ciclos:
                self.running = False
                if self.on_complete:
                    self.on_complete()
                return

            # próxima fase: foco
            self.phase = "Foco"
            self._start_phase()