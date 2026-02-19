class MemorySimulator:
    def __init__(self, frames, reference_string, algorithm="FIFO"):
        self.frames = frames
        self.reference_string = reference_string
        self.algorithm = algorithm

        self.memory = []
        self.page_faults = 0
        self.page_hits = 0
        self.step = 0
        self.history = []
        self.time = {}

        # Thrashing detection variables
        self.fault_window = []
        self.window_size = 4
        self.thrashing = False

    def next_step(self):
        if self.step >= len(self.reference_string):
            return None

        page = self.reference_string[self.step]
        status = ""

        # HIT case
        if page in self.memory:
            self.page_hits += 1
            status = "HIT"
            if self.algorithm == "LRU":
                self.time[page] = self.step

        # FAULT case
        else:
            self.page_faults += 1
            status = "FAULT"

            if len(self.memory) < self.frames:
                self.memory.append(page)
            else:
                if self.algorithm == "FIFO":
                    self.memory.pop(0)
                    self.memory.append(page)

                elif self.algorithm == "LRU":
                    lru_page = min(self.time, key=self.time.get)
                    index = self.memory.index(lru_page)
                    self.memory[index] = page
                    del self.time[lru_page]

        # update time for LRU tracking
        self.time[page] = self.step

        # Thrashing detection (Page Fault Frequency)
        self.fault_window.append(1 if status == "FAULT" else 0)
        if len(self.fault_window) > self.window_size:
            self.fault_window.pop(0)

        if sum(self.fault_window) >= 3:
            self.thrashing = True
        else:
            self.thrashing = False

        # Save step history
        snapshot = {
            "step": self.step,
            "page": page,
            "memory": self.memory.copy(),
            "status": status,
            "hits": self.page_hits,
            "faults": self.page_faults,
            "thrashing": self.thrashing
        }

        self.history.append(snapshot)
        self.step += 1

        return snapshot
