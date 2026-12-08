"""Articles éducatifs insérés dans la base au premier lancement.
Format : (titre, contenu, catégorie). Les paragraphes sont séparés par une ligne vide ;
une ligne commençant par « - » devient un élément de liste ; « ## » un sous-titre."""

ARTICLES = [
("Comprendre le cycle menstruel",
"""Le cycle menstruel est une série de changements hormonaux qui prépare chaque mois le corps à une éventuelle grossesse. Il se compte à partir du premier jour des règles jusqu'à la veille des règles suivantes.

## Quelle est la durée d'un cycle ?

La durée moyenne est de 28 jours, mais un cycle compris entre 21 et 35 jours chez l'adulte est généralement considéré comme normal. Les règles durent le plus souvent de 3 à 7 jours. Chaque femme a son propre rythme, et celui-ci peut varier légèrement d'un mois à l'autre.

## Pourquoi suivre son cycle ?

- Mieux connaître son rythme et repérer les changements.
- Anticiper l'arrivée des prochaines règles.
- Relier certains symptômes (fatigue, douleurs, humeur) à une phase du cycle.
- Disposer d'informations précises à partager avec un professionnel de santé.

## À retenir

Les estimations calculées par HerCycle sont indicatives : elles reposent uniquement sur les dates que vous avez enregistrées. En cas de doute, parlez-en à un médecin ou à une sage-femme.""",
"Cycle menstruel"),

("Les quatre phases du cycle",
"""Le cycle menstruel se divise en quatre phases, qui se succèdent sous l'effet des hormones.

## 1. La phase menstruelle (jours 1 à 5 environ)

C'est le début du cycle : la muqueuse de l'utérus, qui ne s'est pas transformée en grossesse, s'élimine. Ce sont les règles. Des crampes, de la fatigue ou des maux de dos peuvent apparaître.

## 2. La phase folliculaire (jusqu'à l'ovulation)

Sous l'action de l'hormone FSH, plusieurs follicules mûrissent dans les ovaires, dont un devient dominant. Les œstrogènes augmentent et la muqueuse de l'utérus s'épaissit. Beaucoup de femmes se sentent plus énergiques durant cette phase.

## 3. L'ovulation (vers le milieu du cycle)

Une hausse brutale de l'hormone LH provoque la libération d'un ovocyte. L'ovulation survient en général environ 14 jours avant les règles suivantes, mais sa date varie selon la durée du cycle.

## 4. La phase lutéale (après l'ovulation)

Le follicule vidé se transforme en corps jaune et produit de la progestérone. Si aucune grossesse n'a lieu, les hormones chutent et un nouveau cycle commence. Certaines femmes ressentent alors des symptômes prémenstruels : irritabilité, gonflements, tension des seins.""",
"Cycle menstruel"),

("Les hormones du cycle : qui fait quoi ?",
"""Quatre hormones principales orchestrent le cycle menstruel.

## La FSH (hormone folliculo-stimulante)

Produite par l'hypophyse, elle stimule la maturation des follicules dans les ovaires au début du cycle.

## La LH (hormone lutéinisante)

Également produite par l'hypophyse, elle déclenche l'ovulation lorsque son taux augmente fortement.

## Les œstrogènes

Sécrétés par les ovaires, ils font épaissir la muqueuse de l'utérus et influencent l'énergie, la peau et l'humeur.

## La progestérone

Produite après l'ovulation, elle prépare l'utérus à accueillir un éventuel embryon. Sa baisse en fin de cycle déclenche les règles.

## Pourquoi les symptômes changent-ils ?

Les variations de ces hormones expliquent pourquoi la fatigue, les envies alimentaires, le sommeil ou l'humeur peuvent évoluer au fil du cycle. Noter ses symptômes dans HerCycle aide à repérer ces régularités.""",
"Hormones"),

("Le syndrome des ovaires polykystiques (SOPK)",
"""Le SOPK est un trouble hormonal fréquent : selon les études, il concernerait environ 5 à 13 % des femmes en âge de procréer. Il est souvent sous-diagnostiqué.

## Quels sont les signes possibles ?

- Des cycles irréguliers, rares ou absents.
- Des signes d'excès d'hormones masculines (androgènes) : acné, pilosité excessive, chute de cheveux.
- Une prise de poids ou des difficultés à perdre du poids chez certaines femmes.
- Des difficultés à concevoir.

Tous ces signes ne sont pas présents chez toutes les femmes, et ils peuvent avoir d'autres causes.

## Comment est-il diagnostiqué ?

Seul un professionnel de santé peut poser le diagnostic, en général grâce à un examen clinique, des analyses de sang et une échographie pelvienne. Un cycle irrégulier ne signifie pas automatiquement SOPK.

## Peut-on le prendre en charge ?

Oui. La prise en charge est adaptée à chaque personne : hygiène de vie, activité physique, suivi médical et traitements si nécessaire.

## Rôle de HerCycle

Enregistrer ses dates de règles et ses symptômes permet de montrer à son médecin un historique clair. HerCycle ne pose aucun diagnostic.""",
"SOPK"),

("L'endométriose : mieux la connaître",
"""L'endométriose est une maladie chronique dans laquelle un tissu semblable à la muqueuse de l'utérus se développe en dehors de celui-ci. On estime qu'elle touche environ une femme sur dix.

## Quels sont les symptômes possibles ?

- Des règles très douloureuses qui perturbent la vie quotidienne.
- Des douleurs pelviennes en dehors des règles.
- Des douleurs pendant les rapports sexuels ou à la défécation ou à la miction pendant les règles.
- Une fatigue importante.
- Des difficultés à concevoir.

L'intensité des douleurs ne reflète pas toujours l'étendue de la maladie.

## Pourquoi le diagnostic est-il souvent tardif ?

Les douleurs de règles sont parfois banalisées, ce qui retarde la consultation. L'échographie pelvienne spécialisée et l'IRM aident à poser le diagnostic, qui relève d'un médecin.

## Que faire ?

Si vos règles sont régulièrement très douloureuses, consultez un médecin ou un gynécologue. Noter l'intensité et la date de vos douleurs dans HerCycle peut faciliter la discussion pendant la consultation.""",
"Endométriose"),

("Règles irrégulières, douloureuses ou abondantes : quand consulter ?",
"""Les variations du cycle sont fréquentes, mais certains signes méritent un avis médical.

## Consultez un professionnel de santé si :

- Vos règles disparaissent pendant plus de trois mois sans grossesse.
- Vos cycles durent régulièrement moins de 21 jours ou plus de 35 jours.
- Vos règles durent plus de 7 jours ou sont très abondantes (changement de protection toutes les une à deux heures).
- Vos douleurs sont intenses et ne sont pas soulagées par les moyens habituels.
- Vous avez des saignements entre les règles ou après les rapports.
- Vous avez de la fièvre, des douleurs inhabituelles ou un malaise important.

## En cas d'urgence

Des douleurs très fortes et soudaines, un saignement très abondant ou un malaise nécessitent un avis médical urgent.

HerCycle est un outil d'information et de suivi personnel : il ne remplace pas un avis médical.""",
"Santé féminine"),

("Prendre soin de soi pendant les règles",
"""Chaque femme vit ses règles différemment. Voici quelques gestes simples qui aident souvent à se sentir mieux.

## Soulager les inconforts

- Appliquer de la chaleur (bouillotte) sur le bas du ventre.
- Pratiquer une activité douce comme la marche ou l'étirement.
- Boire suffisamment d'eau et manger de façon équilibrée.
- Se reposer lorsque la fatigue se fait sentir.

## Hygiène

Changez régulièrement de protection hygiénique, quelle qu'elle soit (serviette, tampon, coupe menstruelle), en suivant les recommandations du fabricant. Lavez-vous les mains avant et après.

## Les médicaments

Certains antidouleurs peuvent soulager les crampes, mais demandez conseil à un médecin ou à un pharmacien pour choisir le produit et la dose qui vous conviennent.

## Écouter son corps

Une douleur qui vous empêche de mener votre vie normale n'est pas « normale à supporter ». N'hésitez pas à en parler à un professionnel de santé.""",
"Santé féminine"),
]
