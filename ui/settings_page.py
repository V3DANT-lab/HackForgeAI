"""Settings page: API key, model, connection test, demo mode."""

from __future__ import annotations

import tkinter.messagebox as messagebox

import customtkinter as ctk

from ui.theme import COLOURS, FONTS, icon_button, card, entry, label, switch, LoadingIndicator


class SettingsPage(ctk.CTkFrame):
    """Functional settings page for Groq API configuration."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_api_section()
        self._build_model_section()
        self._build_demo_section()
        self._build_actions()
        self._build_status()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
        label(header, "Settings", style="heading").pack(anchor="w")
        label(
            header,
            "Configure your Groq API key and model. Your key is stored locally and never logged.",
            style="body",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(8, 0))

    def _build_api_section(self) -> None:
        box = card(self)
        box.grid(row=1, column=0, sticky="ew", padx=28, pady=(0, 14))
        box.grid_columnconfigure(0, weight=1)

        label(box, "Groq API Key", style="label").grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 8)
        )
        inner = ctk.CTkFrame(box, fg_color="transparent")
        inner.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 4))
        inner.grid_columnconfigure(0, weight=1)
        self.api_entry = entry(inner, placeholder="sk-... (get it from console.groq.com)")
        self.api_entry.grid(row=0, column=0, sticky="ew")
        self.show_var = ctk.StringVar(value="off")
        self.show_btn = icon_button(
            inner,
            text="Show",
            icon="about",
            command=self._toggle_show,
            kind="ghost",
            width=70,
            height=36,
            compound="left",
        )
        self.show_btn.grid(row=0, column=1, padx=(10, 0))

        # Load masked current value without revealing full key
        settings = self.app.settings
        masked = settings.api_key_masked
        if masked:
            self.api_entry.insert(0, masked)
            self.api_entry.configure(state="disabled")
            self.show_btn.configure(state="disabled")

        hint = label(
            box,
            "Get your API key at https://console.groq.com. "
            "The full key is never shown back after saving.",
            style="small",
            text_color=COLOURS["text_secondary"],
        )
        hint.grid(row=2, column=0, sticky="w", padx=20, pady=(6, 18))

    def _toggle_show(self) -> None:
        if self.api_entry.cget("show") == "":
            self.api_entry.configure(show="\u2022")
            self.show_btn.configure(text="Show")
        else:
            self.api_entry.configure(show="")
            self.show_btn.configure(text="Hide")

    def _build_model_section(self) -> None:
        box = card(self)
        box.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 14))
        box.grid_columnconfigure(0, weight=1)

        label(box, "Groq Model", style="label").grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 8)
        )
        self.model_entry = entry(box, placeholder="llama-3.1-8b-instant")
        self.model_entry.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 18))
        self.model_entry.insert(0, self.app.settings.get("groq_model", "llama-3.1-8b-instant"))

    def _build_demo_section(self) -> None:
        box = card(self)
        box.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 14))
        box.grid_columnconfigure(0, weight=1)

        self.demo_switch = switch(
            box,
            "Demo Mode (no API key required)",
            command=self._toggle_demo,
        )
        self.demo_switch.grid(row=0, column=0, sticky="w", padx=20, pady=(16, 18))
        if self.app.settings.is_demo_mode():
            self.demo_switch.select()
        else:
            self.demo_switch.deselect()

    def _toggle_demo(self) -> None:
        value = "1" if self.demo_switch.get() == "on" else "0"
        self.app.settings.set("demo_mode", value)

    def _build_actions(self) -> None:
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 12))
        bar.grid_columnconfigure(1, weight=1)

        self.save_btn = icon_button(
            bar,
            text="Save Settings",
            icon="save",
            command=self._on_save,
            kind="primary",
            width=160,
            height=44,
            compound="left",
        )
        self.save_btn.pack(side="left")

        self.test_btn = icon_button(
            bar,
            text="Test Connection",
            icon="settings",
            command=self._on_test,
            kind="ghost",
            width=150,
            height=44,
            compound="left",
        )
        self.test_btn.pack(side="left", padx=(12, 0))

        icon_button(
            bar,
            text="Open .env Example",
            icon="about",
            command=self._open_env_example,
            kind="ghost",
            width=150,
            height=44,
            compound="left",
        ).pack(side="left", padx=(12, 0))

    def _build_status(self) -> None:
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.grid(row=5, column=0, sticky="ew", padx=28, pady=(0, 26))
        self.status_label = label(self.status_frame, "", style="small",
                                  text_color=COLOURS["text_secondary"])
        self.status_label.pack(anchor="w")
        self.loading_label = label(self.status_frame, "", style="small",
                                   text_color=COLOURS["accent"])
        self.loading_label.pack(anchor="w", pady=(6, 0))
        self.loading = LoadingIndicator(self.loading_label)

    # ------------------------------------------------------------------ actions
    def _on_save(self) -> None:
        settings = self.app.settings
        raw = self.api_entry.get().strip()
        # Extract actual key if the masked placeholder is present
        if raw and not raw.startswith("\u2022"):
            settings.set("groq_api_key", raw)
        model = self.model_entry.get().strip() or "llama-3.1-8b-instant"
        settings.set("groq_model", model)
        self.app.groq.configure(settings.get("groq_api_key") or None, model)
        self.app.dashboard.refresh()
        messagebox.showinfo("Settings", "Settings saved.", parent=self)

    def _on_test(self) -> None:
        settings = self.app.settings
        api_key = self.api_entry.get().strip()
        model = self.model_entry.get().strip() or "llama-3.1-8b-instant"
        if not api_key or api_key.startswith("\u2022"):
            api_key = settings.get("groq_api_key", "")
        if not api_key:
            messagebox.showwarning("Missing Key", "Please enter a Groq API key.", parent=self)
            return
        self._set_loading(True)
        self.status_label.configure(text="Testing connection\u2026")
        self.app.groq.configure(api_key, model)

        def task():
            return self.app.groq.test_connection()

        self.app.groq.run_async(task, self._on_test_result, self._on_error, root=self)

    def _on_test_result(self, result: dict) -> None:
        self._set_loading(False)
        if result.get("ok"):
            self.status_label.configure(text="Connected successfully.",
                                        text_color=COLOURS["success"])
            messagebox.showinfo("Connection Test",
                                "Groq API connection is working.", parent=self)
            self.app.dashboard.refresh()
        else:
            msg = result.get("message", "Unknown error")
            self.status_label.configure(text=f"Connection failed: {msg}",
                                        text_color=COLOURS["error"])
            messagebox.showerror("Connection Test Failed", msg, parent=self)

    def _on_error(self, message: str) -> None:
        self._set_loading(False)
        self.status_label.configure(text="Connection test failed.",
                                    text_color=COLOURS["error"])
        messagebox.showerror("Connection Test Failed", message, parent=self)

    def _open_env_example(self) -> None:
        import os

        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            ".env.example")
        path = os.path.abspath(path)
        try:
            if os.path.exists(path):
                os.system(f'xdg-open "{path}" 2>/dev/null || gnome-open "{path}" 2>/dev/null || true')
            else:
                messagebox.showinfo("Info", ".env.example not found.", parent=self)
        except Exception:
            pass

    def _set_loading(self, loading: bool) -> None:
        self.save_btn.configure(state="disabled" if loading else "normal")
        self.test_btn.configure(state="disabled" if loading else "normal")
        if loading:
            self.loading.start()
        else:
            self.loading.stop()
