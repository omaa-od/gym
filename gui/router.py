import flet as ft


class Router:
    """
    Gestionnaire de navigation.

    Son rôle :
    - recevoir une demande de changement de page
    - supprimer l'ancienne vue
    - afficher la nouvelle

    Les pages ne se connaissent pas entre elles.
    Elles parlent uniquement au Router.
    """



    def __init__(self, page, session):
        """
        page :
            objet principal Flet fourni par l'application.

        session :
            état global partagé.
        """

        self.page = page
        self.session = session


        # Dictionnaire associant un nom de page
        # à une fonction qui crée cette page.

        self.routes = {
            "home": self.home_page,
            # Les autres seront ajoutées ensuite :
            # "workout": self.workout_page,
            # "history": self.history_page,
        }



    def navigate(self, route):
        """
        Change la page affichée.

        Exemple :
        router.navigate("home")
        """

        if route not in self.routes:
            raise ValueError(
                f"Route inconnue : {route}"
            )


        # On mémorise la page actuelle
        self.session.current_page = route


        # On vide l'écran
        self.page.clean()


        # On construit la nouvelle page
        new_view = self.routes[route]()


        # On l'ajoute à Flet
        self.page.add(new_view)



    def home_page(self):
        """
        Page temporaire de test.

        Elle sera remplacée ensuite par :
        gui/pages/home_page.py
        """

        return ft.Container(
            content=ft.Text(
                "HOME PAGE",
                size=40
            ),
            alignment=ft.Alignment.CENTER,
            expand=True
        )