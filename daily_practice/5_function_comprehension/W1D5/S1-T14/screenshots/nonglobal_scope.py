# Enclosing scope using 'nonlocal' in nested functions
def outer_counter():
    step = 0              # enclosing variable inside outer function

    def next_step():
        nonlocal step     # updates 'step' from outer_counter()
        step += 1
        print("Step number:", step)

    next_step()
    next_step()

outer_counter()