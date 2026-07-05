# vérifier une confirmation pour passer à l'exo suivant

# pour modifier en cas de changement de poid au sein d'une meme série ?
# préremplir certaines données comme le poids : utile de modifier auto
# afficher le message d'augementer la charge au prochain workout dans l'historique
# avoir un moyen de consulter directement les deux json

# je voudrais implémenter la durée de la séance 

**stats**
utilité des rir ?

le volume par exercice est un pourcentage du volume total (idem pour les groupes musuclaires)
refaire les stats car inutiles
voir le nombre de set et rep par muscle par semaine
stat hebdo bien plus utile, et à comparer avec les autres semaines pour voir la progression plus ou moins rapide de certains groupes
durée par séance moyenne
stat de temps de repos
utilité des stats par exo pour voir la progression, afficher les reps, la charge, les rir, (le temps de repos ?), la dernière fois que l'exo a été fait, le tout dans workout ui



    (timer intégré pour les exo)

# afficher la range avec l'exo

# exo libres

    (ajouter un moyen de manipuler la database pour pallier les erreurs)
# gérer les séances vides 
# sélectionner les séances dans l'historique avec la plus récente en bas 


# revoir les json avec les exos
# trier par nom plutot que par id

**revoir exercice ui / add exercise pour l'affichage et select le muscle dans une liste avec enumerate et list() + choice loop**

# try pour l'historique si on ne choisi rien break




vérifier que l'indication de surcharge progressive soit correctement affiché à coté de l'exo si on a raté ou réussi la séance précédente, si on a rien fait il doit rester, si on a raté il doit partir et diminuer la charge, si on a réussi au dessus du seuil min il doit juste partir 



utiliser workout id et pas id tout court pour que les différents sets soient dans le meme workout

recommencer un exo ne change rien car les séries sont comptabilisées indépendamment les unes des autres

vérifier que get last working wheigt et should increase ne prenne pas celui de la séance pour dire de changer la surcharge (ou pas?)

**revoir l'affichage de l'historique en tableau si possible le plus compact possible**


workout id si on ne follow pas le programme ? rendre ca non lié au programme
programme libre 
exo inconnu par groupe msuculaire (01, 02 etc)
-> pas utile : prendre un exo similaire à la place, le programme est juste le type de séance de la semaine

**Export de la database dans un fichier excel**

**revoir le menu et l'ordre**

**peaufinner l'ui pour passser de fonctionnel à stylé**



**choix a chaque exo pour unilatéral ou non**


à revoir : 
    - get_total_sets ()
    -
