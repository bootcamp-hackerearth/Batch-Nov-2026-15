# Set: automatically removes duplicates and supports math operations
shift_a_items = {"STEEL-01", "COPPER-02", "STEEL-01"}  # duplicate removed
shift_b_items = {"COPPER-02", "BOLT-05"}

print("Unique Shift A:", shift_a_items)
print("All items (Union |):", shift_a_items | shift_b_items)
print("Common items (Intersection &):", shift_a_items & shift_b_items)
print("Only in Shift A (Difference -):", shift_a_items - shift_b_items)