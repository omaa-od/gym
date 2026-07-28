from ui.theme.colors import Colors
from ui.theme.typography import Typography
from ui.theme.dimensions import Dimensions
from ui.theme.animations import Animations



class AppTheme:
    """
    Objet regroupant tous les thèmes.

    Les widgets n'ont besoin que de cet objet.
    """


    def __init__(self):

        self.colors = Colors

        self.typography = Typography

        self.dimensions = Dimensions

        self.animations = Animations



# Instance globale utilisée partout

app_theme = AppTheme()