import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import scrolledtext
import random, json
from datetime import datetime
import textwrap

APP_TITLE = "Advanced AI Assistant: Exam + Research (Single File)"

BLOOM_LEVELS = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

MCQ_STEMS = {
    "Remember": [
        "Which statement best defines {topic}?",
        "Identify the correct term related to {topic}.",
        "What is the primary purpose of {topic}?"
    ],
    "Understand": [
        "Which option explains {topic} most clearly?",
        "What does {topic} mainly address?",
        "Which statement about {topic} is correct?"
    ],
    "Apply": [
        "Which scenario shows {topic} being applied?",
        "Choose the step where {topic} is used.",
        "How would you use {topic} to solve a task?"
    ],
    "Analyze": [
        "Which factor most influences {topic}?",
        "What is a key assumption behind {topic}?",
        "Which part of {topic} changes the outcome most?"
    ],
    "Evaluate": [
        "Which limitation applies to {topic}?",
        "Which metric best evaluates {topic}?",
        "Which trade-off is common in {topic}?"
    ],
    "Create": [
        "Which design choice best extends {topic}?",
        "Choose the most suitable pipeline around {topic}.",
        "What would be a good improvement for {topic}?"
    ],
}

SHORT_STEMS = {
    "Remember": ["Define {topic}.", "List two features of {topic}."],
    "Understand": ["Explain {topic} in your own words.", "Summarize how {topic} works."],
    "Apply": ["Give a small example using {topic}.", "Show steps to apply {topic} to a case."],
    "Analyze": ["Compare {topic} with a related method.", "Explain key assumptions in {topic}."],
    "Evaluate": ["State advantages and limitations of {topic}.", "How do you judge the quality of {topic}?"],
    "Create": ["Propose an extension to {topic}.", "Design a mini project using {topic}."]
}

LONG_STEMS = {
    "Remember": ["Describe {topic} with neat diagrams and definitions."],
    "Understand": ["Explain the flow of {topic}, include main components and rationale."],
    "Apply": ["Build a step-by-step solution using {topic} for a realistic problem."],
    "Analyze": ["Break down {topic}, discuss alternatives, assumptions, and sensitivity."],
    "Evaluate": ["Critically evaluate {topic}, add metrics, experiments, and limitations."],
    "Create": ["Design an improved method around {topic}, include architecture and plan."]
}

RESEARCH_TITLES = [
    "A Comprehensive Study on {topic}",
    "Trends, Challenges, and Opportunities in {topic}",
    "Practical Applications and Benchmarks for {topic}",
    "Future Directions and Open Problems in {topic}"
]

RESEARCH_ABSTRACTS = [
    "This work studies {topic}, outlines core ideas, surveys methods, and identifies open gaps for future work.",
    "We explore {topic} with emphasis on methodology, evaluation, and real-world impact.",
    "The paper reviews {topic}, presents a structured view of techniques, and proposes directions for improvement."
]

RESEARCH_SECTIONS = [
    "Introduction to {topic}",
    "Background and Related Work on {topic}",
    "Methodology for {topic}",
    "Datasets and Experimental Setup for {topic}",
    "Results and Analysis for {topic}",
    "Ablations and Limitations in {topic}",
    "Applications and Case Studies of {topic}",
    "Future Scope",
    "Conclusion"
]

RESEARCH_METHODS = [
    "Survey Study", "Experimental Evaluation", "Comparative Benchmark", "Case Study",
    "Prototype Design", "Simulation", "Theoretical Analysis"
]

def parse_topics(text):
    parts = [p.strip() for p in text.replace(";", ",").replace("\n", ",").split(",")]
    parts = [p for p in parts if p]
    seen = set()
    out = []
    for p in parts:
        k = p.lower()
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out

def distractors_from_topics(topic, pool, k=3):
    base = [f"A misconception about {p}" for p in pool if p.lower() != topic.lower()]
    random.shuffle(base)
    gen = ["All of the above", "None of the above", "Insufficient information", "Depends on context"]
    random.shuffle(gen)
    out = base[:k]
    if len(out) < k:
        out += gen[:k-len(out)]
    return out[:k]

def gen_mcq(topic, bloom, difficulty, pool):
    stem = random.choice(MCQ_STEMS[bloom]).format(topic=topic)
    correct = f"Core idea of {topic} ({difficulty})"
    options = [correct] + distractors_from_topics(topic, pool, 3)
    random.shuffle(options)
    ans = "ABCD"[options.index(correct)]
    return {"stem": stem, "options": options, "answer": ans, "topic": topic, "bloom": bloom, "difficulty": difficulty}

