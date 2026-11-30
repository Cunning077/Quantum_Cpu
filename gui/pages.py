import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import textwrap
import time
import numpy as np
from collections import Counter

import service.circuits as Circuits

class Page(ctk.CTkFrame):
    def __init__(self, parent, rows, columns):
        super().__init__(parent)
        self.row = rows
        self.column = columns
        for r in range(rows):
            self.grid_rowconfigure(r, weight=1)
        for c in range(columns):
            self.grid_columnconfigure(c, weight=1)

    def add_label(self, row, column, text, font_size, direction, anchor='center', sticky='', weight='normal', columnspan=1, rowspan=1, pady=0, padx=5, color='#FFFFFF', fg_color=None, wraplength=700):
        font = ctk.CTkFont(family='Consolas', size=font_size, weight=weight)
        label = ctk.CTkLabel(self, text=text, font=font, wraplength=wraplength, justify=direction, anchor=anchor, text_color=color, fg_color=fg_color)
        label.grid(row=row, rowspan=rowspan, column=column, columnspan=columnspan, padx=padx, pady=pady, sticky=sticky)
        return label

    def add_button(self, row, column, text, command, state, sticky, columnspan=1, rowspan=1):
        font = ctk.CTkFont(family='Consolas', size=18, weight='bold')
        button = ctk.CTkButton(self, text=text, command=command, state=state, font=font)
        button.grid(row=row, rowspan=rowspan, column=column, columnspan=columnspan, padx=10, pady=10, sticky=sticky)
        return button

    def add_entry(self, row, column, sticky):
        entry = ctk.CTkEntry(self)
        entry.grid(row=row, column=column, padx=10, pady=10, sticky=sticky)
        return entry

    def add_divider(self, row, column, columnspan, sticky):
        divider = ctk.CTkFrame(self, height=2, fg_color="#555555", corner_radius=2)
        divider.grid(row=row, column=column, columnspan=columnspan, sticky=sticky)

    def clear_page(self):
        for widget in self.winfo_children():
            widget.destroy()

    def resize_grid(self, rows, columns):
        for r in range(self.row):
            self.grid_rowconfigure(r, weight=0)
        for c in range(self.column):
            self.grid_columnconfigure(c, weight=0)
        for r in range(rows):
            self.grid_rowconfigure(r, weight=1)
        for c in range(columns):
            self.grid_columnconfigure(c, weight=1)
        self.row = rows
        self.column = columns

def add_label(frame, row, column, text, font_size, direction, anchor='center', sticky='', weight='normal', columnspan=1, rowspan=1, pady=0, padx=5, color='#FFFFFF', fg_color=None, wraplength=700):
    font = ctk.CTkFont(family='Consolas', size=font_size, weight=weight)
    label = ctk.CTkLabel(frame, text=text, font=font, wraplength=wraplength, justify=direction, anchor=anchor, text_color=color, fg_color=fg_color)
    label.grid(row=row, rowspan=rowspan, column=column, columnspan=columnspan, padx=padx, pady=pady, sticky=sticky)
    return label

def clear_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()


class StepIndicator(ctk.CTkFrame):
    def __init__(self, parent, steps):
        super().__init__(parent, fg_color="transparent")

        self.steps = steps
        self.curr_step = 0
        self.circles = []
        self.lines = []

        for i, name in enumerate(steps):
            col = i * 2
            self.grid_columnconfigure(col, weight=0)
            circle = ctk.CTkLabel(
                self,
                text=str(i + 1),
                width=42,
                height=42,
                corner_radius=21,
                fg_color="#30364A",
                font=ctk.CTkFont(size=17, weight="bold")
            )
            circle.grid(row=0, column=col)

            self.circles.append(circle)

            label = ctk.CTkLabel(
                self,
                text=name,
                font=ctk.CTkFont(size=13)
            )
            label.grid(
                row=1,
                column=col,
                pady=(8, 0)
            )
            if i < len(steps) - 1:
                line_col = col + 1

                self.grid_columnconfigure(
                    line_col,
                    weight=1
                )

                line = ctk.CTkFrame(
                    self,
                    height=3,
                    fg_color="#444C60",
                    corner_radius=0
                )
                line.grid(
                    row=0,
                    column=line_col,
                    sticky="ew",
                    padx=4
                )

                self.lines.append(line)

        self.set_step(0)

    def set_step(self, step):
        self.curr_step = step

        for i, circle in enumerate(self.circles):
            if i == step:
                circle.configure(fg_color="#8855E8")
            elif i < step:
                circle.configure(fg_color="#48327B")
            else:
                circle.configure(fg_color="#30364A")

        for i, line in enumerate(self.lines):
            line.configure(
                fg_color="#8855E8" if i < step else "#444C60"
            )

