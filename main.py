import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Tuple

from traffic_logic import DIRECTIONS, TimingResult, TrafficCalculator


INK = "#17202a"
MUTED = "#64748b"
PAPER = "#f6f8fb"
CARD = "#ffffff"
NAVY = "#0f2742"
BLUE = "#2563eb"
BLUE_DARK = "#1d4ed8"
LINE = "#d9e2ec"
GREEN = "#16803c"
RED = "#b42318"


class AdaptiveTrafficApp(tk.Tk):
    """Tkinter desktop interface for the prototype."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Adaptive Traffic Light Timing Prototype")
        self.geometry("1240x820")
        self.minsize(1060, 720)
        self.configure(bg=NAVY)

        self.calculator = TrafficCalculator()
        self.input_vars = {direction: tk.StringVar(value="") for direction in DIRECTIONS}
        self.results: Tuple[TimingResult, TimingResult] | None = None
        self.sample_scenarios = {
            "Off-peak": {"North": 55, "South": 50, "East": 48, "West": 52},
            "AM inbound peak": {"North": 165, "South": 45, "East": 40, "West": 45},
            "East-West peak": {"North": 30, "South": 30, "East": 135, "West": 150},
        }

        self._configure_style()
        self._build_layout()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Sidebar.TFrame", background=NAVY)
        style.configure("Main.TFrame", background=PAPER)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("Title.TLabel", background=NAVY, foreground="#ffffff", font=("Segoe UI", 19, "bold"))
        style.configure("SubTitle.TLabel", background=NAVY, foreground="#c8d5e3", font=("Segoe UI", 10))
        style.configure("Heading.TLabel", background=CARD, foreground=INK, font=("Segoe UI", 15, "bold"))
        style.configure("SmallHeading.TLabel", background=CARD, foreground=INK, font=("Segoe UI", 11, "bold"))
        style.configure("Text.TLabel", background=CARD, foreground="#334155", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("TEntry", padding=9, font=("Segoe UI", 10))
        style.configure("TNotebook", background=PAPER, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(20, 10))

    def _build_layout(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=292)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        ttk.Label(sidebar, text="Adaptive\nTraffic Light\nPrototype", style="Title.TLabel", justify="left").pack(
            anchor="w", padx=26, pady=(34, 8)
        )
        ttk.Label(
            sidebar,
            text="One busy road junction in Lusaka\n5-minute counts converted to a signal cycle",
            style="SubTitle.TLabel",
            justify="left",
        ).pack(anchor="w", padx=26)

        info = tk.Frame(sidebar, bg="#183556", padx=18, pady=18)
        info.pack(fill="x", padx=22, pady=28)
        tk.Label(info, text="Prototype Limits", bg="#183556", fg="#ffffff", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(
            info,
            text="No live cameras\nNo physical sensors\nNo real traffic control\nNo city-wide system",
            bg="#183556",
            fg="#d7e3ef",
            font=("Segoe UI", 10),
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        assumptions = tk.Frame(sidebar, bg="#0b1f35", padx=18, pady=16)
        assumptions.pack(fill="x", padx=22)
        tk.Label(assumptions, text="Model Assumptions", bg="#0b1f35", fg="#ffffff", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(
            assumptions,
            text="5-minute counts\n120-second cycle\n2 lanes per approach\n2s start-up lost time",
            bg="#0b1f35",
            fg="#c8d5e3",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        users = tk.Frame(sidebar, bg="#17304d", padx=18, pady=16)
        users.pack(fill="x", padx=22, pady=(18, 0))
        tk.Label(users, text="Intended User", bg="#17304d", fg="#ffffff", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(
            users,
            text="Student tester\nSupervisor demonstration\nFuture planning support",
            bg="#17304d",
            fg="#d7e3ef",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        main = ttk.Frame(self, style="Main.TFrame")
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        header = tk.Frame(main, bg=PAPER, padx=30, pady=20)
        header.grid(row=0, column=0, sticky="ew")
        tk.Label(
            header,
            text="Design and Development of an Adaptive Traffic Light Timing Prototype",
            bg=PAPER,
            fg=INK,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Enter realistic 5-minute traffic counts, then compare fixed timing and adaptive timing.",
            bg=PAPER,
            fg=MUTED,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        self.tabs = ttk.Notebook(main)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 26))

        self.input_tab = ttk.Frame(self.tabs, style="Main.TFrame")
        self.results_tab = ttk.Frame(self.tabs, style="Main.TFrame")
        self.help_tab = ttk.Frame(self.tabs, style="Main.TFrame")

        self.tabs.add(self.input_tab, text="Input")
        self.tabs.add(self.results_tab, text="Results")
        self.tabs.add(self.help_tab, text="Help")

        self._build_input_tab()
        self._build_results_tab()
        self._build_help_tab()

    def _card(self, parent: tk.Widget, row: int, column: int, **grid_options) -> ttk.Frame:
        card = ttk.Frame(parent, style="Card.TFrame", padding=22)
        card.grid(row=row, column=column, sticky="nsew", padx=10, pady=10, **grid_options)
        return card

    def _build_input_tab(self) -> None:
        self.input_tab.columnconfigure(0, weight=1)
        self.input_tab.columnconfigure(1, weight=1)
        self.input_tab.rowconfigure(0, weight=1)

        card = self._card(self.input_tab, 0, 0)
        ttk.Label(card, text="Traffic Count Input", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text="A student tester or traffic observer manually counts vehicles for 5 minutes, then enters the totals here. Use whole numbers from 0 to 250.",
            style="Text.TLabel",
            wraplength=430,
        ).pack(anchor="w", pady=(6, 18))

        for direction in DIRECTIONS:
            row = tk.Frame(card, bg=CARD)
            row.pack(fill="x", pady=7)
            tk.Label(row, text=direction, bg=CARD, fg="#334155", font=("Segoe UI", 11, "bold"), width=11, anchor="w").pack(side="left")
            ttk.Entry(row, textvariable=self.input_vars[direction], width=24).pack(side="left", padx=(16, 0))

        sample_frame = tk.Frame(card, bg=CARD)
        sample_frame.pack(fill="x", pady=(18, 0))
        tk.Label(sample_frame, text="Sample data", bg=CARD, fg=INK, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        sample_buttons = tk.Frame(sample_frame, bg=CARD)
        sample_buttons.pack(anchor="w", pady=(8, 0))
        for scenario_name, scenario_values in self.sample_scenarios.items():
            tk.Button(
                sample_buttons,
                text=scenario_name,
                command=lambda values=scenario_values: self.load_sample(values),
                bg="#eef4fb",
                fg=INK,
                activebackground="#dcebf8",
                bd=0,
                padx=13,
                pady=8,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

        count_note = tk.Frame(card, bg="#f8fafc", highlightbackground=LINE, highlightthickness=1, padx=14, pady=12)
        count_note.pack(fill="x", pady=(18, 0))
        tk.Label(count_note, text="Who counts the cars?", bg="#f8fafc", fg=INK, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(
            count_note,
            text="In this prototype, a student tester or traffic observer counts manually from a safe position. A future real system could use approved sensors or cameras.",
            bg="#f8fafc",
            fg="#334155",
            font=("Segoe UI", 9),
            justify="left",
            wraplength=410,
        ).pack(anchor="w", pady=(5, 0))

        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(fill="x", pady=(26, 0))
        tk.Button(
            buttons,
            text="Run Comparison",
            command=self.run_comparison,
            bg=BLUE,
            fg="white",
            activebackground=BLUE_DARK,
            activeforeground="white",
            bd=0,
            padx=24,
            pady=13,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side="left")
        tk.Button(
            buttons,
            text="Reset",
            command=self.reset_inputs,
            bg="#e2e8f0",
            fg=INK,
            activebackground="#cbd5e1",
            bd=0,
            padx=24,
            pady=13,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side="left", padx=12)

        preview = self._card(self.input_tab, 0, 1)
        ttk.Label(preview, text="Junction Model", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            preview,
            text="The model compares one full signal cycle using converted arrivals from the 5-minute count.",
            style="Muted.TLabel",
            wraplength=430,
        ).pack(anchor="w", pady=(4, 10))
        canvas = tk.Canvas(preview, width=430, height=360, bg=CARD, highlightthickness=0)
        canvas.pack(pady=8)
        self._draw_junction(canvas)

    def _draw_junction(self, canvas: tk.Canvas) -> None:
        canvas.create_rectangle(165, 0, 265, 360, fill="#475569", outline="")
        canvas.create_rectangle(0, 130, 430, 230, fill="#475569", outline="")
        canvas.create_rectangle(165, 130, 265, 230, fill="#334155", outline="")
        canvas.create_line(215, 0, 215, 130, fill=PAPER, dash=(10, 8), width=3)
        canvas.create_line(215, 230, 215, 360, fill=PAPER, dash=(10, 8), width=3)
        canvas.create_line(0, 180, 165, 180, fill=PAPER, dash=(10, 8), width=3)
        canvas.create_line(265, 180, 430, 180, fill=PAPER, dash=(10, 8), width=3)

        labels = [("North", 215, 25), ("South", 215, 335), ("West", 44, 180), ("East", 388, 180)]
        for text, x, y in labels:
            canvas.create_text(x, y, text=text, fill=INK, font=("Segoe UI", 10, "bold"))
        for x, y in [(155, 120), (275, 240), (155, 240), (275, 120)]:
            canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill="#22c55e", outline="#14532d")

    def _make_scrollable(self, parent: tk.Widget, canvas_attribute: str | None = None) -> ttk.Frame:
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        canvas = tk.Canvas(parent, bg=PAPER, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        content = ttk.Frame(canvas, style="Main.TFrame")

        content.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(window_id, width=event.width))
        canvas.bind("<Enter>", lambda event: canvas.bind_all("<MouseWheel>", lambda wheel: canvas.yview_scroll(int(-1 * (wheel.delta / 120)), "units")))
        canvas.bind("<Leave>", lambda event: canvas.unbind_all("<MouseWheel>"))
        if canvas_attribute:
            setattr(self, canvas_attribute, canvas)
        return content

    def _build_results_tab(self) -> None:
        self.results_content = self._make_scrollable(self.results_tab, "results_canvas")
        self.results_content.columnconfigure(0, weight=1)
        self.summary_frame = self._card(self.results_content, 0, 0)
        self.green_frame = self._card(self.results_content, 1, 0)
        self.chart_frame = self._card(self.results_content, 2, 0)
        self._show_empty_results()

    def _wrapped_label(
        self,
        parent: tk.Widget,
        text: str,
        font: tuple[str, int] | tuple[str, int, str] = ("Segoe UI", 10),
        fg: str = "#334155",
        pady: tuple[int, int] = (0, 0),
    ) -> tk.Label:
        label = tk.Label(parent, text=text, bg=CARD, fg=fg, justify="left", anchor="w", font=font)
        label.pack(fill="x", pady=pady)
        parent.bind("<Configure>", lambda event: label.configure(wraplength=max(260, event.width - 34)), add="+")
        return label

    def _help_step(self, parent: tk.Widget, number: int, text: str) -> None:
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=5)
        badge = tk.Label(
            row,
            text=str(number),
            bg=BLUE,
            fg="#ffffff",
            width=3,
            font=("Segoe UI", 9, "bold"),
        )
        badge.pack(side="left", anchor="n", padx=(0, 12), pady=2)
        label = tk.Label(row, text=text, bg=CARD, fg="#334155", justify="left", anchor="w", font=("Segoe UI", 10))
        label.pack(side="left", fill="x", expand=True)
        row.bind("<Configure>", lambda event: label.configure(wraplength=max(240, event.width - 70)), add="+")

    def _build_help_tab(self) -> None:
        self.help_content = self._make_scrollable(self.help_tab, "help_canvas")
        self.help_content.columnconfigure(0, weight=1)

        intro = self._card(self.help_content, 0, 0)
        ttk.Label(intro, text="Help and User Guide", style="Heading.TLabel").pack(anchor="w")
        self._wrapped_label(
            intro,
            "Use this screen during practice or during the demonstration if you need a quick reminder. "
            "The project is a safe software prototype for a student tester, supervisor demonstration, and future planning support.",
            font=("Segoe UI", 10),
            fg=MUTED,
            pady=(6, 0),
        )

        steps = self._card(self.help_content, 1, 0)
        ttk.Label(steps, text="Step-by-Step Use", style="Heading.TLabel").pack(anchor="w", pady=(0, 8))
        for number, text in [
            (1, "Open the Input screen."),
            (2, "Manually count vehicles for 5 minutes from a safe observation point."),
            (3, "Enter the North, South, East, and West totals into the Input screen."),
            (4, "Use a sample data button if you want a fast demonstration scenario."),
            (5, "Click Run Comparison."),
            (6, "The system checks that all values are whole numbers from 0 to 250."),
            (7, "The Results screen shows waiting time, vehicles still waiting, vehicles that pass, green time, and vehicle capacity."),
            (8, "Scroll down on the Results screen to show the comparison chart clearly."),
        ]:
            self._help_step(steps, number, text)

        model = self._card(self.help_content, 2, 0)
        ttk.Label(model, text="How to Explain the Model", style="Heading.TLabel").pack(anchor="w")
        self._wrapped_label(
            model,
            "The numbers entered are 5-minute traffic counts. The prototype converts them into arrivals for one "
            "120-second signal cycle so the traffic count can be compared with the green-light timing.",
            pady=(8, 0),
        )
        self._wrapped_label(
            model,
            "The model assumes two approach lanes, 2 seconds of start-up lost time, and about 1,650 passenger cars "
            "per hour per lane. That is why 30 seconds of green time serves about 25 vehicles, not every vehicle "
            "seen in the full 5-minute count.",
            pady=(8, 0),
        )

        scope = self._card(self.help_content, 3, 0)
        ttk.Label(scope, text="Important Scope Note", style="Heading.TLabel").pack(anchor="w")
        self._wrapped_label(
            scope,
            "Fixed timing gives every direction the same green time. Adaptive timing gives more green time to the "
            "busier direction while keeping minimum and maximum limits. The system does not control real traffic "
            "lights, cameras, sensors, or the whole Lusaka road network.",
            pady=(8, 0),
        )

    def load_sample(self, values: Dict[str, int]) -> None:
        for direction, value in values.items():
            self.input_vars[direction].set(str(value))

    def validate_inputs(self) -> Dict[str, int]:
        counts = {}
        for direction in DIRECTIONS:
            raw_value = self.input_vars[direction].get().strip()
            if raw_value == "":
                raise ValueError(f"{direction} traffic count is required.")
            if not raw_value.isdigit():
                raise ValueError(f"{direction} traffic count must be a whole number.")
            value = int(raw_value)
            if value < 0 or value > 250:
                raise ValueError(f"{direction} traffic count must be between 0 and 250 for a 5-minute count.")
            counts[direction] = value
        return counts

    def run_comparison(self) -> None:
        try:
            counts = self.validate_inputs()
        except ValueError as error:
            messagebox.showerror("Input Error", str(error))
            return

        fixed = self.calculator.fixed_timing(counts)
        adaptive = self.calculator.adaptive_timing(counts)
        self.results = (fixed, adaptive)
        self._update_results(fixed, adaptive)
        self.tabs.select(self.results_tab)
        self.after_idle(lambda: self.results_canvas.yview_moveto(0))

    def reset_inputs(self) -> None:
        for variable in self.input_vars.values():
            variable.set("")
        self.results = None
        self._show_empty_results()

    def _clear_result_frames(self) -> None:
        for frame in [self.summary_frame, self.green_frame, self.chart_frame]:
            for widget in frame.winfo_children():
                widget.destroy()

    def _show_empty_results(self) -> None:
        self._clear_result_frames()
        ttk.Label(self.summary_frame, text="Results Summary", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.summary_frame,
            text="Run a comparison from the Input screen to show the results here.",
            style="Text.TLabel",
        ).pack(anchor="w", pady=(8, 0))
        ttk.Label(self.green_frame, text="Green Time and Vehicle Capacity", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(self.green_frame, text="No timing details yet.", style="Text.TLabel").pack(anchor="w", pady=(8, 0))
        ttk.Label(self.chart_frame, text="Comparison Chart", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(self.chart_frame, text="No chart yet.", style="Text.TLabel").pack(anchor="w", pady=(8, 0))

    def _metric_card(self, parent: tk.Widget, column: int, title: str, fixed_value: str, adaptive_value: str) -> None:
        box = tk.Frame(parent, bg="#f8fafc", highlightbackground=LINE, highlightthickness=1, padx=16, pady=14)
        box.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
        parent.columnconfigure(column, weight=1)
        tk.Label(box, text=title, bg="#f8fafc", fg=MUTED, font=("Segoe UI", 9, "bold"), wraplength=210, justify="left").pack(anchor="w")
        tk.Label(box, text=f"Fixed timing: {fixed_value}", bg="#f8fafc", fg=INK, font=("Segoe UI", 11, "bold"), wraplength=230, justify="left").pack(anchor="w", pady=(8, 0))
        tk.Label(box, text=f"Adaptive timing: {adaptive_value}", bg="#f8fafc", fg=BLUE_DARK, font=("Segoe UI", 11, "bold"), wraplength=230, justify="left").pack(anchor="w", pady=(3, 0))

    def _update_results(self, fixed: TimingResult, adaptive: TimingResult) -> None:
        self._clear_result_frames()

        ttk.Label(self.summary_frame, text="Results Summary", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.summary_frame,
            text="Results are based on one 120-second signal cycle after converting the 5-minute count.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(4, 14))

        metrics = tk.Frame(self.summary_frame, bg=CARD)
        metrics.pack(fill="x")
        self._metric_card(metrics, 0, "Average waiting time", f"{fixed.waiting_time} seconds per vehicle", f"{adaptive.waiting_time} seconds per vehicle")
        self._metric_card(metrics, 1, "Vehicles still waiting", f"{fixed.queue_length} vehicles per cycle", f"{adaptive.queue_length} vehicles per cycle")
        self._metric_card(metrics, 2, "Vehicles that pass", f"{fixed.vehicles_served} vehicles per cycle", f"{adaptive.vehicles_served} vehicles per cycle")

        improvement = fixed.waiting_time - adaptive.waiting_time
        message = "For this sample, adaptive timing reduced the estimated waiting time." if improvement > 0 else "For this sample, both timing methods gave a similar result."
        tk.Label(
            self.summary_frame,
            text=message,
            bg=CARD,
            fg=GREEN if improvement > 0 else RED,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(16, 0))

        ttk.Label(self.green_frame, text="Green Time and Vehicle Capacity", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.green_frame,
            text="Green time is shown in seconds. Vehicle capacity means how many vehicles can pass in one 120-second cycle.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(4, 12))
        self._build_allocation_table(fixed, adaptive)
        self._draw_chart(fixed, adaptive)

    def _build_allocation_table(self, fixed: TimingResult, adaptive: TimingResult) -> None:
        table = tk.Frame(self.green_frame, bg=CARD)
        table.pack(fill="x")
        headers = [
            "Direction",
            "Vehicles arriving",
            "Fixed green time",
            "Fixed vehicles that can pass",
            "Adaptive green time",
            "Adaptive vehicles that can pass",
        ]
        for column in range(len(headers)):
            table.columnconfigure(column, weight=1, uniform="allocation")
        for column, header in enumerate(headers):
            tk.Label(
                table,
                text=header,
                bg="#eaf2f8",
                fg=INK,
                font=("Segoe UI", 9, "bold"),
                padx=10,
                pady=9,
                wraplength=130,
                justify="center",
                relief="solid",
                bd=1,
            ).grid(row=0, column=column, sticky="nsew")

        for row_index, direction in enumerate(DIRECTIONS, start=1):
            values = [
                direction,
                f"{fixed.arrivals_per_cycle[direction]} vehicles",
                f"{fixed.green_times[direction]} seconds",
                f"{fixed.capacity_by_direction[direction]} vehicles",
                f"{adaptive.green_times[direction]} seconds",
                f"{adaptive.capacity_by_direction[direction]} vehicles",
            ]
            for column, value in enumerate(values):
                tk.Label(
                    table,
                    text=value,
                    bg=CARD,
                    fg="#334155",
                    font=("Segoe UI", 9),
                    padx=10,
                    pady=9,
                    wraplength=130,
                    justify="center",
                    relief="solid",
                    bd=1,
                ).grid(row=row_index, column=column, sticky="nsew")

    def _draw_chart(self, fixed: TimingResult, adaptive: TimingResult) -> None:
        ttk.Label(self.chart_frame, text="Comparison Chart", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.chart_frame,
            text="Each row compares fixed timing with adaptive timing for the same result.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(4, 10))

        chart = tk.Canvas(self.chart_frame, height=340, bg=CARD, highlightbackground=LINE, highlightthickness=1)
        chart.pack(fill="x", expand=True, pady=(0, 8))

        labels = ["Average waiting time", "Vehicles still waiting", "Vehicles that pass"]
        fixed_values = [fixed.waiting_time, fixed.queue_length, fixed.vehicles_served]
        adaptive_values = [adaptive.waiting_time, adaptive.queue_length, adaptive.vehicles_served]
        units = ["seconds", "vehicles", "vehicles"]

        def value_text(index: int, value: float) -> str:
            number = f"{value:.2f}".rstrip("0").rstrip(".")
            return f"{number} {units[index]}"

        def redraw_chart(event=None) -> None:
            chart.delete("all")
            width = max(chart.winfo_width(), 620)
            left = 150 if width >= 760 else 118
            top = 50
            bar_height = 20
            row_gap = 82
            max_width = max(260, width - left - 115)
            value_right_edge = width - 48

            chart.create_text(20, 20, text="Fixed Timing Compared With Adaptive Timing", anchor="w", fill=INK, font=("Segoe UI", 12, "bold"))
            for index, label in enumerate(labels):
                y = top + index * row_gap
                chart.create_text(24, y + 22, text=label, anchor="w", fill=INK, font=("Segoe UI", 10, "bold"))

                row_max = max(1, fixed_values[index], adaptive_values[index])
                fixed_width = fixed_values[index] / row_max * max_width
                adaptive_width = adaptive_values[index] / row_max * max_width

                chart.create_rectangle(left, y, left + fixed_width, y + bar_height, fill="#94a3b8", outline="")
                chart.create_rectangle(left, y + 30, left + adaptive_width, y + 30 + bar_height, fill=BLUE, outline="")
                fixed_label_x = left + fixed_width + 10
                fixed_anchor = "w"
                if fixed_label_x > value_right_edge - 105:
                    fixed_label_x = value_right_edge
                    fixed_anchor = "e"

                adaptive_label_x = left + adaptive_width + 10
                adaptive_anchor = "w"
                if adaptive_label_x > value_right_edge - 105:
                    adaptive_label_x = value_right_edge
                    adaptive_anchor = "e"

                chart.create_text(fixed_label_x, y + 10, text=value_text(index, fixed_values[index]), anchor=fixed_anchor, fill="#334155", font=("Segoe UI", 9))
                chart.create_text(adaptive_label_x, y + 40, text=value_text(index, adaptive_values[index]), anchor=adaptive_anchor, fill="#334155", font=("Segoe UI", 9))

            chart.create_rectangle(24, 300, 38, 314, fill="#94a3b8", outline="")
            chart.create_text(46, 307, text="Fixed", anchor="w", fill="#334155", font=("Segoe UI", 9))
            chart.create_rectangle(112, 300, 126, 314, fill=BLUE, outline="")
            chart.create_text(134, 307, text="Adaptive", anchor="w", fill="#334155", font=("Segoe UI", 9))

        chart.bind("<Configure>", redraw_chart)
        chart.after_idle(redraw_chart)


if __name__ == "__main__":
    app = AdaptiveTrafficApp()
    app.mainloop()
