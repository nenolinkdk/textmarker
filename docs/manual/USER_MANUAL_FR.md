# Nenolink Text Tools v0.5 – guide utilisateur

Ce guide hors ligne décrit la révision locale des traductions. La langue de l’interface, la langue source et la langue cible sont enregistrées séparément.

## Fichiers et schémas

Text Marker accepte DOCX/TXT et une liste d’expressions CSV, MD ou TXT. Translation Risk Scanner exige exactement `expression,category,color,severity,explanation,suggestion,enabled` et produit un DOCX marqué ainsi que des CSV d’occurrences et, si demandé, de synthèse. Language Interference Scanner exige `rule_id,expression,language,category,severity,color,explanation,suggestion,enabled`. Les rule packs canoniques ont onze colonnes distinctes; ne mélangez pas les trois formats. Les sorties sont écrites dans de nouveaux fichiers et l’original est conservé.

## Modules et lecture linguistique

Dashboard et Project Workflow réunissent projet, langues, dossiers, règles et DOCX. Risk Scanner signale des faux amis et des ressemblances trompeuses entre langues proches; un résultat est une hypothèse à vérifier, jamais une erreur confirmée. Interference Scanner produit des candidats RED/ORANGE/YELLOW; les mots nordiques communs peuvent être corrects. Word Index compte les mots d’un DOCX/TXT avec ou sans mots vides danois/norvégiens et exporte CSV/TXT pour examiner la terminologie et l’interférence.

File Inventory conserve les chemins locaux et indique les fichiers manquants. Terminology gère concepts, termes multilingues, statuts et import CSV mappé dans SQLite, sans fusion automatique. Glossaries & Rules valide et gère les rule packs. Prompt Library et Prompt Builder construisent des prompts locaux modifiables sans service distant. Settings enregistre langue et dossiers; Help ouvre la procédure hors ligne appropriée.

## Tutoriels

1. Révision norvégien–danois: ouvrir Risk Scanner, choisir le DOCX norvégien et `data/examples/risk_rules_no_da.csv`, lancer, puis comparer chaque surlignage au texte danois.
2. Interférence: choisir le CSV à neuf colonnes, filtrer les catégories, lancer et lire l’explication; un candidat n’est pas une faute.
3. Word Index: choisir `nb` ou `da`, activer/désactiver les mots vides, exporter et examiner les fréquences.
4. Terminology: créer un concept, ajouter deux langues, mapper le CSV client, examiner les doublons et exporter.
5. Text Marker: sélectionner DOCX et liste d’expressions, lancer et ouvrir le nouveau document.
6. Règles: copier l’exemple, conserver les en-têtes exacts, enregistrer en UTF-8 et corriger les lignes invalides.
7. Prompt Library/Builder: choisir un modèle, `nb`→`da`, genre et critères, modifier l’aperçu, enregistrer puis exporter en TXT.

## Limites

Les schémas CSV invalides sont refusés. Chaque résultat automatique exige une vérification linguistique et l’ouverture finale dans Word reste un contrôle manuel.
Couleurs de Text Marker : le TXT peut utiliser `expression%couleur` et le CSV la colonne `color`. Sans couleur, `yellow` est utilisé. Utilisez `%%` pour un signe pourcentage littéral.
## Terminologie

Ouvrez Terminologie, cliquez sur **Charger les termes d’exemple**, vérifiez les cinq entrées, sélectionnez un concept, modifiez ou ajoutez des termes, importez éventuellement votre propre CSV et exportez. Charger les termes d’exemple utilise directement le CSV intégré ; Importer CSV concerne un fichier externe avec aperçu et mappage. Les dix colonnes canonical sont `concept_id`, `term_id`, `language`, `term`, `definition`, `subject_field`, `source_reference`, `approval_status`, `client_id` et `project_id`.
## Glossaires et règles

Une règle est une expression vérifiable ; un pack de règles regroupe des règles pour une paire de langues ou un objectif. Cliquez sur **Charger les règles d’exemple** pour cinq règles de démonstration sans sélecteur de fichier, ou utilisez **Importer CSV** pour vos propres fichiers. Sélectionnez les règles pour voir leurs détails, activez/désactivez-les et associez les packs à un profil de projet. L’association ne lance pas d’analyse. Les formats Translation Risk, Language Interference, canonical rule-pack et glossary sont différents.
Un concept porte le sens commun ; un terme est une désignation concrète ; une traduction est le terme dans une autre langue ; un synonyme est un autre terme dans la même langue. Exemple : le concept « salutation » comporte `Hello` en anglais et `Hej` en danois.
## Contrôle PDF–DOCX

Choisissez Contrôle PDF–DOCX dans la navigation principale. Sélectionnez le PDF original et le DOCX converti, ou cliquez sur **Charger la paire d’exemple**. Examinez les résultats et utilisez **Créer un DOCX marqué** pour une copie de contrôle séparée. Les marqueurs sont courts et colorés : magenta pour un texte manquant, bleu pour un texte modifié, orange pour un texte ajouté et violet pour un texte répété. Choisissez les commentaires Word : **Tous les résultats**, **Résultats importants uniquement** ou **Aucun** ; seuls les ancrages sûrs reçoivent un commentaire et les autres nécessitent un contrôle manuel. Exportez en CSV ou HTML. Les fichiers originaux ne sont jamais modifiés.
# Diagnostic du texte PDF (I.8B24B)

Choisissez un PDF et lancez le diagnostic. Le programme compare PyMuPDF et pypdf, affiche les résultats par page et exporte en CSV/HTML. Les résultats sont des avertissements, pas nécessairement des erreurs. Utilisez un contrôle manuel ou l’OCR si nécessaire.

## Mots et expressions sensibles

Dans Text Marker, cliquez sur **Marquer les mots et expressions sensibles**. La liste danoise signale les occurrences en jaune et enregistre un DOCX séparé. Il s’agit d’avertissements linguistiques à vérifier dans leur contexte; le texte n’est jamais modifié automatiquement.
# Glossaire de traduction

Ouvrez le module entre Terminologie et Glossaires et règles. Chargez un glossaire Excel local et un document. Les résultats directs apparaissent d’abord; les expressions liées peuvent être désactivées. Cliquez ou survolez un résultat pour voir les traductions. Une copie Word séparée peut recevoir des commentaires, sans modifier l’original.
