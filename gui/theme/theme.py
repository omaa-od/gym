from gui.theme.colors import Colors
from gui.theme.typography import Typography
from gui.theme.dimensions import Dimensions
from gui.theme.animations import Animations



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