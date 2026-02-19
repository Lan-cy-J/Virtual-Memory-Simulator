import tkinter as tk
from tkinter import ttk, messagebox
from memory_simulator import MemorySimulator
import matplotlib.pyplot as plt
import pyttsx3

class SimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Integrated Virtual Memory Management Simulator")

        self.sim = None
        self.fault_history = []
        self.engine = pyttsx3.init()

        # -------- TITLE --------
        title = ttk.Label(root, text="Virtual Memory & Thrashing Simulator", font=("Arial", 16, "bold"))
        title.pack(pady=8)

        # -------- INPUT SECTION --------
        input_frame = ttk.LabelFrame(root, text="Simulation Input")
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Reference String:").grid(row=0, column=0, padx=5, pady=5)
        self.ref_entry = ttk.Entry(input_frame, width=40)
        self.ref_entry.insert(0, "7 0 1 2 0 3 0 4 2 3")
        self.ref_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Frames:").grid(row=1, column=0, padx=5, pady=5)
        self.frame_entry = ttk.Entry(input_frame, width=10)
        self.frame_entry.insert(0, "3")
        self.frame_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(input_frame, text="Algorithm:").grid(row=2, column=0, padx=5, pady=5)
        self.algobox = ttk.Combobox(input_frame, values=["FIFO", "LRU"], state="readonly")
        self.algobox.grid(row=2, column=1, sticky="w", padx=5, pady=5)
        self.algobox.current(0)

        btns = ttk.Frame(input_frame)
        btns.grid(row=3, column=0, columnspan=2, pady=5)

        ttk.Button(btns, text="Start", command=self.start_sim).grid(row=0, column=0, padx=5)
        ttk.Button(btns, text="Reset", command=self.reset_sim).grid(row=0, column=1, padx=5)
        ttk.Button(btns, text="Algorithm Info", command=self.show_info).grid(row=0, column=2, padx=5)

        # -------- MEMORY DISPLAY --------
        mem_frame = ttk.LabelFrame(root, text="Memory Frames")
        mem_frame.pack(fill="x", padx=10, pady=5)

        self.frame_labels = []
        for i in range(8):
            lbl = ttk.Label(mem_frame, text="-", borderwidth=2, relief="solid", width=6, anchor="center")
            lbl.pack(side="left", padx=4, pady=10)
            self.frame_labels.append(lbl)

        # -------- STATUS --------
        status_frame = ttk.LabelFrame(root, text="System Status")
        status_frame.pack(fill="x", padx=10, pady=5)

        self.hit_label = ttk.Label(status_frame, text="Hits: 0")
        self.hit_label.pack(side="left", padx=10)

        self.fault_label = ttk.Label(status_frame, text="Faults: 0")
        self.fault_label.pack(side="left", padx=10)

        self.thrash_label = ttk.Label(status_frame, text="Thrashing: NO", foreground="green")
        self.thrash_label.pack(side="right", padx=10)

        # -------- CONTROLS --------
        control_frame = ttk.Frame(root)
        control_frame.pack(pady=10)

        ttk.Button(control_frame, text="Next Step", command=self.next_step).grid(row=0, column=0, padx=5)
        ttk.Button(control_frame, text="Fault Graph", command=self.show_graph).grid(row=0, column=1, padx=5)
        ttk.Button(control_frame, text="Explain", command=self.speak_status).grid(row=0, column=2, padx=5)

    # -------- FUNCTIONS --------

    def start_sim(self):
        try:
            ref = list(map(int, self.ref_entry.get().split()))
            frames = int(self.frame_entry.get())
            algo = self.algobox.get()

            self.sim = MemorySimulator(frames, ref, algo)
            self.fault_history.clear()

            for lbl in self.frame_labels:
                lbl.config(text="-")

        except:
            messagebox.showerror("Error", "Invalid input!")

    def reset_sim(self):
        self.sim = None
        self.fault_history.clear()
        for lbl in self.frame_labels:
            lbl.config(text="-")
        self.hit_label.config(text="Hits: 0")
        self.fault_label.config(text="Faults: 0")
        self.thrash_label.config(text="Thrashing: NO", foreground="green")

    def next_step(self):
        if not self.sim:
            return

        state = self.sim.next_step()
        if not state:
            messagebox.showinfo("Done", "Simulation complete")
            return

        for i, lbl in enumerate(self.frame_labels):
            if i < len(state["memory"]):
                lbl.config(text=str(state["memory"][i]))
            else:
                lbl.config(text="-")

        self.hit_label.config(text=f"Hits: {state['hits']}")
        self.fault_label.config(text=f"Faults: {state['faults']}")

        self.fault_history.append(state["faults"])

        if state["thrashing"]:
            self.thrash_label.config(text="Thrashing: YES", foreground="red")
        else:
            self.thrash_label.config(text="Thrashing: NO", foreground="green")

        self.last_state = state

    def show_graph(self):
        if not self.fault_history:
            return
        plt.plot(self.fault_history)
        plt.title("Page Fault Growth")
        plt.xlabel("Steps")
        plt.ylabel("Fault Count")
        plt.show()

    def speak_status(self):
        if not hasattr(self, "last_state"):
            return
        text = f"Page {self.last_state['page']} caused a {self.last_state['status']}."
        if self.last_state["thrashing"]:
            text += " Thrashing detected."
        self.engine.say(text)
        self.engine.runAndWait()

    def show_info(self):
        info = (
            "FIFO: Replaces oldest page in memory.\n\n"
            "LRU: Replaces least recently used page.\n\n"
            "Thrashing occurs when excessive page faults reduce system performance."
        )
        messagebox.showinfo("Algorithm Info", info)

# -------- RUN APP --------
root = tk.Tk()
app = SimulatorGUI(root)
root.mainloop()
