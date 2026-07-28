class Colors:
    """
    Palette complète de l'application.

    Toutes les couleurs sont centralisées ici afin de pouvoir
    changer totalement l'identité visuelle sans toucher aux widgets.
    """


    # Background général
    background = "#05070D"
    background_light = "#0B1020"


    # Fenêtres système
    panel_background = "#101827"
    panel_background_transparent = "#CC101827"


    # Bordures
    border = "#263B63"
    border_active = "#00BFFF"


    # Couleurs principales
    primary = "#00BFFF"
    secondary = "#6A5ACD"


    # Accent puissance
    energy = "#8A2BE2"
    warning = "#FFAA00"
    danger = "#FF3B3B"


    # Texte
    text_primary = "#FFFFFF"
    text_secondary = "#A8B3CF"
    text_disabled = "#5C6475"


    # Succès
    success = "#00FF99"



    @staticmethod
    def opacity(hex_color, alpha):
        """
        Transforme une couleur hexadécimale en couleur avec transparence.

        Exemple :
        Colors.opacity("#00BFFF", 0.5)

        retourne :
        "#8000BFFF"
        """

        alpha = int(alpha * 255)

        return (
            f"#{alpha:02X}"
            f"{hex_color.replace('#','')}"
        )