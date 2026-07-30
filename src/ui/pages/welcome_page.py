import flet as ft

from collections.abc import Sequence

from ui.pages.shared import placeholder_view, page_content_shell
from ui.components.system.system_button import SystemButton 
from ui.components.system.system_window import SystemWindow
from ui.theme.app_theme import app_theme 
from ui.components.system.app_background import AppBackground
from ui.components.system.system_navigation import SystemNavigationBar

# def game_button(test) :

#     return ft.Button(
#         content=ft.Container(
#                 width=700,
#                 height=420,
    
#                 border_radius=18,
    
#                 gradient=ft.LinearGradient(
#                     begin=ft.Alignment.TOP_CENTER,
#                     end=ft.Alignment.BOTTOM_CENTER,
#                     colors=[
#                         "#4F86B8",
#                         "#4479AA",
#                         "#3A6B99",
#                     ],
#                 ),
    
#                 border=ft.Border.all(
#                     3,
#                     "#9BE7FF",
#                 ),
    
#                 shadow=ft.BoxShadow(
#                     blur_radius=40,
#                     color="#00151F",
#                     spread_radius=2,
#                 ),
    
#                 padding=25,
    
#                 content=ft.Column(
#                     horizontal_alignment=ft.CrossAxisAlignment.CENTER,
#                     controls=[
    
#                         ft.Row(
#                             alignment=ft.MainAxisAlignment.CENTER,
#                             controls=[
#                                 ft.Divider(color="#87E9FF"),
                                
#                                 # ft.Margin(top=30),
                                
#                                 ft.Icon(
#                                     ft.Icons.WARNING_ROUNDED,
#                                     size=52,
#                                     color="#E9F6FF",
#                                         ),
#                                 ft.Text(
#                                     "ALARM",
#                                     size=46,
#                                     weight=ft.FontWeight.BOLD,
#                                     color="white",
#                                 ),
                            
#                         ],
#                     ),
    
#                         ft.Divider(color="#87E9FF"),
    
#                         ft.Container(
#                             expand=True,
#                             margin=ft.Margin(bottom=30),
#                             content=ft.Text(
#                                 "[WELCOME, ",
#                                 size=54,
#                                 weight=ft.FontWeight.BOLD,
#                                 text_align=ft.TextAlign.CENTER,
#                                 spans=[
#                                     ft.TextSpan(
#                                         "PLAYER.]",
#                                         style=ft.TextStyle(
#                                             color="#6CFF1E",
#                                             weight=ft.FontWeight.BOLD,
#                                         ),
#                                     ),
#                                 ],  
#                             ),     
                            
#                         ),
    
                        
#                     ],
#                 ),
#             ),
#     on_click=test
#     )










def button_welcome (activation):
    return ft.Button(
        bgcolor=ft.Colors.TRANSPARENT,
        color=ft.Colors.TRANSPARENT,
        
        style=ft.ButtonStyle(
            enable_feedback=True,
            shape=ft.ContinuousRectangleBorder(radius=0),
            overlay_color=ft.Colors.TRANSPARENT

        ),
        content= # ft.Text ("test"),
        ft.Image(
        src=r"\C:\Users\omjay\gym\src\assets\Screenshot_2026-07-29-08-50-44-385_app.mihon_upscaled.png",
        width=500,
        height=500,
        ),
        on_click=activation,
    )




# def game_alert():

#     return ft.AlertDialog(
#         modal=True,
#         bgcolor=ft.Colors.TRANSPARENT,
#         elevation=0,
#         inset_padding=20,

#         content=ft.Container(
#             width=700,
#             height=420,

#             border_radius=18,

#             gradient=ft.LinearGradient(
#                 begin=ft.Alignment.TOP_CENTER,
#                 end=ft.Alignment.BOTTOM_CENTER,
#                 colors=[
#                     "#4F86B8",
#                     "#4479AA",
#                     "#3A6B99",
#                 ],
#             ),

#             border=ft.Border.all(
#                 3,
#                 "#9BE7FF",
#             ),

#             shadow=ft.BoxShadow(
#                 blur_radius=40,
#                 color="#00151F",
#                 spread_radius=2,
#             ),

