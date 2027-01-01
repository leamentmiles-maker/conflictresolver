"""
Conflict Resolver — AI-powered conflict analysis with a badass dark GUI.
Works on Kali Linux, Windows, macOS. Connects to any Ollama model.
"""

import customtkinter as ctk
import ollama
import threading
import webbrowser
import sys

DONATION_URL = "https://buy.stripe.com/5kQ7sL0ksgjJdeK52i4ko04"

# ──────────────────────────────────────────────
#  Appearance
# ──────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class ConflictResolverApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("⚔️  CONFLICT RESOLVER — AI Mediation Engine")
        self.geometry("1150x780")
        self.minsize(950, 620)
        self.configure(fg_color="#0a0a0a")

        # Grid layout
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Input
        self.grid_rowconfigure(2, weight=2)  # Output
        self.grid_rowconfigure(3, weight=0)  # Status
        self.grid_columnconfigure(0, weight=1)

        # ── Header ──
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(18, 5), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        header = ctk.CTkLabel(
            header_frame,
            text="⚔️  CONFLICT RESOLVER",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#ff3333",
            anchor="w",
        )
        header.grid(row=0, column=0, sticky="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="AI-driven analysis · statistics · historical knowledge · win-win solutions",
            font=ctk.CTkFont(size=13),
            text_color="#999999",
            anchor="w",
        )
        subtitle.grid(row=1, column=0, sticky="w")

        # Header Donation Button
        self.donate_top_btn = ctk.CTkButton(
            header_frame,
            text="💖  SUPPORT / DONATE",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#1a1a1a",
            hover_color="#ffaa00",
            border_color="#ffaa00",
            border_width=2,
            text_color="#ffcc00",
            corner_radius=8,
            height=36,
            width=180,
            command=self._open_donation,
        )
        self.donate_top_btn.grid(row=0, column=1, rowspan=2, sticky="e", padx=(10, 0))

        # ── Input Frame ──
        input_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#141414", border_color="#2a2a2a", border_width=1)
        input_frame.grid(row=1, column=0, padx=20, pady=(5, 10), sticky="nsew")
        input_frame.grid_rowconfigure(1, weight=1)
        input_frame.grid_columnconfigure(0, weight=1)

        label_input = ctk.CTkLabel(
            input_frame,
            text="📝  Describe the conflict (war, dispute, negotiation, etc.):",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ffffff",
            anchor="w",
        )
        label_input.grid(row=0, column=0, padx=15, pady=(12, 5), sticky="ew")

        self.conflict_input = ctk.CTkTextbox(
            input_frame,
            height=130,
            corner_radius=8,
            fg_color="#070707",
            border_color="#ff3333",
            border_width=1,
            font=ctk.CTkFont(size=13),
            text_color="#eaeaea",
        )
        self.conflict_input.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="nsew")

        # Placeholder example (Russia–Ukraine war with real statistics)
        self.conflict_input.insert(
            "1.0",
            "Russia–Ukraine war. Include key statistics: civilian casualties "
            "(~15,000+ killed, 40,000+ injured since Feb 2022), refugees (~5.9 million "
            "globally), internally displaced (~3.7 million). Propose a win-win resolution "
            "framework that benefits all parties.",
        )

        # ── Controls Row ──
        controls = ctk.CTkFrame(input_frame, fg_color="transparent")
        controls.grid(row=2, column=0, padx=15, pady=(0, 12), sticky="ew")
        controls.grid_columnconfigure(3, weight=1)

        self.model_label = ctk.CTkLabel(
            controls, text="AI Model:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#cccccc"
        )
        self.model_label.grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.model_var = ctk.StringVar(value="llama3.1")
        self.model_combo = ctk.CTkComboBox(
            controls,
            values=self._get_ollama_models(),
            variable=self.model_var,
            width=220,
            corner_radius=8,
            fg_color="#070707",
            border_color="#ff3333",
            button_color="#aa0000",
            button_hover_color="#ff2222",
        )
        self.model_combo.grid(row=0, column=1, padx=(0, 8), sticky="w")

        self.refresh_btn = ctk.CTkButton(
            controls,
            text="🔄",
            width=40,
            height=32,
            fg_color="#1f1f1f",
            hover_color="#333333",
            corner_radius=8,
            command=self._refresh_models,
        )
        self.refresh_btn.grid(row=0, column=2, padx=(0, 12), sticky="w")

        # Spacer / Resolve + Bottom Donate
        self.resolve_btn = ctk.CTkButton(
            controls,
            text="⚡  RESOLVE CONFLICT",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#cc0000",
            hover_color="#ff2222",
            corner_radius=8,
            height=40,
            width=200,
            command=self._start_resolution,
        )
        self.resolve_btn.grid(row=0, column=4, sticky="e")

        # ── Output Frame ──
        output_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#141414", border_color="#2a2a2a", border_width=1)
        output_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="nsew")
        output_frame.grid_rowconfigure(1, weight=1)
        output_frame.grid_columnconfigure(0, weight=1)

        label_output = ctk.CTkLabel(
            output_frame,
            text="🧠  AI Resolution & Analysis:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ffffff",
            anchor="w",
        )
        label_output.grid(row=0, column=0, padx=15, pady=(12, 5), sticky="ew")

        self.output_text = ctk.CTkTextbox(
            output_frame,
            corner_radius=8,
            fg_color="#070707",
            border_color="#ff3333",
            border_width=1,
            font=ctk.CTkFont(size=13),
            text_color="#eaeaea",
            wrap="word",
        )
        self.output_text.grid(row=1, column=0, padx=15, pady=(0, 12), sticky="nsew")
        self.output_text.configure(state="disabled")

        # ── Bottom Bar (Status + Donate) ──
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.grid(row=3, column=0, padx=20, pady=(0, 12), sticky="ew")
        bottom_bar.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            bottom_bar,
            text="Ready. Make sure Ollama is running (`ollama serve`).",
            font=ctk.CTkFont(size=11),
            text_color="#888888",
            anchor="w",
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.donate_bottom_btn = ctk.CTkButton(
            bottom_bar,
            text="☕  Buy Me a Coffee / Donate",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#1a1a1a",
            hover_color="#cc0000",
            border_color="#ff3333",
            border_width=1,
            text_color="#ff6666",
            corner_radius=8,
            height=30,
            width=210,
            command=self._open_donation,
        )
        self.donate_bottom_btn.grid(row=0, column=1, sticky="e")

    # ──────────────────────────────────────────────
    #  Helpers
    # ──────────────────────────────────────────────
    def _open_donation(self):
        webbrowser.open(DONATION_URL)

    def _refresh_models(self):
        models = self._get_ollama_models()
        self.model_combo.configure(values=models)
        if models and self.model_var.get() not in models:
            self.model_var.set(models[0])
        self._set_status(f"Loaded {len(models)} model(s) from Ollama.")

    @staticmethod
    def _get_ollama_models():
        """Return available Ollama model names (handles both dict & pydantic responses)."""
        try:
            res = ollama.list()
            raw_models = res.get("models", []) if isinstance(res, dict) else getattr(res, "models", [])
            names = []
            for m in raw_models:
                if isinstance(m, dict):
                    name = m.get("name") or m.get("model")
                else:
                    name = getattr(m, "name", None) or getattr(m, "model", None)
                if name:
                    names.append(name)
            if names:
                return names
        except Exception:
            pass
        return [
            "llama3.1",
            "llama3.2",
            "deepseek-r1",
            "qwen2.5",
            "gemma3",
            "mistral",
            "gpt-oss:20b-cloud",
        ]

    # ──────────────────────────────────────────────
    #  Resolution workflow
    # ──────────────────────────────────────────────
    def _start_resolution(self):
        conflict = self.conflict_input.get("1.0", "end-1c").strip()
        if not conflict:
            self._set_status("⚠️  Please describe a conflict first.")
            return

        model = self.model_var.get().strip()
        self.resolve_btn.configure(state="disabled", text="⏳  ANALYZING...")
        self._set_status(f"Querying {model} — this may take a moment...")
        self._clear_output()

        thread = threading.Thread(
            target=self._run_ai, args=(conflict, model), daemon=True
        )
        thread.start()

    def _run_ai(self, conflict: str, model: str):
        system_prompt = (
            "You are an expert conflict resolution analyst and mediator. "
            "Your job is to analyze conflicts objectively and propose resolutions "
            "that benefit ALL parties. You MUST:\n"
            "1. Summarize the conflict and identify the core parties and interests.\n"
            "2. Cite relevant STATISTICS (casualties, displacement, economic impact, "
            "historical precedents) — use the data provided by the user and supplement "
            "with known facts.\n"
            "3. Identify root causes and structural drivers.\n"
            "4. Propose a detailed, actionable resolution framework that creates "
            "mutual gains (win-win). Include concrete steps, timelines, and "
            "verification mechanisms.\n"
            "5. Acknowledge limitations and uncertainties in the data.\n"
            "Be rigorous, evidence-based, and constructive. Never advocate violence."
        )

        try:
            response = ollama.chat(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": conflict},
                ],
                stream=True,
            )

            self._append_output(
                "═══════════════════════════════════════\n"
                "  CONFLICT RESOLUTION ANALYSIS\n"
                "═══════════════════════════════════════\n\n"
            )

            for chunk in response:
                if isinstance(chunk, dict):
                    content = chunk.get("message", {}).get("content", "")
                else:
                    msg = getattr(chunk, "message", None)
                    content = getattr(msg, "content", "") if msg else ""

                if content:
                    self._append_output(content)

            self._append_output(
                "\n\n═══════════════════════════════════════\n"
                "  ANALYSIS COMPLETE\n"
                "═══════════════════════════════════════"
            )

        except Exception as e:
            self._append_output(f"\n❌  ERROR: {e}\n")
            self._append_output(
                "\nMake sure Ollama is running (`ollama serve`) and the model is pulled "
                "(e.g. `ollama pull llama3.1`)."
            )
            self._set_status("Error — see output panel.")

        finally:
            self.after(0, self._reset_ui)

    def _reset_ui(self):
        self.resolve_btn.configure(state="normal", text="⚡  RESOLVE CONFLICT")
        self._set_status("Done.")

    def _append_output(self, text: str):
        def _update():
            self.output_text.configure(state="normal")
            self.output_text.insert("end", text)
            self.output_text.see("end")
            self.output_text.configure(state="disabled")

        self.after(0, _update)

    def _clear_output(self):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.configure(state="disabled")

    def _set_status(self, msg: str):
        self.after(0, lambda: self.status_label.configure(text=msg))


# ──────────────────────────────────────────────
#  Entry point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    try:
        app = ConflictResolverApp()
        app.mainloop()
    except KeyboardInterrupt:
        sys.exit(0)