class barGraph(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color='#0B1026')
        self.fig, self.ax = plt.subplots(figsize=(6, 3))

        self.fig.patch.set_facecolor("#1E1E1E")
        self.ax.set_facecolor("#1E1E1E")

        self.canvas = FigureCanvasTkAgg(
            self.fig,
            master=self
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    def update_graph(self, amplitudes):
        self.ax.clear()

        states = [
            format(i, "02b")
            for i in range(len(amplitudes))
        ]

        colors = [
            "#8855E8" if a.real < 0 else "#38BDF8"
            for a in amplitudes
        ]

        self.ax.bar(
            states,
            [a.real for a in amplitudes],
            color=colors
        )

        self.ax.set_ylim(-1, 1)
        self.ax.set_ylabel("Real Amplitude")

        self.ax.tick_params(colors="white")

        for spine in self.ax.spines.values():
            spine.set_color("#555555")

        self.canvas.draw_idle()


class TitlePage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        page = Page(self, 3, 4)
        page.pack(fill='both', expand=True)
        self.title = page.add_label(
            0, 1, 'Quantum Emulator', 44, 'center', sticky='nsew', weight='bold', columnspan=2
        )
        self.next_button = page.add_button(
            2,
            1,
            'Enter',
            lambda: parent.show_page('menupage'),
            'normal',
            '',
            columnspan=2
        )

class MenuPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        page = Page(self, 3, 4)
        page.pack(fill='both', expand=True)
        self.heading = page.add_label(
            0, 1, 'Choose An Option', 44, 'center', weight='bold', columnspan=2
        )
        self.grovers_button = page.add_button(
                2, 1, "Grover's Algorithm", lambda: parent.show_page('grover'), 'normal', ''
        )
        self.shors_button = page.add_button(
                2, 2, "Shor's Algorithm", lambda: parent.show_page('shor'), "normal", ''
        )

LESSONS = [
    dict(title='Initialize', description='A register of n qubits represents 2 ** n computational basis states. Each basis state corresponds to an index in the search list.\n\nFor four elements, we need two qubits. We initialize the register to |00⟩, with amplitude 1 at index zero and zero everywhere else.', formula_title='Two Qubit State', formula='|ψ⟩ = a₀|00⟩ + a₁|01⟩ + a₂|10⟩ + a₃|11⟩', result_title='Initial State', result='[1, 0, 0, 0]', amplitudes=[1,0,0,0]),
    dict(title='Superpose', description='Apply a Hadamard gate to each qubit to create a uniform superposition. Each of the four basis states now has amplitude 0.5 and probability 0.25.\n\nThe register represents all four indices without favoring any particular one.', formula_title='Hadamard Gate Equation', formula='H = (1 / √2) × [[1, 1], [1, -1]]', result_title='Resulting State', result='[0.5, 0.5, 0.5, 0.5]', amplitudes=[.5,.5,.5,.5]),
    dict(title='Oracle', description='The oracle marks the target by negating its amplitude. In this example the target is the third element, index 2 (|10⟩).\n\nA general oracle evaluates a predicate. Our simplified simulator directly marks a known index. This changes the phase but not the measurement probability yet.', formula_title='Oracle Function', formula='O|x⟩ = (-1)^f(x) |x⟩', result_title='Marked State', result='[0.5, 0.5, -0.5, 0.5]', amplitudes=[.5,.5,-.5,.5]),
    dict(title='Diffusion', description='Diffusion reflects amplitudes about their mean, amplifying the marked state while suppressing the others.\n\nThe H, X, controlled-phase, X, H sequence implements this reflection up to a global phase. X exchanges the |0⟩ and |1⟩ components; the controlled-phase gate negates the all-ones basis state. For four states and one target, one iteration is sufficient.', formula_title='Diffusion Steps', formula='H → X → Controlled-Z → X → H\nD = 2|s⟩⟨s| − I', result_title='Diffusion Result (up to global phase)', result='[0, 0, 1, 0]', amplitudes=[0,0,1,0]),
    dict(title='Measure', description='Measurement samples a computational basis state according to the squared magnitude of each amplitude. The register then collapses to the measured state.\n\nIn this ideal two-qubit example, index 2 is measured with probability 1. Larger searches generally require repeated Grover iterations and may have a nonzero failure probability.', formula_title='Measurement Probability', formula='P(x) = |aₓ|²', result_title='Measurement Result: |10⟩', result='[0, 0, 1, 0]', amplitudes=[0,0,1,0]),
]

class GroverPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.current_lesson = 0
        self.page = Page(self, 5, 3)
        self.page.pack(fill='both', expand=True)
        self.show_intro()

    def show_intro(self):
        self.page.clear_page()
        self.page.resize_grid(5, 3)
        self.current_lesson = 0
        self.page.add_label(0, 1, "Grover's Algorithm", 44, 'center', weight='bold')
        self.page.add_divider(0, 0, 3, 'sew')
        self.page.add_label(1, 0, 'Grover’s algorithm searches an unsorted collection using amplitude amplification. First, explore a guided example, then create your own search.', 24, 'center', columnspan=3)
        self.page.add_button(2, 1, 'Back', self.exit_grover, 'normal', 'w')
        self.page.add_button(2, 1, 'Next', self.build_lesson_ui, 'normal', 'e')

    def build_lesson_ui(self):
        self.page.clear_page()
        self.page.resize_grid(5, 1)

        for row in range(20):
            self.page.grid_rowconfigure(
                row, weight=0, minsize=0, pad=0
            )

        for col in range(5):
            self.page.grid_columnconfigure(
                col, weight=0, minsize=0, pad=0
            )

        self.page.grid_columnconfigure(0, weight=1)
        self.page.grid_rowconfigure(3, weight=1)
        header = ctk.CTkFrame(
            self.page,
            fg_color='transparent'
        )
        header.grid(
            row=0, column=0,
            sticky='ew', padx=24, pady=(16, 4)
        )

        ctk.CTkLabel(
            header,
            text="Grover's Algorithm Guided Example",
            font=ctk.CTkFont(size=28, weight='bold'),
            anchor='w'
        ).pack(fill='x')

        ctk.CTkLabel(
            header,
            text='Two-qubit search · 4 computational basis states',
            font=ctk.CTkFont(size=15),
            text_color='#939BB5',
            anchor='w'
        ).pack(fill='x', pady=(2, 0))

        self.page.add_divider(1, 0, 1, 'ew')
        self.step_indicator = StepIndicator(
            self.page,
            [lesson['title'] for lesson in LESSONS]
        )

        self.step_indicator.grid(
            row=2, column=0,
            sticky='ew',
            padx=24, pady=(12, 16)
        )

        self.content_frame = ctk.CTkFrame(
            self.page,
            fg_color='transparent'
        )

        self.content_frame.grid(
            row=3, column=0,
            sticky='nsew',
            padx=24, pady=(0, 10)
        )

        self.content_frame.grid_columnconfigure(
            0, weight=3, uniform='content'
        )
        self.content_frame.grid_columnconfigure(
            1, weight=2, uniform='content'
        )
        self.content_frame.grid_rowconfigure(0, weight=1)
        left = ctk.CTkScrollableFrame(
            self.content_frame,
            border_width=2,
            border_color='#30364A',
            fg_color='#0B1026',
            corner_radius=12
        )

        left.grid(
            row=0, column=0,
            sticky='nsew',
            padx=(0, 6)
        )

        left.grid_columnconfigure(0, weight=1)

        self.info_title = self.make_label(
        left, 0, 26, '#8855E8'
        )

        self.info_text = self.make_label(
            left, 1, 18
        )
        self.state_eq_frame = ctk.CTkFrame(
            left,
            border_width=1,
            border_color='#48327B',
            fg_color='#0B1026',
            corner_radius=10
        )

        self.state_eq_frame.grid(
            row=2, column=0,
            sticky='ew',
            padx=12, pady=(16, 12)
        )

        self.state_eq_frame.grid_columnconfigure(
            0, weight=1
        )

        self.formula_two = self.make_label(
            self.state_eq_frame, 0, 20, '#8855E8'
        )

        self.equation = self.make_label(
            self.state_eq_frame, 1, 18
        )

        self.result_title = self.make_label(
            self.state_eq_frame, 2, 20, '#8855E8'
        )

        self.result_array = self.make_label(
            self.state_eq_frame, 3, 20
        )
        self.qubit_count_frame = ctk.CTkFrame(
            self.content_frame,
            border_width=2,
            border_color='#48327B',
            fg_color='#0B1026',
            corner_radius=12
        )

        self.qubit_count_frame.grid(
            row=0, column=1,
            sticky='nsew',
            padx=(6, 0)
        )

        self.qubit_count_frame.grid_columnconfigure(
            0, weight=1
        )
        self.qubit_count_frame.grid_rowconfigure(
            1, weight=1
        )

        ctk.CTkLabel(
            self.qubit_count_frame,
            text='State Amplitudes',
            font=ctk.CTkFont(size=20, weight='bold')
        ).grid(
            row=0, column=0,
            sticky='w',
            padx=16, pady=(16, 4)
        )

        self.amp_graph = barGraph(
            self.qubit_count_frame
        )

        self.amp_graph.grid(
            row=1, column=0,
            sticky='nsew',
            padx=12, pady=12
        )
        footer = ctk.CTkFrame(
            self.page,
            fg_color='transparent'
        )

        footer.grid(
            row=4, column=0,
            sticky='ew',
            padx=24, pady=(4, 16)
        )

        footer.grid_columnconfigure(1, weight=1)

        self.back_button = ctk.CTkButton(
            footer,
            width=120,
            height=38,
            fg_color='#30364A',
            hover_color='#414963',
            command=self.previous_lesson
        )

        self.back_button.grid(
            row=0, column=0, sticky='w'
        )

        self.lesson_counter = ctk.CTkLabel(
            footer,
            text='',
            text_color='#939BB5',
            font=ctk.CTkFont(size=14)
        )

        self.lesson_counter.grid(
            row=0, column=1
        )

        self.next_button = ctk.CTkButton(
            footer,
            width=120,
            height=38,
            fg_color='#8855E8',
            hover_color='#7044C7',
            command=self.next_lesson
        )

        self.next_button.grid(
            row=0, column=2, sticky='e'
        )

        left.bind('<Configure>', self.resize_text)

        self.render_lesson(0)
    @staticmethod
    def make_label(parent, row, size, color='#E5E7EB'):
        label = ctk.CTkLabel(
            parent,
            text='',
            font=ctk.CTkFont(size=size),
            text_color=color,
            anchor='nw',
            justify='left',
            wraplength=360,
            height=0
        )

        label.grid(
            row=row,
            column=0,
            sticky='ew',
            padx=14,
            pady=(6, 4)
        )

        return label
    
    def resize_text(self, event):
        info_width = max(100, event.width - 40)
        equation_width = max(100, event.width - 70)

        for label in (
            self.info_title,
            self.info_text
        ):
            label.configure(wraplength=info_width)

        for label in (
            self.formula_two,
            self.equation,
            self.result_title,
            self.result_array
        ):
            label.configure(wraplength=equation_width)

    def render_lesson(self, index):
        if not 0 <= index < len(LESSONS):
            return
        self.current_lesson = index
        lesson = LESSONS[index]
        self.info_title.configure(text=f"Step {index + 1}: {lesson['title']}")
        self.info_text.configure(text=lesson['description'])
        self.formula_two.configure(text=lesson['formula_title'])
        self.equation.configure(text=lesson['formula'])
        self.result_title.configure(text=lesson['result_title'])
        self.result_array.configure(text=lesson['result'])
        self.step_indicator.set_step(index)
        self.amp_graph.update_graph(lesson['amplitudes'].copy())
        self.back_button.configure(text='Exit' if index == 0 else 'Back')
        self.next_button.configure(text='Try It Yourself' if index == len(LESSONS)-1 else 'Next')
        self.lesson_counter.configure(
            text=f'Lesson {index + 1} of {len(LESSONS)}'
        )

    def next_lesson(self):
        if self.current_lesson < len(LESSONS)-1:
            self.render_lesson(self.current_lesson+1)
        else:
            self.promptAlg()

    def previous_lesson(self):
        if self.current_lesson > 0:
            self.render_lesson(self.current_lesson-1)
        else:
            self.exit_grover()

    def exit_grover(self):
        self.show_intro()
        self.parent.show_page('menupage')


    def update_list_preview(self, event=None):

        # Clear previous preview
        for widget in self.preview_frame.winfo_children():
            widget.destroy()

        self.error_label.configure(text='')
        self.list_stats.configure(text='')

        raw = self.list_entry.get().strip()

        if not raw:
            self.runalgbutt.configure(state='disabled')
            return

        try:
            values = [
                int(value.strip())
                for value in raw.split(',')
            ]

        except ValueError:
            self.runalgbutt.configure(state='disabled')
            self.error_label.configure(
                text='Enter valid comma-separated integers.'
            )
            return

        if not 2 <= len(values) <= 8:
            self.runalgbutt.configure(state='disabled')
            self.error_label.configure(
                text='Enter between 2 and 8 elements.'
            )
            return

        try:
            target = int(self.target_entry.get())
        except ValueError:
            target = None

        # Calculate quantum search space
        num_qubits = (len(values) - 1).bit_length()
        num_states = 2 ** num_qubits

        # Pad unused computational basis states
        padded_list = values + [
            None
        ] * (num_states - len(values))

        for i, value in enumerate(padded_list):

            row = i // 4
            col = i % 4

            is_target = value is not None and value == target

            border = '#8855E8' if is_target else '#30364A'

            cell = ctk.CTkFrame(
                self.preview_frame,
                fg_color='#111830',
                border_width=2,
                border_color=border,
                corner_radius=10
            )

            cell.grid(
                row=row, column=col,
                sticky='nsew',
                padx=5, pady=5
            )

            # Index
            ctk.CTkLabel(
                cell,
                text=f'Index {i}',
                font=ctk.CTkFont(size=14),
                text_color='#939BB5'
            ).pack(pady=(10, 0))

            # Actual list value
            ctk.CTkLabel(
                cell,
                text=str(value) if value is not None else '—',
                font=ctk.CTkFont(size=30, weight='bold'),
                text_color='#8855E8' if is_target else '#E5E7EB'
            ).pack(pady=5)

            # Computational basis state
            ctk.CTkLabel(
                cell,
                text=f'|{i:0{num_qubits}b}⟩',
                font=ctk.CTkFont(size=18),
                text_color='#939BB5'
            ).pack(pady=(0, 10))
        if target is not None and target in values:
            self.search_list = padded_list
            self.target = target
            self.target_indices = [
                i for i, value in enumerate(values)
                if value == target
            ]
            self.num_qubits = num_qubits
            print('Case works')
            self.runalgbutt.configure(state='normal')
        else:
            self.runalgbutt.configure(state='disabled')
            print('No case')
        self.list_stats.configure(
            text=(
                f'Elements: {len(values)}     |     '
                f'Qubits: {num_qubits}     |     '
                f'Basis States: {num_states}'
            )
        )

        

    def promptAlg(self):
        self.page.clear_page()
        self.page.resize_grid(5, 1)
        for row in range(20):
            self.page.grid_rowconfigure(row, weight=0)
        for col in range(5):
            self.page.grid_columnconfigure(col, weight=0)
        self.page.grid_rowconfigure(2, weight=1)
        self.page.grid_columnconfigure(0, weight=1)
        self.page.add_label(
            0, 0, 'Try It Yourself', 44, 'center', weight='bold'    
        )
        self.page.add_divider(1, 0, 1, 'ew')
        config_frame = ctk.CTkFrame(
            self.page, fg_color='#0B1026', border_width=2,
            border_color='#30364A', corner_radius=12
        )
        config_frame.grid(
            row=2, column=0, 
            sticky='nsew', padx=30,
            pady=20
        )
        config_frame.grid_columnconfigure(0, weight=1)
        self.make_label(config_frame, 0, 24).configure(
            text='Search List'
        )

        self.list_entry = ctk.CTkEntry(
            config_frame,
            height=45,
            font=ctk.CTkFont(size=20),
            placeholder_text='12, 8, 4, 19, 7, 3'
        )

        self.list_entry.grid(
            row=1, column=0,
            sticky='ew',
            padx=20, pady=10
        )

        self.make_label(config_frame, 2, 16).configure(
            text='Enter up to 8 comma-separated integers.'
        )

        self.make_label(config_frame, 3, 24).configure(
            text='Target Value'
        )

        self.target_entry = ctk.CTkEntry(
            config_frame,
            height=45,
            font=ctk.CTkFont(size=20)
        )

        self.target_entry.grid(
            row=4, column=0,
            sticky='ew',
            padx=20, pady=10
        )

        self.error_label = ctk.CTkLabel(
            config_frame,
            text='',
            text_color='#FF5959'
        )

        self.error_label.grid(row=5, column=0)
        self.make_label(config_frame, 6, 24, '#8855E8').configure(
            text='Computational Basis States'
        )

        self.preview_frame = ctk.CTkFrame(
            config_frame,
            fg_color='transparent'
        )

        self.preview_frame.grid(
            row=7, column=0,
            sticky='ew',
            padx=20, pady=15
        )

        self.preview_frame.grid_columnconfigure(
            (0, 1, 2, 3), weight=1, uniform='states'
        )

        self.list_stats = ctk.CTkLabel(
            config_frame,
            text='',
            font=ctk.CTkFont(size=18),
            text_color='#939BB5'
        )

        self.list_stats.grid(
            row=8, column=0,
            sticky='w', padx=20, pady=10
        )

        footer = ctk.CTkFrame(
            self.page, fg_color='transparent'
        )

        footer.grid(
            row=3, column=0,
            sticky='ew', padx=30, pady=15
        )

        footer.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            footer,
            text='Back',
            command=None,
        ).grid(row=0, column=0)

        self.runalgbutt = ctk.CTkButton(
            footer,
            text='Run Algorithm',
            fg_color='#8855E8',
            command= lambda: self.runGroversHeader(),
            state='disabled'
        )

        self.runalgbutt.grid(row=0, column=2)

        self.list_entry.bind(
            '<KeyRelease>', self.update_list_preview
        )

        self.target_entry.bind(
            '<KeyRelease>', self.update_list_preview
        )

    def runGroversHeader(self):
        self.page.clear_page()
        self.page.resize_grid(3, 1)
        for row in range(5):
            self.page.grid_rowconfigure(row, weight=0)
        for col in range(1):
            self.page.grid_columnconfigure(col, weight=0)
        self.page.grid_rowconfigure(2, weight=1)
        self.page.grid_columnconfigure(0, weight=1)
        self.page.add_label(
            0, 0, 'Grover Runner', 44, 'center', weight='bold'    
        )
        self.page.add_divider(1, 0, 1, 'ew')
        graph_frame = ctk.CTkFrame(
            self.page, fg_color='#0B1026', border_width=2,
            border_color='#30364A', corner_radius=12
        )
        graph_frame.grid(
            row=2, column=0, sticky='nsew', padx=12, pady=12
        )
        graph_frame.grid_rowconfigure(0, weight=3)
        graph_frame.grid_rowconfigure(1, weight=1)
        graph_frame.grid_rowconfigure(2, weight=1)
        graph_frame.grid_columnconfigure(0, weight=1)
        amp_graph = barGraph(
            graph_frame
        )
        amp_graph.grid(
            row=0, column=0,
            sticky='nsew',
            padx=12, pady=12
        )
        circuit = Circuits.GroversAlg(self.num_qubits, self.target_indices[0] + 1)
        init_state = circuit.return_state()
        tot_iterations = circuit.return_iterations()
        amp_graph.update_graph(init_state)
        iteration_text = f'Iterations: 0/{tot_iterations}'
        iteration_label = add_label(
            graph_frame, 1, 0, iteration_text, 24, 'center'
        )

        def superposition():
            circuit.superposition()
            amp_graph.update_graph(circuit.return_state())
            iteration_label.configure(text='superposition')
            self.page.after(1000, lambda: oracle(1))

        def oracle(i):
            if i > tot_iterations:
                measurement()
                return
            circuit.one_step_oracle()
            amp_graph.update_graph(circuit.return_state())
            iteration_label.configure(text=f'Iterations: {i}/{tot_iterations} | Oracle')
            self.page.after(1000, lambda: diffusion(i))
        def diffusion(i):
            circuit.one_step_diffusion()
            amp_graph.update_graph(circuit.return_state())
            iteration_label.configure(text=f'Iterations: {i}/{tot_iterations} | Diffusion')
            self.page.after(1000, lambda: oracle(i + 1))
        def measurement():
            result = circuit.return_measurement()
            amp_graph.update_graph(circuit.return_state())
            iteration_label.configure(text=f'Found Index: {result} - Index Value: {self.search_list[int(result, 2)]}')
            
            self.page.after(3000, lambda: self.exit_grover())
        self.page.after(1000, superposition)

