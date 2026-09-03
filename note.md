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







----

prompt chatgpt : 

Je veux que tu m'expliques le code de façon **pragmatique et progressive**, comme tu l'as déjà fait précédemment.

Respecte ces règles :

* Sois **concis**, mais suffisamment détaillé pour que je comprenne réellement.
* Évite les longues explications théoriques.
* Pars de **mon code concret** et explique ce qu'il fait.
* Explique les notions avec des **petits exemples directement liés à mon code**.
* Donne-moi les **règles simples à retenir**, mais explique aussi pourquoi elles existent : je veux comprendre, pas appliquer des recettes aveuglément.
* Quand plusieurs éléments sont liés, montre clairement le **flux entre eux**.
* Utilise des exemples simples, des valeurs concrètes et éventuellement de petits schémas en texte.
* N'explique pas des notions que je n'ai pas besoin de connaître pour répondre à ma question.
* Ne pars pas du principe que je connais Python ou l'architecture logicielle en profondeur.
* Si mon code contient une erreur ou quelque chose de discutable, **signale-le clairement**, même si ce n'est pas directement la question.
* Ne me donne pas une réponse exhaustive sur tout le sujet : réponds **exactement à ma question**.
* Termine sans proposer systématiquement dix sujets supplémentaires. Je te poserai moi-même les questions suivantes.

Mon objectif est de **comprendre le fonctionnement du code et les raisons des choix**, pas simplement de savoir quoi écrire.

Si ma question porte sur un morceau de code précis, commence par me dire **ce que fait ce morceau concrètement**, puis explique pourquoi il est écrit ainsi.






----




saut de charge trop grand
    dans ce cas supprimer compensate
modifier ceiling en fonction de la différence de charge
    pas pour dire qu'elle est valide mais pour valider la charge plus basse 
    

que se passe t il si la charge est échouée que la précédente est égale ou supérieure, est ce qu'il regarde encore avant ? 
    cherche plus loin

has increased a un role précis : afficher une notification au début d'une séance N pour témoigner de l'évolution de working weight entre le début et la fin de la séance N-1. Faudrait il aussi l'afficher dans le cas ou cette augmentation est issue de l'avertissement should_increase_load au début de N-1 provoqué par la réussite au max rep en N-2 pour témoigner de la réussite de la nouvelle charge et de la validation du nouveau working weight ?
    prendre les infos et faire des notifs différentes : 
    
    Je préfère conceptuellement :
    working_weight_before
    working_weight_after
    progression_detected
    progression_type

    avec :

    progression_type =
        NONE
        NATURAL
        PLANNED

    ou, si vous voulez rester très simple :

    has_increased
    increase_was_planned














# Library page

/home/library
la bibliothèque est accessible et depuis le menu et depuis le workout post selection des programmes
depuis le menu la selection d'un exercice permet de le modifier ou supprimmer, il sera également possible d'en ajouter de nouveaux. Idem pour les programmes. 

/home/library/workout
depuis le workout la page sert à selectionner des exercices à ajouter a la séance
la mécanique de recherche est simple : un clavier apparait, on recherche par nom d'exercice, la recherche doit faire un match type ctrl+f 
la sélection doit se faire comme pour la selection des programmes dans la page dédiée
les exercices selectionnés doivent etre ajoutés avec l' id de séance dans set log pour qu'il soit enregistré correctement pour cette séance 





    