def gen_short(topic, bloom, difficulty):
    q = random.choice(SHORT_STEMS[bloom]).format(topic=topic) + f" (Level: {bloom}, {difficulty})"
    return {"q": q, "topic": topic, "bloom": bloom, "difficulty": difficulty}

def gen_long(topic, bloom, difficulty):
    q = random.choice(LONG_STEMS[bloom]).format(topic=topic) + f"\nNote: Depth expected at {bloom} level."
    return {"q": q, "topic": topic, "bloom": bloom, "difficulty": difficulty}

def round_robin(items, k):
    if not items: return []
    out, i = [], 0
    for _ in range(k):
        out.append(items[i % len(items)])
        i += 1
    return out

def format_exam(course, title, date_str, mcqs, shorts, longs, marks):
    wrap = lambda s: textwrap.fill(s, width=100)
    lines = []
    lines.append(title or "Question Paper")
    lines.append(course or "")
    lines.append(f"Date: {date_str}")
    lines.append("-"*100)
    if mcqs:
        lines.append("\nSection A: MCQs")
        lines.append(f"(Each carries {marks['mcq']} mark{'s' if marks['mcq']!=1 else ''})\n")
        for i, q in enumerate(mcqs, 1):
            lines.append(f"A{i}. {wrap(q['stem'])}")
            for j, opt in enumerate(q["options"]):
                lines.append(f"    {'ABCD'[j]}. {wrap(opt)}")
            lines.append(f"    [Level: {q['bloom']}, {q['difficulty']}]")
            lines.append("")
    if shorts:
        lines.append("\nSection B: Short Answer")
        lines.append(f"(Each carries {marks['short']} marks)\n")
        for i, q in enumerate(shorts, 1):
            lines.append(f"B{i}. {wrap(q['q'])}")
    if longs:
        lines.append("\nSection C: Long Answer")
        lines.append(f"(Each carries {marks['long']} marks)\n")
        for i, q in enumerate(longs, 1):
            lines.append(f"C{i}. {wrap(q['q'])}")
    if mcqs:
        lines.append("\nAnswer Key (Section A)")
        lines.append(" ".join([f"A{i+1}:{q['answer']}" for i, q in enumerate(mcqs)]))
    return "\n".join(lines)

