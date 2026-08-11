
def choice_loop(prompt, size):
    while True:
        try:
            choice = int(input(prompt))
            if choice == 0:
                return None
            elif choice in range(size + 1):
                break
            else:
                print("Hors liste")
        except ValueError:
            print("Entrée invalide")
    return choice


def input_type_with_default(prompt, converter, default=None):
    while True:
        try:
            if default is None:
                value = input(f"{prompt} : ")
            else:
                value = input(f"{prompt} [{default}] : ")
                if value.strip() == "":
                    return default

            return converter(value)

        except ValueError:
            print("Entrée invalide")