ShorsLesson = {
        'Initialize-P1': {
            'description': textwrap.dedent("""
                For Shor's algorithm we have to reserve both counting qubits and target bits
                which are both used for the eventual manipulation of the circuit. The first step
                is determing the amount of qubits needed to represent the integer involved. Which
                is found from the base-2 log of the composite number. For our example we will use
                the composite number 15' 
            """),
            'formula_title': 'Bit Length Equation',
            'formula': 't = ⌈log₂(N)⌉',
            'result_title': 'Our Example',
            'result': '⌈log₂(15)⌉ -> 4 qubits',
            'amplitudes': [0]
        },
        'Initialize-P2': {
            'description': textwrap.dedent("""
                Now we know how many counting qubits we need and the half the amount will also
                be reserved for the target bits. The last thing we need before starting is a
                random number lower than the selected composite number and greater than one,
                to act as a mod, this will create the factors. This chosen number will be
                refered to as a base or 'A', this 'A' must be lower by atleast 2 then the
                factor and is optimal if it isnt a coprime.
            """),
            'formula_title': 'Our Example',
            'formula': '1 < a < N, gcd(a, N) = 1',
            'result_title': 'The Set',
            'result': 'N=15, A=2',
            'amplitudes': [0]
        },
        'Not&Hads': {
            'description': textwrap.dedent("""
                From here we have to apply a not gate to the final qubit of the target registry
                this is done to ensure it isnt zero for multiplication. After this we apply a 
                Hadamard gate to each counting state, this is done so that a period can affectivly
                be applied across every represented exponent
            """),
            'formula_title': 'For the graph the first 4 are counting cols and the last 4 are targets',
            'formula': '',
            'result_title': 'Current State',
            'result': '[0, 0, 0.0625, 0.0625, 0, 0, 0, 0]',
            'amplitudes': [0, 0, 0.0625, 0.0625, 0, 0, 0, 0]
        },
        'Controlled Multiplicity': {
            'description': textwrap.dedent("""
                Controlled multiplicity essentially applies a period to the counting qubits which 
                can later be extracted to from a factor. The way it works is by using the distance 
                between a starting qubit and a iteration of the other qubits. It essentially moves 
                the amplitudes around without changing their values which creates a relationship 
                between the counting and target registries.
            """),
            'formula_title': 'Multiple Calculation',
            'formula': "2 ** (tot_counting_q - q) for q in range(tot_counting_q)",
            'result_title': 'Controlled Multiplicity EQ',
            'result': 'Uₐ|c⟩|y⟩ → |c⟩|aᶜy mod N⟩',
            'amplitudes': [0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625, 0.0625]
        },
        'Inverse QFT': {
            'description': textwrap.dedent("""
                The inverse quantum fourier tranformation (IQFT) extracts the previously encoded 
                periodic information. This is done through a series of H-gates, Controlled phase
                rotation, and Swap gates that are applied to the counting qubits registries.
                The resultant is the probabilities essentially concentrating among certain
                amplitudes. For this example we will show the full state on the bargraph
            """),
            'formula_title': 'IQFT EQ',
            'formula': 'QFT⁻¹|x⟩ = (1/√M) Σₖ e⁻²πⁱˣᵏ/ᴹ |k⟩',
            'result_title': 'Current State',
            'result': '[a0=0.25, a4=0.25, a8=0.25, a12=0.25]',
            'amplitudes': [
                0.25, 0, 0, 0, 
                0.25, 0, 0, 0,
                0.25, 0, 0, 0,
                0.25, 0, 0, 0
            ]
        },
        'Measurement': {
            'description': textwrap.dedent("""
                This phase is quite simple and similiar to the measure section in Grovers.
                We first need to turn the amplitudes into probabilitys which is the  squared 
                magnitudes of the amplitudes. This also should add up to one so we apply a
                case to ensure this is met. After this we just choose a random iteration and
                take the phase of it which comes in a decimal form that can be translated
                into a fraction. The denominator of that fraction is a candidate for the factor
                of the chosen number. Once you have one factor its simple to find the other one.
            """),
            'formula_title': 'Prob EQ',
            'formula': 'φ = k/2ᶜ, where k ∼ P(k) = Σᵧ |αₖᵧ|²',
            'result_title': 'GCF Equations',
            'result': 'gcd(aʳ⁄² −/+ 1, N) -> (3, 5)',
            'amplitudes': [0]
        }                       
}

