# Cade Steele
# Graphical User Interface Final Project Prototype 1
# 4/23/2026
###########################################
# Hiragana Lesson & Flashcard Application #
###########################################
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import webbrowser










try:
    import winsound
except Exception:  
    winsound = None


class SoundBank:
    def __init__(self) -> None:
        self._map = self._load_sound_map()

    def _load_sound_map(self) -> dict[str, Path]:
        base = Path(__file__).resolve().parent
        candidates = [base / "sounds", base / "assets" / "sounds"]

        sound_map: dict[str, Path] = {}
        for folder in candidates:
            if not folder.exists():
                continue
            for path in folder.glob("*.wav"):
                if path.is_file():
                    sound_map[path.stem.lower()] = path
        return sound_map

    def play(self, romaji: str) -> None:
        if winsound is None:
            return
        path = self._map.get(romaji.lower())
        if not path:
            return
        try:
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            pass

    def stop(self) -> None:
        if winsound is None:
            return
        try:
            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass


class Tooltip:
    def __init__(self, widget: tk.Widget) -> None:
        self.widget = widget
        self._tip: tk.Toplevel | None = None
        self._label: tk.Label | None = None
        self._text = ""

    def show(self, text: str, *, x: int, y: int) -> None:
        self._text = text
        if self._tip is None:
            self._tip = tk.Toplevel(self.widget)
            self._tip.wm_overrideredirect(True)
            self._tip.attributes("-topmost", True)
            self._label = tk.Label(
                self._tip,
                text="",
                bg="#fff9c4",
                fg="#111111",
                font=("Segoe UI", 11, "bold"),
                bd=1,
                relief="solid",
                padx=8,
                pady=4,
            )
            self._label.pack()

        if self._label is not None:
            self._label.configure(text=text)
        self._tip.geometry(f"+{x}+{y}")
        self._tip.deiconify()

    def move(self, *, x: int, y: int) -> None:
        if self._tip is None or not self._text:
            return
        self._tip.geometry(f"+{x}+{y}")

    def hide(self) -> None:
        self._text = ""
        if self._tip is not None:
            self._tip.withdraw()


class HiraganaChart(tk.Frame):
    def __init__(self, master: tk.Misc, *, sound: SoundBank) -> None:
        super().__init__(master, bg="#ffffff")
        self._sound = sound
        self._tooltip = Tooltip(self)

        chart: list[list[tuple[str, str] | None]] = [
            [("あ", "a"), ("い", "i"), ("う", "u"), ("え", "e"), ("お", "o")],
            [("か", "ka"), ("き", "ki"), ("く", "ku"), ("け", "ke"), ("こ", "ko")],
            [("さ", "sa"), ("し", "shi"), ("す", "su"), ("せ", "se"), ("そ", "so")],
            [("た", "ta"), ("ち", "chi"), ("つ", "tsu"), ("て", "te"), ("と", "to")],
            [("な", "na"), ("に", "ni"), ("ぬ", "nu"), ("ね", "ne"), ("の", "no")],
            [("は", "ha"), ("ひ", "hi"), ("ふ", "fu"), ("へ", "he"), ("ほ", "ho")],
            [("ま", "ma"), ("み", "mi"), ("む", "mu"), ("め", "me"), ("も", "mo")],
            [("や", "ya"), None, ("ゆ", "yu"), None, ("よ", "yo")],
            [("ら", "ra"), ("り", "ri"), ("る", "ru"), ("れ", "re"), ("ろ", "ro")],
            [("わ", "wa"), None, None, None, ("を", "wo")],
            [("ん", "n"), None, None, None, None],
        ]

        for c in range(5):
            self.grid_columnconfigure(c, weight=1, uniform="chart_col")

        for r, row in enumerate(chart):
            self.grid_rowconfigure(r, weight=1)
            for c in range(5):
                cell = row[c] if c < len(row) else None
                if cell is None:
                    spacer = tk.Label(self, text="", bg="#ffffff")
                    spacer.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")
                    continue

                hira, romaji = cell
                lbl = tk.Label(
                    self,
                    text=hira,
                    bg="#ffffff",
                    fg="#111111",
                    font=("Segoe UI", 20, "bold"),
                    padx=6,
                    pady=4,
                    cursor="hand2",
                )
                lbl.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

                lbl.bind(
                    "<Enter>",
                    lambda e, rj=romaji: self._tooltip.show(
                        rj, x=e.x_root + 10, y=e.y_root + 10
                    ),
                )
                lbl.bind(
                    "<Motion>",
                    lambda e: self._tooltip.move(x=e.x_root + 10, y=e.y_root + 10),
                )
                lbl.bind("<Leave>", lambda _e: self._tooltip.hide())
                lbl.bind("<Button-1>", lambda _e, rj=romaji: self._sound.play(rj))


class LearnHiraganaApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Learn Hiragana")
        self.minsize(720, 480)

        self.configure(bg="#c8c0e6")  # soft lavender

        self.container = tk.Frame(self, bg=self["bg"])
        self.container.pack(fill="both", expand=True)

        self.screens: dict[str, tk.Frame] = {}
        self.screens["home"] = HomeScreen(
            master=self.container,
            on_lessons=self.open_lessons,
            on_flashcards=self.open_flashcards,
            on_about=self.open_about,
        )
        self.screens["lessons"] = LessonsScreen(
            master=self.container,
            on_home=lambda: self.show("home"),
        )
        self.screens["flashcards"] = FlashcardsScreen(
            master=self.container,
            on_home=lambda: self.show("home"),
        )
        self.screens["about"] = AboutScreen(
            master=self.container,
            on_home=lambda: self.show("home"),
        )

        for screen in self.screens.values():
            screen.grid(row=0, column=0, sticky="nsew")

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.show("home")

    def show(self, name: str) -> None:
        self.screens[name].tkraise()

    def open_lessons(self) -> None:
        self.show("lessons")

    def open_flashcards(self) -> None:
        self.show("flashcards")

    def open_about(self) -> None:
        self.show("about")


class HomeScreen(tk.Frame):
    def __init__(
        self,
        master: tk.Misc,
        on_lessons: "callable[[], None]",
        on_flashcards: "callable[[], None]",
        on_about: "callable[[], None]",
    ) -> None:
        super().__init__(master, bg=master["bg"])

        self.columnconfigure(0, weight=1)

        title = tk.Label(
            self,
            text="Learn Hiragana!",
            bg=self["bg"],
            fg="#111111",
            font=("Segoe UI", 40, "bold"),
        )
        title.grid(row=0, column=0, pady=(48, 10), sticky="n")

        subtitle = tk.Label(
            self,
            text="ひらがなをまなぶ!",
            bg=self["bg"],
            fg="#111111",
            font=("Segoe UI", 20, "bold"),
        )
        subtitle.grid(row=1, column=0, pady=(0, 36), sticky="n")

        buttons = tk.Frame(self, bg=self["bg"])
        buttons.grid(row=2, column=0, sticky="n")

        menu_button = {
            "width": 18,
            "bg": "#f4f4f4",
            "activebackground": "#e9e9e9",
            "fg": "#111111",
            "activeforeground": "#111111",
            "font": ("Segoe UI", 18, "bold"),
            "bd": 0,
            "highlightthickness": 2,
            "highlightbackground": "#111111",
            "highlightcolor": "#111111",
            "cursor": "hand2",
            "padx": 18,
            "pady": 18,
        }

        lessons_btn = tk.Button(
            buttons, text="Lessons", command=on_lessons, **menu_button
        )
        lessons_btn.pack(pady=(0, 24))

        flashcards_btn = tk.Button(
            buttons, text="Flashcards", command=on_flashcards, **menu_button
        )
        flashcards_btn.pack()

        about_btn = tk.Button(buttons, text="About", command=on_about, **menu_button)
        about_btn.pack(pady=(24, 0))


