from memory_simulator import MemorySimulator

# Example reference string
ref = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3]

# Create simulator object
sim = MemorySimulator(frames=3, reference_string=ref, algorithm="LRU")

print("\n--- STEP BY STEP MEMORY SIMULATION ---\n")

while True:
    state = sim.next_step()
    if not state:
        break

    print(f"Step {state['step']} | Page {state['page']} | {state['status']}")
    print("Frames:", state["memory"])
    print("Hits:", state["hits"], "Faults:", state["faults"])

    if state["thrashing"]:
        print("⚠ THRASHING DETECTED")

    print("-"*35)

print("\nSimulation Complete")