def format_research(title, topic, method, keywords, abstract, sections):
    wrap = lambda s: textwrap.fill(s, width=100)
    lines = []
    lines.append(title)
    lines.append(f"Keywords: {', '.join(keywords)}")
    lines.append(f"Method: {method}")
    lines.append("\nAbstract")
    lines.append(wrap(abstract))
    lines.append("\nOutline")
    for s in sections:
        lines.append(f"- {s}")
    lines.append("\nReferences (placeholders)")
    lines.append(f"- Author A, Study on {topic}, Journal, 2022")
    lines.append(f"- Author B, Applications of {topic}, Conf., 2023")
    lines.append(f"- Author C, Limits of {topic}, IEEE, 2024")
    return "\n".join(lines)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1180x760")
        self.minsize(1100, 680)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
        self.exam_tab = ttk.Frame(self.notebook)
        self.research_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.exam_tab, text="Exam Paper Generator")
        self.notebook.add(self.research_tab, text="Research Paper Assistant")
        self.build_exam_ui()
        self.build_research_ui()

    def build_exam_ui(self):
        left = ttk.Frame(self.exam_tab, padding=10)
        left.pack(side="left", fill="y")
        right = ttk.Frame(self.exam_tab, padding=10)
        right.pack(side="right", fill="both", expand=True)

        self.course_var = tk.StringVar(value="Course: Deep Learning & Applications")
        self.title_var = tk.StringVar(value="Midterm Examination")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.seed_var = tk.StringVar(value="42")
        self.diff_var = tk.StringVar(value="Medium")
        self.bloom_var = tk.StringVar(value="Understand")
        self.mcq_count = tk.StringVar(value="10")
        self.short_count = tk.StringVar(value="6")
        self.long_count = tk.StringVar(value="2")
        self.marks_mcq = tk.StringVar(value="1")
        self.marks_short = tk.StringVar(value="5")
        self.marks_long = tk.StringVar(value="10")

        ttk.Label(left, text="Course").pack(anchor="w"); ttk.Entry(left, textvariable=self.course_var, width=40).pack(anchor="w")
        ttk.Label(left, text="Exam Title").pack(anchor="w"); ttk.Entry(left, textvariable=self.title_var, width=40).pack(anchor="w")
        ttk.Label(left, text="Date (YYYY-MM-DD)").pack(anchor="w"); ttk.Entry(left, textvariable=self.date_var, width=20).pack(anchor="w", pady=(0,6))

        ttk.Label(left, text="Syllabus / Topics").pack(anchor="w")
        self.syllabus_box = scrolledtext.ScrolledText(left, width=48, height=12, wrap="word")
        self.syllabus_box.pack(anchor="w", pady=4)
        self.syllabus_box.insert("1.0", "Logistic Regression, Perceptron, MLP, Backpropagation, Activation Functions, "
                                        "Vanishing Gradient, Bias-Variance, Dropout, CNN, RNN/LSTM, Optimizers, BatchNorm, "
                                        "Generalization, Evaluation Metrics, Transfer Learning, Autoencoders")

        row1 = ttk.Frame(left); row1.pack(anchor="w", pady=4)
        ttk.Label(row1, text="Difficulty").grid(row=0, column=0, sticky="w")
        ttk.Combobox(row1, textvariable=self.diff_var, values=DIFFICULTIES, width=10, state="readonly").grid(row=0, column=1, padx=6)
        ttk.Label(row1, text="Bloom").grid(row=0, column=2, padx=(10,0))
        ttk.Combobox(row1, textvariable=self.bloom_var, values=BLOOM_LEVELS, width=12, state="readonly").grid(row=0, column=3, padx=6)
        ttk.Label(row1, text="Seed").grid(row=0, column=4, padx=(10,0))
        ttk.Entry(row1, textvariable=self.seed_var, width=8).grid(row=0, column=5, padx=6)

        row2 = ttk.Frame(left); row2.pack(anchor="w", pady=4)
        ttk.Label(row2, text="MCQ").grid(row=0, column=0); ttk.Entry(row2, textvariable=self.mcq_count, width=6).grid(row=0, column=1, padx=6)
        ttk.Label(row2, text="Short").grid(row=0, column=2); ttk.Entry(row2, textvariable=self.short_count, width=6).grid(row=0, column=3, padx=6)
        ttk.Label(row2, text="Long").grid(row=0, column=4); ttk.Entry(row2, textvariable=self.long_count, width=6).grid(row=0, column=5, padx=6)

        row3 = ttk.Frame(left); row3.pack(anchor="w", pady=4)
        ttk.Label(row3, text="Marks MCQ/Short/Long").grid(row=0, column=0, sticky="w")
        ttk.Entry(row3, textvariable=self.marks_mcq, width=6).grid(row=0, column=1, padx=6)
        ttk.Entry(row3, textvariable=self.marks_short, width=6).grid(row=0, column=2, padx=6)
        ttk.Entry(row3, textvariable=self.marks_long, width=6).grid(row=0, column=3, padx=6)

        btns = ttk.Frame(left); btns.pack(anchor="w", pady=6)
        ttk.Button(btns, text="Generate", command=self.generate_exam).grid(row=0, column=0)
        ttk.Button(btns, text="Shuffle", command=self.shuffle_exam).grid(row=0, column=1, padx=6)
        ttk.Button(btns, text="Export .txt", command=self.export_exam).grid(row=0, column=2, padx=6)
        ttk.Button(btns, text="Save JSON", command=self.save_exam_json).grid(row=0, column=3, padx=6)
        ttk.Button(btns, text="Clear", command=lambda: self.exam_preview.delete("1.0","end")).grid(row=0, column=4, padx=6)

        ttk.Label(right, text="Preview").pack(anchor="w")
        self.exam_preview = scrolledtext.ScrolledText(right, wrap="word", height=30)
        self.exam_preview.pack(fill="both", expand=True)

    def build_research_ui(self):
        left = ttk.Frame(self.research_tab, padding=10)
        left.pack(side="left", fill="y")
        right = ttk.Frame(self.research_tab, padding=10)
        right.pack(side="right", fill="both", expand=True)

        self.research_topics = tk.StringVar(value="Deep Learning, Natural Language Processing")
        self.keyword_var = tk.StringVar(value="neural networks, optimization, benchmarks")
        self.method_var = tk.StringVar(value=RESEARCH_METHODS[0])
        self.paper_title = tk.StringVar(value="")

        ttk.Label(left, text="Research Topics").pack(anchor="w")
        self.research_box = scrolledtext.ScrolledText(left, width=48, height=8, wrap="word")
        self.research_box.pack(anchor="w", pady=4)
        self.research_box.insert("1.0", self.research_topics.get())

        ttk.Label(left, text="Preferred Method").pack(anchor="w")
        ttk.Combobox(left, textvariable=self.method_var, values=RESEARCH_METHODS, width=28, state="readonly").pack(anchor="w", pady=2)

        ttk.Label(left, text="Keywords (comma separated)").pack(anchor="w")
        ttk.Entry(left, textvariable=self.keyword_var, width=44).pack(anchor="w", pady=2)

        rbtns = ttk.Frame(left); rbtns.pack(anchor="w", pady=6)
        ttk.Button(rbtns, text="Generate Outlines", command=self.generate_research).grid(row=0, column=0)
        ttk.Button(rbtns, text="Shuffle", command=self.shuffle_research).grid(row=0, column=1, padx=6)
        ttk.Button(rbtns, text="Export .txt", command=self.export_research).grid(row=0, column=2, padx=6)
        ttk.Button(rbtns, text="Clear", command=lambda: self.research_preview.delete("1.0","end")).grid(row=0, column=3, padx=6)

        ttk.Label(right, text="Preview").pack(anchor="w")
        self.research_preview = scrolledtext.ScrolledText(right, wrap="word", height=30)
        self.research_preview.pack(fill="both", expand=True)

    def generate_exam(self):
        try:
            seed = int(self.seed_var.get() or "0")
        except:
            messagebox.showerror("Error", "Seed must be an integer."); return
        random.seed(seed)
        topics = parse_topics(self.syllabus_box.get("1.0", "end"))
        if not topics:
            messagebox.showwarning("Empty", "Please enter syllabus topics."); return
        try:
            mcq_n = max(0, int(self.mcq_count.get()))
            short_n = max(0, int(self.short_count.get()))
            long_n = max(0, int(self.long_count.get()))
            marks = {"mcq": int(self.marks_mcq.get()), "short": int(self.marks_short.get()), "long": int(self.marks_long.get())}
        except:
            messagebox.showerror("Error", "Enter valid numbers for counts/marks."); return
        bloom = self.bloom_var.get() if self.bloom_var.get() in BLOOM_LEVELS else "Understand"
        diff = self.diff_var.get() if self.diff_var.get() in DIFFICULTIES else "Medium"
        pick_mcq = round_robin(topics, mcq_n)
        pick_short = round_robin(topics, short_n)
        pick_long = round_robin(topics, long_n)
        mcqs = [gen_mcq(t, bloom, diff, topics) for t in pick_mcq]
        shorts = [gen_short(t, bloom, diff) for t in pick_short]
        longs = [gen_long(t, bloom, diff) for t in pick_long]
        paper = format_exam(self.course_var.get(), self.title_var.get(), self.date_var.get(), mcqs, shorts, longs, marks)
        self.exam_data = {"course": self.course_var.get(), "title": self.title_var.get(), "date": self.date_var.get(),
                          "mcq": mcqs, "short": shorts, "long": longs, "marks": marks}
        self.exam_preview.delete("1.0", "end")
        self.exam_preview.insert("1.0", paper)

    def shuffle_exam(self):
        self.seed_var.set(str(random.randint(0, 10**6)))
        self.generate_exam()

    def export_exam(self):
        txt = self.exam_preview.get("1.0", "end").strip()
        if not txt:
            messagebox.showinfo("Info", "Generate first."); return
        name = f"Exam_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=name, filetypes=[("Text Files","*.txt"),("All Files","*.*")])
        if not path: return
        try:
            with open(path, "w", encoding="utf-8") as f: f.write(txt)
            messagebox.showinfo("Saved", path)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_exam_json(self):
        data = getattr(self, "exam_data", None)
        if not data:
            messagebox.showinfo("Info", "Generate first."); return
        name = f"Exam_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile=name, filetypes=[("JSON","*.json")])
        if not path: return
        try:
            with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2)
            messagebox.showinfo("Saved", path)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def generate_research(self):
        topics = parse_topics(self.research_box.get("1.0","end"))
        if not topics:
            messagebox.showwarning("Empty", "Enter at least one topic."); return
        kws = [k.strip() for k in self.keyword_var.get().split(",") if k.strip()]
        method = self.method_var.get() if self.method_var.get() in RESEARCH_METHODS else RESEARCH_METHODS[0]
        lines = []
        for topic in topics:
            title = random.choice(RESEARCH_TITLES).format(topic=topic)
            abstract = random.choice(RESEARCH_ABSTRACTS).format(topic=topic)
            outline = [s.format(topic=topic) for s in RESEARCH_SECTIONS]
            lines.append(format_research(title, topic, method, kws or ["research", topic], abstract, outline))
            lines.append("\n" + "="*100 + "\n")
        self.research_preview.delete("1.0","end")
        self.research_preview.insert("1.0", "\n".join(lines))

    def shuffle_research(self):
        self.keyword_var.set(self.keyword_var.get())
        self.generate_research()

    def export_research(self):
        txt = self.research_preview.get("1.0", "end").strip()
        if not txt:
            messagebox.showinfo("Info", "Generate first."); return
        name = f"Research_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=name, filetypes=[("Text Files","*.txt"),("All Files","*.*")])
        if not path: return
        try:
            with open(path, "w", encoding="utf-8") as f: f.write(txt)
            messagebox.showinfo("Saved", path)
        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    App().mainloop()