class AboutScreen(tk.Frame):
    def __init__(self, master: tk.Misc, on_home: "callable[[], None]") -> None:
        super().__init__(master, bg=master["bg"])

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        outer = tk.Frame(
            self,
            bg=self["bg"],
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        outer.grid(row=0, column=0, sticky="nsew", padx=60, pady=44)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)

        topbar = tk.Frame(outer, bg=self["bg"])
        topbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        topbar.columnconfigure(0, weight=1)

        title = tk.Label(
            topbar,
            text="About",
            bg=self["bg"],
            fg="#111111",
            font=("Segoe UI", 18, "bold"),
        )
        title.grid(row=0, column=0, sticky="w")

        close_btn = tk.Button(
            topbar,
            text="X",
            command=on_home,
            bg="#8b1a1a",
            activebackground="#6f1414",
            fg="#111111",
            activeforeground="#111111",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 14, "bold"),
            width=3,
            height=1,
        )
        close_btn.grid(row=0, column=1, sticky="e")

        body = tk.Frame(
            outer,
            bg=self["bg"],
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        about_text = tk.Text(
            body,
            wrap="word",
            font=("Segoe UI", 13),
            bg="#ffffff",
            fg="#111111",
            relief="flat",
            padx=14,
            pady=14,
            height=12,
        )
        about_text.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(body, orient="vertical", command=about_text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        about_text.configure(yscrollcommand=scroll.set)

        content = """
        Learn Hiragana

        Made by: Cade Steele
        For Graphical User Interface Development Final Project
        4/26/2026

        Pronounciation Audio  and Hiragana Chart by: Tae Kim\n          https://guidetojapanese.org/learn/
        \n  This program's development was assisted by ChatGPT.
        """
        about_text.insert("1.0", content)

        url = "https://guidetojapanese.org/learn/"
        start = about_text.search(url, "1.0", stopindex="end")
        if start:
            end = f"{start}+{len(url)}c"
            about_text.tag_add("link", start, end)
            about_text.tag_config("link", foreground="#1a0dab", underline=True)
            about_text.tag_bind("link", "<Enter>", lambda _e: about_text.config(cursor="hand2"))
            about_text.tag_bind("link", "<Leave>", lambda _e: about_text.config(cursor=""))
            about_text.tag_bind("link", "<Button-1>", lambda _e, u=url: webbrowser.open(u))

        about_text.configure(state="disabled")

class LessonsScreen(tk.Frame):
    def __init__(self, master: tk.Misc, on_home: "callable[[], None]") -> None:
        super().__init__(master, bg=master["bg"])
        self._sound = SoundBank()
        self._lesson1_configure_bind: str | None = None

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        outer = tk.Frame(
            self,
            bg=self["bg"],
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        outer.grid(row=0, column=0, sticky="nsew", padx=60, pady=44)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(2, weight=1)

        topbar = tk.Frame(outer, bg=self["bg"])
        topbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        topbar.columnconfigure(0, weight=1)

        close_btn = tk.Button(
            topbar,
            text="X",
            command=on_home,
            bg="#8b1a1a",
            activebackground="#6f1414",
            fg="#111111",
            activeforeground="#111111",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 14, "bold"),
            width=3,
            height=1,
        )
        close_btn.grid(row=0, column=1, sticky="e")

        controls = tk.Frame(outer, bg=self["bg"])
        controls.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 6))
        controls.columnconfigure(0, weight=0)
        controls.columnconfigure(1, weight=1)

        self.lesson_choice = tk.StringVar(value="Lesson 1")
        lesson_picker = ttk.Combobox(
            controls,
            state="readonly",
            width=10,
            textvariable=self.lesson_choice,
            values=("Lesson 1", "Lesson 2", "Lesson 3", "Lesson 4", "Lesson 5", "Lesson 6"),
        )
        lesson_picker.grid(row=0, column=0, sticky="w")

        self.lesson_title = tk.Label(
            controls,
            text="Introduction",
            bg=self["bg"],
            fg="#111111",
            font=("Segoe UI", 18, "bold"),
        )
        self.lesson_title.grid(row=0, column=1, sticky="w", padx=(10, 0))

        body = tk.Frame(
            outer,
            bg=self["bg"],
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        body.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        self.lesson_text = tk.Text(
            body,
            wrap="word",
            font=("Segoe UI", 13),
            bg="#ffffff",
            fg="#111111",
            relief="flat",
            padx=14,
            pady=14,
            height=12,
        )
        self.lesson_text.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(body, orient="vertical", command=self.lesson_text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.lesson_text.configure(yscrollcommand=scroll.set)

        self._lessons: dict[str, tuple[str, str]] = {
            "Lesson 1": ("Introduction", """
            
            Hello and welcome to Learn Hiragana by Cade Steele!
            This application is designed to teach you the basics of Hiragana, 1 of the 3 Japanese writing systems. Hiragana is not an alphabet, but instead something called a syllabary. This means that each character represents a syllable, rather than a letter. While this may seem confusing at first, you will find that it is actually quite easy to memorize especially due to the fact that these syllables rarely change sounds and remain consistent across the language (unlike English, think “drought”, “dough”, “through”, “thorough”). Because the sounds in Japanese phonetics are consistent, you will find that you can learn the majority of Hiragana very quickly. This means that after only a couple hours of using this application, you will find yourself able to sound out basic words and phrases in Hiragana!
            
            Below are the 46 basic Hiragana characters, hover over them to see their romaji (romanized Japanese) and click on them to hear their pronounciation.
            
            
            """), 
            "Lesson 2": ("K & S Sounds", """
            Now that you have studied the first 5 Hiragana, lets move on to the next 5. The next 5 end in the same sounds that you learned in Lesson 1, but with a 'K' at the beggining. The next symbols are か, き, く, け, こ. Below are their respective prounounciations and a mnemonic to remember them by.
            \n
            か : (ka) Imagine a figure doing (Ka)rate. The right-most line is the punching bag. 
            \n
            き : (ki) This one looks a lot like a key!
            \n
            く : (ku) Imagine a bird cooing, this character looks like a bird beak. 
            \n
            け : (ke) Imagine a (ke)g.
            \n
            こ : (co) Can you see a (co)in?
            \n
            \n
            Study tip: It may feel like some of these are a stretch and difficult to remember. However, when reinforced with the flashcard system, mnemonics are a proven memorization method that is sure to give results. Even if you find them difficult, trust the process and give the system a chance.
            \n
            \n
            The next 5 begin with a ”S" sound.
            \n
            さ : (sa) This one looks like a chill guy that would say "(Sa)h dude"! 
            \n
            し : (shi) Like a Shepards staff for (shi)eep.
            \n
            す : (su) Imagine your friend Su is pulling back some curtains.
            \n
            せ : (se) (Se)nor with a nice hat.
            \n
            そ : (so) This character looks like a sewing(so) pattern.
            \n
            """),

            "Lesson 3": ("T & N Sounds", """
            Great work so far. Next up are the 5 Hiragana that begin with a “T” sound. The next symbols are た, ち, つ, て, と. Below are their pronunciations and a mnemonic to remember them by.
            \n
            た : (ta) This character looks like the letter "T" with an "a" beside it.
            \n
            ち : (chi) Imagine a (chi)cken beak pointing down.
            \n
            つ : (tsu) A (tsu)nami wave crashing over.”
            \n
            て : (te) Looks like a T(e)!
            \n
            と : (to) This character looks like toe with something sticking out of it. Ouch.
            \n
            \n
            The next 5 begin with an “N” sound.
            \n
            な : (na) With some imagination, this looks like the characters "n" and "a".
            \n
            に : (ni) Look, a knee cap!
            \n
            ぬ : (nu) A noodle (nu) looped around.
            \n
            ね : (ne) Looks like a (ne)edle with thread.
            \n
            の : (no) This one is pretty intuitive. No!
            \n
            """),

            "Lesson 4": ("H & M Sounds", """
            Now we'll learn the 5 Hiragana that begin with an “H” sound. The next symbols are は, ひ, ふ, へ, ほ. Below are their pronunciations and a mnemonic to remember them by.
            \n
            は : (ha) Look for the "H" and the small "a".
            \n
            ひ : (hi) He looks quite happy!
            \n
            ふ : (fu) Mount (Fu)ji is in Japan!
            \n
            へ : (he) It is pointing to (he)vean.
            \n
            ほ : (ho) See "ho" written sideways and underlined?
            \n
            \n
            The next 5 begin with an “M” sound.
            \n
            ま : (ma) Like the (ma)st of a ship
            \n
            み : (mi) If you look closely, you will see the number 21. "(Mi)? Im 21."
            \n
            む : (mu) Mooo, a cow!
            \n
            め : (me) It looks like an eye. Guess how you say eye in Japanese? (Me).
            \n
            も : (mo) A fishhook with (mo)re bait.
            \n
            """),

            "Lesson 5": ("Y & R Sounds", """
            You're almost through the chart. Next are the “Y” sounds, which only have 3 characters: や, ゆ, よ. Below are their pronunciations and a mnemonic to remember them by.
            \n
            や : (ya) Do you see a (ya)k?
            \n
            ゆ : (yu) This is a unique fish.
            \n
            よ : (yo) Looks like a (yo)yo on a finger.
            \n
            \n
            The next 5 begin with an “R” sound. Sometimes the R can sound like L or D when spoken. Keep this in mind when learning the mnemonics and review the table in Lesson 1 as needed.
            \n
            ら : (ra) Do you see a (ra)bbit's ear?
            \n
            り : (ri) It looks like a stylized "D" and is pronounced similarly.
            \n
            る : (ru) It looks like a route on a map.
            \n
            れ : (re) Someone on their knees (re)tching!
            \n
            ろ : (ro) Similiar to (ru), but just a (ro)ad.
            \n
            \n
            Last for this lesson are the “W” sounds: わ and を.
            \n
            わ : (wa) Looks like a (wa)ter wave curling.
            \n
            を : (wo) Looks like someone stepping in a puddle. They might say "Woah!"
            \n
            """),

            "Lesson 6": ("The Final Character, Congratulations!", """
            Final character! This one does not follow the vowel pattern like the others. Instead, it is the standalone “N” sound.
            \n
            ん : (n) It looks just like a stylized n, it should be easy to remember!
            \n
            \n
            Study tip: You are now ready to move on to the flashcards! However, continue to review lessons periodically to reinforce your memory. Congratulations on completing the Learn Hiragana course!
            \n 
            \n
            For fun, below are some words you can now sound out in Hiragana!
            \n
            いぬ : (inu) Dog
            \n
            ねこ : (neko) Cat
            \n
            すし : (sushi) Sushi
            \n
            あさ :(asa) Morning

            """),
        }

        lesson_picker.bind("<<ComboboxSelected>>", self._on_lesson_change)
        self._load_lesson("Lesson 1")

    def _bind_mousewheel_to_text(self, widget: tk.Widget) -> None:

        def _on_mousewheel(event) -> str:
            # Windows: event.delta is +/-120 multiples
            if getattr(event, "delta", 0):
                self.lesson_text.yview_scroll(-1 * int(event.delta / 120), "units")
                return "break"
            return "break"

        def _on_linux_up(_event) -> str:
            self.lesson_text.yview_scroll(-1, "units")
            return "break"

        def _on_linux_down(_event) -> str:
            self.lesson_text.yview_scroll(1, "units")
            return "break"

        widget.bind("<MouseWheel>", _on_mousewheel, add=True)
        widget.bind("<Button-4>", _on_linux_up, add=True)
        widget.bind("<Button-5>", _on_linux_down, add=True)

        for child in widget.winfo_children():
            self._bind_mousewheel_to_text(child)

    def _on_lesson_change(self, _event) -> None:
        self._load_lesson(self.lesson_choice.get())

    def _load_lesson(self, key: str) -> None:
        if self._lesson1_configure_bind is not None and key != "Lesson 1":
            try:
                self.lesson_text.unbind("<Configure>", self._lesson1_configure_bind)
            except Exception:
                pass
            self._lesson1_configure_bind = None

        title, content = self._lessons.get(key, (key, ""))
        self.lesson_title.configure(text=title)

        self.lesson_text.configure(state="normal")
        self.lesson_text.delete("1.0", "end")
        self.lesson_text.insert("1.0", content)
        if key == "Lesson 1":
            self.lesson_text.insert("end", "\n")
            row_wrap = tk.Frame(self.lesson_text, bg="#ffffff")
            row_wrap.columnconfigure(0, weight=0)
            row_wrap.columnconfigure(1, weight=1)

            chart_wrap = tk.Frame(row_wrap, bg="#ffffff")
            chart_wrap.configure(
                highlightthickness=2,
                highlightbackground="#111111",
                highlightcolor="#111111",
            )
            chart_wrap.grid(row=0, column=0, sticky="nw", padx=(0, 12), pady=0)

            chart = HiraganaChart(chart_wrap, sound=self._sound)
            chart.pack(padx=8, pady=8)

            side_text = tk.Label(
                row_wrap,
                text=(
                    "Practice tip:\n"
                    "- Hover to see romaji.\n"
                    "- Click to hear the sound.\n"
                    "- Say them out loud! \n"
                    "- Spend some considerable time listening to and 'reading' each character. \n"
                    "- Do not worry about memorizing just yet, focus on getting the sounds correct. \n"
                    "\n"
                    "In this lesson, we will start with the first 5 Hiragana characters. \n"
                    "The first 5 characters are pure vowels, and the rest will build off of them."
                    " They represent the sounds a, i, u, e, and o and the characters are あ、い、う、え、お. \n"
                    "They are at the top of the Hiragana chart, try hovering your mouse or clicking on them! \n"
                    "\n"
                    "As you explore the chart, you may notice that going straight down a row of Hiragana"
                    " ensures every character ends in the same sound. Learning the 5 foundational sounds will make"
                    " learning the rest much easier! "
                ),
                bg="#ffffff",
                fg="#111111",
                justify="left",
                anchor="nw",
                font=("Segoe UI", 12),
            )
            side_text.grid(row=0, column=1, sticky="nw")

            self.lesson_text.window_create("end", window=row_wrap)
            self.lesson_text.insert("end", "\n")

            self._bind_mousewheel_to_text(row_wrap)

            notes_wrap = tk.Frame(self.lesson_text, bg="#ffffff")

            below_text = tk.Label(
                notes_wrap,
                text=(
                    "Mnemonics are a powerful memory tool that can help you rapidly memorize characters.\n"
                    "The first step to learning a language is memorizing by any means necessary, so use whatever helps YOU think of each character.\n"
                    "Let's look at our first round of nmemonics!\n"
                    "\n"
                    "\n"
                    "あ : (a) If you look on the bottom left of the character, you can see a sideways A! \n"
                    "\n"
                    "い : (i) This character looks like two eels (refer to the hiragana pronounciation table for help) \n"
                    "\n"
                    "う : (u) This one looks like a U, easy! \n"
                    "\n"
                    "え : (e) This character looks like an (e)legant dancer. \n"
                    "\n"
                    "お : (o) Olaf is riding his bike. Dont you think it looks like a fellow riding a bike? That fellow is Olaf! \n"
                    "\n"
                    "\n"
                    "Once you feel somewhat comfortable with these first 5 characters, please proceed to lesson 2. Do not feel as though you should recognize them immediately."

                ),
                bg="#ffffff",
                fg="#111111",
                justify="left",
                anchor="nw",
                font=("Segoe UI", 12),
            )
            below_text.pack(fill="x", padx=0, pady=(8, 0))

            self.lesson_text.window_create("end", window=notes_wrap)
            self.lesson_text.insert("end", "\n")

            self._bind_mousewheel_to_text(notes_wrap)

            def _sync_row_width(_event=None) -> None:
                if not (
                    self.lesson_text.winfo_exists()
                    and row_wrap.winfo_exists()
                    and side_text.winfo_exists()
                    and notes_wrap.winfo_exists()
                    and below_text.winfo_exists()
                ):
                    return

                width = max(240, self.lesson_text.winfo_width() - 40)
                row_wrap.configure(width=width)
                side_text.configure(wraplength=max(160, width - 360))
                notes_wrap.configure(width=width)
                below_text.configure(wraplength=width)

            _sync_row_width()
            if self._lesson1_configure_bind is not None:
                try:
                    self.lesson_text.unbind("<Configure>", self._lesson1_configure_bind)
                except Exception:
                    pass
                self._lesson1_configure_bind = None

            self._lesson1_configure_bind = self.lesson_text.bind(
                "<Configure>", _sync_row_width, add=True
            )
        self.lesson_text.configure(state="disabled")


class FlashcardsScreen(tk.Frame):
    def __init__(self, master: tk.Misc, on_home: "callable[[], None]") -> None:
        super().__init__(master, bg=master["bg"])

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self._cards: list[tuple[str, str]] = [
            ("あ", "a"),
            ("い", "i"),
            ("う", "u"),
            ("え", "e"),
            ("お", "o"),
            ("か", "ka"),
            ("き", "ki"),
            ("く", "ku"),
            ("け", "ke"),
            ("こ", "ko"),
            ("さ", "sa"),
            ("し", "shi"),
            ("す", "su"),
            ("せ", "se"),
            ("そ", "so"),
            ("た", "ta"),
            ("ち", "chi"),
            ("つ", "tsu"),
            ("て", "te"),
            ("と", "to"),
            ("な", "na"),
            ("に", "ni"),
            ("ぬ", "nu"),
            ("ね", "ne"),
            ("の", "no"),
            ("は", "ha"),
            ("ひ", "hi"),
            ("ふ", "fu"),
            ("へ", "he"),
            ("ほ", "ho"),
            ("ま", "ma"),
            ("み", "mi"),
            ("む", "mu"),
            ("め", "me"),
            ("も", "mo"),
            ("や", "ya"),
            ("ゆ", "yu"),
            ("よ", "yo"),
            ("ら", "ra"),
            ("り", "ri"),
            ("る", "ru"),
            ("れ", "re"),
            ("ろ", "ro"),
            ("わ", "wa"),
            ("を", "wo"),
            ("ん", "n"),
        ]

        self.deck: list[tuple[str, str]] = []
        self.flipped = False
        self._sound = SoundBank()

        outer = tk.Frame(
            self,
            bg=self["bg"],
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        outer.grid(row=0, column=0, sticky="nsew", padx=60, pady=44)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)

        topbar = tk.Frame(outer, bg=self["bg"])
        topbar.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        topbar.columnconfigure(0, weight=1)

        self.shuffle_btn = tk.Button(
            topbar,
            text="Shuffle",
            command=self.reshuffle,
            bg="#f4f4f4",
            activebackground="#e9e9e9",
            fg="#111111",
            activeforeground="#111111",
            font=("Segoe UI", 14, "bold"),
            bd=0,
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
            cursor="hand2",
            padx=16,
            pady=10,
        )
        self.shuffle_btn.grid(row=0, column=0, sticky="w")

        close_btn = tk.Button(
            topbar,
            text="X",
            command=lambda: self.close(on_home),
            bg="#8b1a1a",
            activebackground="#6f1414",
            fg="#111111",
            activeforeground="#111111",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 14, "bold"),
            width=3,
            height=1,
        )
        close_btn.grid(row=0, column=1, sticky="e")

        body = tk.Frame(outer, bg=self["bg"])
        body.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)
        body.rowconfigure(1, weight=0)
        body.rowconfigure(2, weight=0)

        card_frame = tk.Frame(
            body,
            bg="#ffffff",
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
        )
        card_frame.grid(row=0, column=0, pady=(18, 16))

        self.card_label = tk.Label(
            card_frame,
            text="",
            bg="#ffffff",
            fg="#111111",
            font=("Segoe UI", 64, "bold"),
            width=6,
            height=3,
        )
        self.card_label.pack(padx=40, pady=36)

        self.flip_btn = tk.Button(
            body,
            text="Flip Card",
            command=self.flip,
            bg="#f4f4f4",
            activebackground="#e9e9e9",
            fg="#111111",
            activeforeground="#111111",
            font=("Segoe UI", 16, "bold"),
            bd=0,
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
            cursor="hand2",
            padx=18,
            pady=12,
        )
        self.flip_btn.grid(row=1, column=0, pady=(0, 18))

        self.answer_row = tk.Frame(body, bg=self["bg"])
        self.answer_row.grid(row=2, column=0, pady=(0, 12))

        self.right_btn = tk.Button(
            self.answer_row,
            text="✓",
            command=self.mark_right,
            bg="#9be14a",
            activebackground="#86c73f",
            fg="#111111",
            activeforeground="#111111",
            font=("Segoe UI", 18, "bold"),
            bd=0,
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
            cursor="hand2",
            width=4,
            height=2,
        )
        self.wrong_btn = tk.Button(
            self.answer_row,
            text="✗",
            command=self.mark_wrong,
            bg="#e53935",
            activebackground="#c92f2c",
            fg="#111111",
            activeforeground="#111111",
            font=("Segoe UI", 18, "bold"),
            bd=0,
            highlightthickness=2,
            highlightbackground="#111111",
            highlightcolor="#111111",
            cursor="hand2",
            width=4,
            height=2,
        )

        self.reshuffle()

    def close(self, on_home: "callable[[], None]") -> None:
        self.reshuffle()
        on_home()

    def reshuffle(self) -> None:
        self._sound.stop()
        self.deck = list(self._cards)
        random.shuffle(self.deck)
        self.flipped = False
        self._render()

    def flip(self) -> None:
        if not self.deck:
            return
        self.flipped = True
        _hira, romaji = self.deck[0]
        self._sound.play(romaji)
        self._render()

    def mark_right(self) -> None:
        if not (self.deck and self.flipped):
            return
        self._sound.stop()
        self.deck.pop(0)
        self.flipped = False
        self._render()

    def mark_wrong(self) -> None:
        if not (self.deck and self.flipped):
            return
        self._sound.stop()
        card = self.deck.pop(0)
        self.deck.append(card)
        self.flipped = False
        self._render()

    def _render(self) -> None:
        if not self.deck:
            self.card_label.configure(
                text="No cards left!\nShuffle to restart.",
                font=("Segoe UI", 22, "bold"),
                width=18,
                height=6,
                justify="center",
            )
            self.flip_btn.configure(state="disabled")
            self.flip_btn.grid()
            self.right_btn.grid_forget()
            self.wrong_btn.grid_forget()
            return

        hira, romaji = self.deck[0]
        face_text = romaji.upper() if self.flipped else hira
        face_font = ("Segoe UI", 60, "bold") if not self.flipped else ("Segoe UI", 52, "bold")

        self.card_label.configure(
            text=face_text,
            font=face_font,
            width=6,
            height=3,
            justify="center",
        )

        if self.flipped:
            self.flip_btn.grid_remove()
            self.right_btn.grid(row=0, column=0, padx=20)
            self.wrong_btn.grid(row=0, column=1, padx=20)
        else:
            self.flip_btn.configure(state="normal")
            self.flip_btn.grid()
            self.right_btn.grid_forget()
            self.wrong_btn.grid_forget()


def main() -> None:
    app = LearnHiraganaApp()
    app.mainloop()


if __name__ == "__main__":
    main()