lesson_indexs = [
    'Initialize-P1', 'Initialize-P2', 'Not&Hads',
    'Controlled Multiplicity', 'Inverse QFT', 'Measurement'
]

class ShorsSelection(ctk.CTkFrame):

    def __init__(self, parent, on_select, on_back):
        super().__init__(parent, fg_color="transparent")

        self.on_select = on_select
        self.on_back = on_back

        self.numbers = [
            (21, "Beginner"),
            (33, "Intermediate"),
            (35, "Intermediate"),
            (55, "Intermediate"),
            (77, "Advanced"),
            (221, 'Advanced')
        ]

        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure((2, 3), weight=1)

        self.build_page()

    def build_page(self):

        title = ctk.CTkLabel(
            self,
            text="Shor's Algorithm",
            font=ctk.CTkFont(size=32, weight="bold")
        )

        title.grid(
            row=0, column=0, columnspan=3,
            padx=20, pady=(20, 5), sticky="w"
        )

        description = ctk.CTkLabel(
            self,
            text="Select a composite integer to begin factorization.",
            font=ctk.CTkFont(size=16),
            text_color="#939BB5"
        )

        description.grid(
            row=1, column=0, columnspan=3,
            padx=20, pady=(0, 20), sticky="w"
        )

        for i, (number, difficulty) in enumerate(self.numbers):

            row = 2 + i // 3
            column = i % 3

            self.create_tile(
                number, difficulty, row, column
            )

        back_button = ctk.CTkButton(
            self,
            text="Back",
            fg_color="#30364A",
            hover_color="#414963",
            height=40,
            command=self.on_back
        )

        back_button.grid(
            row=4, column=0,
            padx=15, pady=20, sticky="w"
        )

    def create_tile(self, number, difficulty, row, column):

        target = (number - 1).bit_length()
        total_qubits = target * 3

        colors = {
            "Beginner": "#78D6A3",
            "Intermediate": "#E4BE75",
            "Advanced": "#FF7979"
        }

        tile = ctk.CTkFrame(
            self,
            fg_color="#0B1026",
            border_color="#30364A",
            border_width=2,
            corner_radius=12
        )

        tile.grid(
            row=row, column=column,
            padx=10, pady=10,
            sticky="nsew"
        )

        tile.grid_columnconfigure(0, weight=1)
        tile.grid_rowconfigure(1, weight=1)

        header = ctk.CTkLabel(
            tile,
            text="N =",
            font=ctk.CTkFont(size=14),
            text_color="#939BB5"
        )

        header.grid(
            row=0, column=0,
            padx=15, pady=(12, 0), sticky="w"
        )

        number_label = ctk.CTkLabel(
            tile,
            text=str(number),
            font=ctk.CTkFont(size=48, weight="bold")
        )

        number_label.grid(
            row=1, column=0,
            padx=20, pady=15
        )

        separator = ctk.CTkFrame(
            tile,
            height=2,
            fg_color="#30364A"
        )

        separator.grid(
            row=2, column=0,
            padx=20, pady=5, sticky="ew"
        )

        qubit_label = ctk.CTkLabel(
            tile,
            text=f"{total_qubits} Qubits",
            font=ctk.CTkFont(size=16),
            text_color="#939BB5"
        )

        qubit_label.grid(
            row=3, column=0, pady=(5, 0)
        )

        difficulty_label = ctk.CTkLabel(
            tile,
            text=difficulty,
            font=ctk.CTkFont(size=14),
            text_color=colors[difficulty]
        )

        difficulty_label.grid(
            row=4, column=0, pady=(0, 15)
        )

        # Hover effects
        def on_enter(event):
            tile.configure(
                fg_color="#151B35",
                border_color="#8855E8"
            )

        def on_leave(event):
            x, y = tile.winfo_pointerxy()

            inside = (
                tile.winfo_rootx() <= x
                < tile.winfo_rootx() + tile.winfo_width()
                and
                tile.winfo_rooty() <= y
                < tile.winfo_rooty() + tile.winfo_height()
            )

            if not inside:
                tile.configure(
                    fg_color="#0B1026",
                    border_color="#30364A"
                )

        def on_click(event):
            self.on_select(number)

        # Make the entire tile clickable,
        # including its child widgets.
        for widget in [tile, *tile.winfo_children()]:

            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)

class ShorsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.current_lesson_index = 0
        self.current_lesson = lesson_indexs[0]
        self.page = Page(self, 5, 3)
        self.page.pack(fill='both', expand=True)
        self.show_intro()

    def show_intro(self):
        self.page.clear_page()
        self.page.resize_grid(5, 3)
        self.current_lesson = 0
        self.page.add_label(0, 1, "Shor's Algorithm", 44, 'center', weight='bold')
        self.page.add_divider(0, 0, 3, 'sew')
        self.page.add_label(1, 0, "Shor's uses periodic encoding to extract factors for most composite numbers. First, explore a guided example, then choose your own factor.", 24, 'center', columnspan=3)
        self.page.add_button(2, 1, 'Back', self.exit_shors, 'normal', 'w')
        self.page.add_button(2, 2, 'Next', self.build_lesson_ui, 'normal', 'e')

    def build_lesson_ui(self):
        self.page.clear_page()
        self.page.resize_grid(5, 1)
        for row in range(20):
            self.page.grid_rowconfigure(
                row, weight=0, minsize=0, pad=0
        )
        for col in range(5):
            self.page.grid_columnconfigure(
                col, weight=0, minsize=0, pad=0
        )
        self.page.grid_columnconfigure(0, weight=1)
        self.page.grid_rowconfigure(3, weight=1)
        header = ctk.CTkFrame(
            self.page,
            fg_color='transparent'
        )
        header.grid(
            row=0, column=0, 
            sticky='ew', padx=24, pady=(16,4)
        )
        ctk.CTkLabel(
            header, text="Shor's Algorithm Guided Example",
            font=ctk.CTkFont(size=28, weight='bold'), anchor='w'
        ).pack(fill='x')
        ctk.CTkLabel(
            header,
            text='Composite # - 15',
            font=ctk.CTkFont(size=15),
            text_color='#939BB5',
            anchor='w'
        ).pack(fill='x', pady=(2, 0))
        self.page.add_divider(1, 0, 1, 'ew')
        self.step_indicator = StepIndicator(
            self.page,
            list(ShorsLesson.keys())
        )
        self.step_indicator.grid(
            row=2, column=0, sticky='ew',
            padx=24, pady=(12, 16)
        )
        self.content_frame = ctk.CTkFrame(
            self.page, fg_color='transparent'
        )
        self.content_frame.grid(
            row=3, column=0, sticky='nsew', padx=25, pady=(0, 12)
        )
        self.content_frame.grid_columnconfigure(
            0, weight=3, uniform='content'
        )
        self.content_frame.grid_columnconfigure(
            1, weight=2, uniform='content'
        )
        self.content_frame.grid_rowconfigure(0, weight=1)
        left = ctk.CTkScrollableFrame(
            self.content_frame, border_width=2,
            border_color='#30364A', fg_color='#0B1026',
            corner_radius=12
        )
        left.grid(
            row=0, column=0, sticky='nsew', padx=(0,6)
        )
        left.grid_columnconfigure(0, weight=1)
        self.info_title = self.make_label(
            left, 0, 26, '#8855E8'
        )
        self.info_text = self.make_label(
            left, 1, 18
        )
        self.state_eq_frame = ctk.CTkFrame(
            left, border_width=1, border_color='#48327B',
            fg_color='#0B1026', corner_radius=10
        )
        self.state_eq_frame.grid(
            row=2, column=0,
            sticky='ew',
            padx=14, pady=(10, 14)
        )

        self.state_eq_frame.grid_columnconfigure(0, weight=1)
        self.formula_two = self.make_label(
            self.state_eq_frame, 0, 20, '#8855E8'
        )
        self.equation = self.make_label(
            self.state_eq_frame, 1, 18
        )
        self.result_title = self.make_label(
            self.state_eq_frame, 2, 20, '#8855E8'
        )
        self.result_array = self.make_label(
            self.state_eq_frame, 3, 20
        )
        self.qubit_count_frame = ctk.CTkFrame(
            self.content_frame, border_width=2, border_color='#48327B',
            fg_color='#0B1026', corner_radius=12
        )
        self.qubit_count_frame.grid(
            row=0, column=1,
            sticky='nsew', padx=(6,0)
        )
        self.qubit_count_frame.grid_columnconfigure(
            0, weight=1
        )
        self.qubit_count_frame.grid_rowconfigure(
            1, weight=1
        )
        ctk.CTkLabel(
            self.qubit_count_frame, text='State Amplitudes',
            font=ctk.CTkFont(size=20, weight='bold')
        ).grid(
            row=0, column=0, sticky='w', padx=16, pady=(16, 4)
        )
        self.amp_graph = barGraph(
            self.qubit_count_frame
        )
        self.amp_graph.grid(
            row=1, column=0, sticky='nsew', padx=12, pady=12
        )
        footer = ctk.CTkFrame(
            self.page, fg_color='transparent'
        )
        footer.grid(
            row=4, column=0, sticky='ew', padx=24, pady=(4, 16)
        )
        footer.grid_columnconfigure(1, weight=1)
        self.back_button = ctk.CTkButton(
            footer, width=120, height=38, fg_color='#30364A', hover_color='#414963',
            command=self.previous_lesson
        )
        self.back_button.grid(
            row=0, column=0, sticky='w'
        )
        self.lesson_counter = ctk.CTkLabel(
            footer, text='', text_color='#939BB5',
            font=ctk.CTkFont(size=14)
        )
        self.lesson_counter.grid(
            row=0, column=1
        )

        self.next_button = ctk.CTkButton(
            footer,
            width=120,
            height=38,
            fg_color='#8855E8',
            hover_color='#7044C7',
            command=self.next_lesson
        )

        self.next_button.grid(
            row=0, column=2, sticky='e'
        )

        left.bind('<Configure>', self.resize_text)

        self.render_lesson(0)

    @staticmethod
    def make_label(parent, row, size, color='#E5E7EB'):
        label = ctk.CTkLabel(
            parent, text='', 
            font=ctk.CTkFont(size=size),
            text_color=color, anchor='nw',
            justify='left', wraplength=360, height=0
        )
        label.grid(
            row=row, column=0, sticky='ew', padx=14, pady=(6, 4)
        )
        return label

    def resize_text(self, event):
        info_width = max(100, event.width - 40)
        equation_width = max(100, event.width - 70)
        for label in (
            self.info_title, self.info_text
        ):
            label.configure(wraplength=info_width)

        for label in (
            self.formula_two, self.equation, self.result_title, self.result_array
        ):
            label.configure(wraplength=equation_width)

    def render_lesson(self, index):
        if not 0 <= index < len(ShorsLesson):
            return
        self.current_lesson = lesson_indexs[index]
        self.current_lesson_index = index
        lesson = ShorsLesson[self.current_lesson]
        self.info_title.configure(text=f"Step {index+1}: {self.current_lesson}")
        self.info_text.configure(text=lesson['description'])
        self.formula_two.configure(text=lesson['formula_title'])
        self.equation.configure(text=lesson['formula'])
        self.result_title.configure(text=lesson['result_title'])
        self.result_array.configure(text=lesson['result'])
        self.step_indicator.set_step(index)
        self.amp_graph.update_graph(lesson['amplitudes'].copy())
        self.back_button.configure(text='Exit' if index == 0 else 'Back')
        self.next_button.configure(text='Try It Yourself' if index == len(ShorsLesson)-1 else 'Next')
        self.lesson_counter.configure(
            text=f'Lesson {index + 1} of {len(ShorsLesson)}'
        )

    def next_lesson(self):
        if self.current_lesson_index < len(ShorsLesson)-1:
            self.render_lesson(self.current_lesson_index+1)
        else:
            self.open_shors()

    def previous_lesson(self):
        if self.current_lesson_index > 0:
            self.render_lesson(self.current_lesson_index-1)
        else:
            self.exit_shors()

    def exit_shors(self):
        self.show_intro()
        self.parent.show_page('menupage')        

    def open_shors(self):

        self.page.clear_page()
        self.page.resize_grid(1, 1)

        for row in range(20):
            self.page.grid_rowconfigure(
                row, weight=0, minsize=0, pad=0
            )

        for col in range(5):
            self.page.grid_columnconfigure(
                col, weight=0, minsize=0, pad=0
            )

        self.page.grid_columnconfigure(0, weight=1)
        self.page.grid_rowconfigure(0, weight=1)

        selection = ShorsSelection(
            self.page,
            on_select=self.start_shors,
            on_back=self.exit_shors
        )

        selection.grid(
            row=0, column=0,
            sticky="nsew"
        )




    def start_shors(self, N):
        self.N = N
        self.target = (N - 1).bit_length()
        self.counting_q = self.target * 2
        self.total_qubits = self.target + self.counting_q
        total_iterations = 15
        current_iteration = 0
        delay = 500
        results = []
        after_id = None
        cancelled = False
        self.page.clear_page()
        self.page.resize_grid(4, 1)
        for row in range(20):
            self.page.grid_rowconfigure(
                row, weight=0, minsize=0, pad=0
            )
        for col in range(5):
            self.page.grid_columnconfigure(
                col, weight=0, minsize=0, pad=0
            )
        self.page.grid_rowconfigure(2, weight=1)
        self.page.grid_columnconfigure(0, weight=1)
        header = ctk.CTkFrame(
            self.page, fg_color='transparent'
        )
        header.grid(
            row=0, column=0, sticky='ew',
            padx=24, pady=(16, 4)
        )
        ctk.CTkLabel(
            header,
            text="Shor's Algorithm Runner",
            font=ctk.CTkFont(size=28, weight='bold'),
            anchor='w'
        ).pack(fill='x')
        ctk.CTkLabel(
            header,
            text=(
                f'Composite # - {N}  |  '
                f'Counting: {self.counting_q}  |  '
                f'Target: {self.target}  |  '
                f'Total: {self.total_qubits} Qubits'
            ),
            font=ctk.CTkFont(size=15),
            text_color='#939BB5',
            anchor='w'
        ).pack(fill='x', pady=(2, 0))
        self.page.add_divider(1, 0, 1, 'ew')
        graph_frame = ctk.CTkFrame(
            self.page,
            fg_color='#0B1026',
            border_width=2,
            border_color='#30364A',
            corner_radius=12
        )

        graph_frame.grid(
            row=2, column=0,
            sticky='nsew',
            padx=24, pady=12
        )

        graph_frame.grid_columnconfigure(0, weight=1)
        graph_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            graph_frame,
            text='Counting Register Probabilities',
            font=ctk.CTkFont(size=20, weight='bold')
        ).grid(
            row=0, column=0,
            sticky='w', padx=16, pady=(16, 4)
        )

        amp_graph = barGraph(graph_frame)

        amp_graph.grid(
            row=1, column=0,
            sticky='nsew',
            padx=12, pady=12
        )
        iteration_label = ctk.CTkLabel(
            graph_frame,
            text=f'Iterations: 0/{total_iterations}',
            font=ctk.CTkFont(size=20)
        )

        iteration_label.grid(
            row=2, column=0, pady=(8, 4)
        )

        progress_bar = ctk.CTkProgressBar(
            graph_frame,
            fg_color='#30364A',
            progress_color='#8855E8',
            height=8,
            corner_radius=4
        )

        progress_bar.grid(
            row=3, column=0,
            sticky='ew', padx=24, pady=8
        )

        progress_bar.set(0)

        section_label = ctk.CTkLabel(
            graph_frame,
            text='Initializing Circuit',
            font=ctk.CTkFont(size=22, weight='bold'),
            text_color='#8855E8'
        )

        section_label.grid(
            row=4, column=0, pady=(8, 4)
        )

        result_label = ctk.CTkLabel(
            graph_frame,
            text='Awaiting measurement...',
            font=ctk.CTkFont(size=15),
            text_color='#939BB5',
            wraplength=600
        )

        result_label.grid(
            row=5, column=0, pady=(0, 16)
        )
        footer = ctk.CTkFrame(
            self.page, fg_color='transparent'
        )

        footer.grid(
            row=3, column=0,
            sticky='ew', padx=24, pady=(4, 16)
        )

        footer.grid_columnconfigure(1, weight=1)

        status_label = ctk.CTkLabel(
            footer,
            text='Initializing',
            text_color='#939BB5'
        )

        status_label.grid(row=0, column=1)

        def cancel():
            nonlocal cancelled, after_id

            cancelled = True

            if after_id is not None:
                self.page.after_cancel(after_id)
                after_id = None

            self.open_shors()

        back_button = ctk.CTkButton(
            footer,
            text='Cancel',
            width=120,
            height=38,
            fg_color='#30364A',
            hover_color='#414963',
            command=cancel
        )

        back_button.grid(row=0, column=0)
        try:
            circuit = Circuits.ShorsAlg(
                self.counting_q,
                N,
                self.target
            )

        except Exception as error:
            section_label.configure(
                text='Initialization Failed',
                text_color='#FF5959'
            )

            result_label.configure(text=str(error))
            status_label.configure(text='Error')
            back_button.configure(text='Back')
            return

        stages = [
            ('NOT Gate', circuit.not_gate),
            ('Superposition', circuit.superposition),
            ('Controlled Multiplicity',
             circuit.apply_controlled_multiplicity),
            ('Inverse QFT', circuit.apply_inverse_qft),
            ('Measurement', circuit.measurement),
            ('Resetting State', circuit.reset_state)
        ]

        total_stages = total_iterations * len(stages)
        def update_graph():

            state = np.asarray(circuit.return_state())

            state = state.reshape(
                2 ** self.counting_q,
                2 ** self.target
            )


            counting_probs = np.sum(
                np.abs(state) ** 2,
                axis=1
            )

            max_bars = 256

            if counting_probs.size > max_bars:

                counting_probs = counting_probs.reshape(
                    max_bars, -1
                ).sum(axis=1)

            amp_graph.update_graph(counting_probs)
        def schedule(callback, *args):
            nonlocal after_id

            if not cancelled:
                after_id = self.page.after(
                    delay, callback, *args
                )


        def start_iteration():
            nonlocal current_iteration, after_id

            after_id = None

            if cancelled:
                return

            if current_iteration >= total_iterations:
                finish()
                return

            current_iteration += 1

            iteration_label.configure(
                text=(
                    f'Iterations: '
                    f'{current_iteration}/{total_iterations}'
                )
            )
            circuit.choose_a()
            run_stage(0)
        def run_stage(index):
            nonlocal after_id

            after_id = None

            if cancelled:
                return

            if index >= len(stages):
                start_iteration()
                return

            name, operation = stages[index]

            try:
                section_label.configure(text=name)

                result = operation()

                if name == 'Measurement':

                    results.append(result)

                    result_label.configure(
                        text=f'Last Measurement: {result}'
                    )

                update_graph()

                completed = (
                    (current_iteration - 1) * len(stages)
                    + index + 1
                )

                progress_bar.set(
                    completed / total_stages
                )

                status_label.configure(
                    text=f'{completed / total_stages:.1%} Complete'
                )

                schedule(run_stage, index + 1)

            except Exception as error:

                section_label.configure(
                    text='Simulation Error',
                    text_color='#FF5959'
                )

                result_label.configure(text=str(error))
                status_label.configure(text='Failed')
                back_button.configure(text='Back')

                print(error)
        def finish():

            progress_bar.set(1)

            section_label.configure(
                text='Simulation Complete',
                text_color='#78D6A3'
            )

            status_label.configure(text='100% Complete')
            back_button.configure(text='Back')

            self.shors_results = results.copy()

            frequencies = Counter(
                str(result) for result in results
            )

            summary = '  |  '.join(
                f'{phase}: {count}x'
                for phase, count in frequencies.most_common()
            )

            result_label.configure(
                text=f'Measurements\n{summary}'
            )

            print('Shor Results:', results)
        try:
            update_graph()
            status_label.configure(text='Running')
            schedule(start_iteration)

        except Exception as error:
            section_label.configure(
                text='Graph Initialization Failed',
                text_color='#FF5959'
            )

            result_label.configure(text=str(error))
            status_label.configure(text='Failed')
            back_button.configure(text='Back')
     