#             padding=25,

#             content=ft.Column(
#                 horizontal_alignment=ft.CrossAxisAlignment.CENTER,
#                 controls=[

#                     ft.Row(
#                         alignment=ft.MainAxisAlignment.CENTER,
#                         controls=[
#                             ft.Divider(color="#87E9FF"),
                            
#                             # ft.Margin(top=30),
                            
#                             ft.Icon(
#                                 ft.Icons.WARNING_ROUNDED,
#                                 size=52,
#                                 color="#E9F6FF",
#                                     ),
#                             ft.Text(
#                                 "ALARM",
#                                 size=46,
#                                 weight=ft.FontWeight.BOLD,
#                                 color="white",
#                             ),
                        
#                     ],
#                 ),

#                     ft.Divider(color="#87E9FF"),

#                     ft.Container(
#                         expand=True,
#                         margin=ft.Margin(bottom=30),
#                         content=ft.Text(
#                             "[WELCOME, ",
#                             size=54,
#                             weight=ft.FontWeight.BOLD,
#                             text_align=ft.TextAlign.CENTER,
#                             spans=[
#                                 ft.TextSpan(
#                                     "PLAYER.]",
#                                     style=ft.TextStyle(
#                                         color="#6CFF1E",
#                                         weight=ft.FontWeight.BOLD,
#                                     ),
#                                 ),
#                             ],  
#                         ),     
                        
#                     ),

                    
#                 ],
#             ),
#         ),
#         open=True
#     )






@ft.component
def WelcomePage():
    page = ft.context.page
    test =lambda e: page.navigate("/home")
    route=ft.use_view_path(),
    actions=[
        button_welcome(test)
        # SystemButton(
        #     content="welcome",
        #     on_click=lambda e: page.navigate("/home"),
        # )

]
    action_controls = list(actions)

    content = ft.Column(
        controls=[
            # game_alert(),

            # ft.Container(
            #     height=1,
            #     bgcolor=app_theme.colors.border,
                

            # ),
            ft.Column(
                controls=action_controls,
                spacing=app_theme.dimensions.spacing_sm,
            ),
        ],
        spacing=app_theme.dimensions.spacing_md,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        tight=True,
    )

    window = SystemWindow(
        content=content
    )

    return page_content_shell(
        route=route,
        content=content,
        can_pop=False,
        show_navigation=False,
    )





# def page_content_shell(
#     *,
#     route: str,
#     content: ft.Control,
#     show_navigation: bool = True,
#     can_pop: bool = True,
# ) -> ft.View:
#     """Construit la View commune de l'application.

#     La View assure quatre responsabilités purement visuelles :
#     - SafeArea pour les zones système Android/iOS ;
#     - background global ;
#     - largeur responsive du contenu ;
#     - navigation principale persistante sur les pages concernées.
#     """

#     responsive_content = ft.ResponsiveRow(
#         columns=12,
#         controls=[
#             ft.Container(
#                 content=content,
#                 col={
#                     ft.ResponsiveRowBreakpoint.XS: 12,
#                     ft.ResponsiveRowBreakpoint.SM: 11,
#                     ft.ResponsiveRowBreakpoint.MD: 10,
#                     ft.ResponsiveRowBreakpoint.LG: 9,
#                     ft.ResponsiveRowBreakpoint.XL: 8,
#                 },
#             )
#         ],
#         alignment=ft.MainAxisAlignment.CENTER,
#         run_spacing=app_theme.dimensions.spacing_md,
#     )

#     return ft.View(
#         route=route,
#         scroll=ft.ScrollMode.ADAPTIVE,
#         can_pop=can_pop,
#         bgcolor=app_theme.colors.background,
#         navigation_bar=(
#             SystemNavigationBar(current_route=route)
#             if show_navigation
#             else None
#         ),
#         controls=[
#             ft.SafeArea(
#                 expand=True,
#                 content=AppBackground(
#                     content=ft.Container(
#                         expand=True,
#                         padding=app_theme.dimensions.page_padding,
#                         content=responsive_content,
#                     ),
#                 ),
#             )
#         ],
#     )


