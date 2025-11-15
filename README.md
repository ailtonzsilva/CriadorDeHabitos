# CriadorDeHabitos (Pomodoro)

Aplicativo desktop em Python/Tkinter para gerenciar hábitos com timer Pomodoro.

![alt text](image.png)


## Visão Geral
- Interface gráfica: [`app.PomodoroApp`](CriadorDeHabitos/app.py) ([CriadorDeHabitos/app.py](CriadorDeHabitos/app.py)).
- Motor do timer (agnóstico de UI): [`engine.PomodoroEngine`](CriadorDeHabitos/engine.py) e configuração [`engine.PomodoroConfig`](CriadorDeHabitos/engine.py) ([CriadorDeHabitos/engine.py](CriadorDeHabitos/engine.py)).
- Persistência de hábitos em JSON via [`habits.HabitManager`](CriadorDeHabitos/habits.py) ([CriadorDeHabitos/habits.py](CriadorDeHabitos/habits.py)).
- Arquivo de dados: [CriadorDeHabitos/habitos.json](CriadorDeHabitos/habitos.json).

## Requisitos
- Python 3.x
- Tkinter (geralmente incluído no Python)
- (Windows) winsound para beep — comportamento silente em outras plataformas.

## Como executar
1. Abra um terminal na raiz do projeto (`/home/ailton/git/CriadorDeHabitos`).
2. Execute:
    ```bash
    python3 CriadorDeHabitos/app.py
    ```
3. A janela do aplicativo será aberta.

## Uso básico
- Criar novo hábito: botão "Criar Novo Hábito" → preencha nome, foco (min), descanso (min) e ciclos (opcional).
- Selecionar e iniciar: escolha no combobox e clique em "Iniciar Hábito Selecionado".
- Iniciar configuração padrão (Estudos 25/5): botão "Iniciar Estudos (25/5)".
- Parar timer: botão "Parar".
- Editar / Excluir hábitos: usar botões correspondentes; as alterações são salvas em [CriadorDeHabitos/habitos.json](CriadorDeHabitos/habitos.json).

## Atalhos de teclado
- Ctrl+S — Iniciar Estudos (25/5)
- Ctrl+N — Criar Novo Hábito
- Ctrl+P — Parar
- Ctrl+H — Iniciar Hábito Selecionado
- Ctrl+E — Editar Hábito
- Ctrl+D — Excluir Hábito

## Arquivos principais
- [CriadorDeHabitos/app.py](CriadorDeHabitos/app.py) — UI e integração com o motor e o gerenciador de hábitos (`app.PomodoroApp`).
- [CriadorDeHabitos/engine.py](CriadorDeHabitos/engine.py) — implementação do timer (`engine.PomodoroEngine`, `engine.PomodoroConfig`).
- [CriadorDeHabitos/habits.py](CriadorDeHabitos/habits.py) — leitura/gravação de hábitos (`habits.HabitManager`).
- [CriadorDeHabitos/habitos.json](CriadorDeHabitos/habitos.json) — dados persistidos dos hábitos.

## Observações de implementação
- `habits.HabitManager` salva/recupera um dicionário de hábitos em JSON; cada entrada contém `foco`, `descanso` e `ciclos`.
- `engine.PomodoroEngine` usa um `scheduler` (no app, `root.after`) para ticks e fornece callbacks: `on_tick`, `on_phase_change`, `on_cycle_update`, `on_complete`, `on_beep`.
- Beep em Windows via winsound; em outras plataformas é silencioso por padrão.

## Personalização rápida
- Alterar valores padrão do botão "Estudos (25/5)" em [CriadorDeHabitos/app.py](CriadorDeHabitos/app.py) (`start_estudos` e configuração de engine inicial).
- Ajustar persistência mudando o caminho em [CriadorDeHabitos/habits.py](CriadorDeHabitos/habits.py) (`ARQUIVO_HABITOS`).

---
Feito para uso rápido e local. Para dúvidas sobre o código veja as classes/símbolos ligados acima: [`engine.PomodoroEngine`](CriadorDeHabitos/engine.py), [`engine.PomodoroConfig`](CriadorDeHabitos/engine.py), [`habits.HabitManager`](CriadorDeHabitos/habits.py), [`app.PomodoroApp`](CriadorDeHabitos/app.py).