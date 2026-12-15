# Checklist de rendu

## A remettre

- [x] depot lisible avec instructions d'installation : `README.md`, installation verifiee sur un clone neuf (Windows, Python 3.11) ;
- [x] prototype executable sur au moins un dossier complet : `python -m vericlaim.cli --all`, les 4 dossiers synthetiques ;
- [x] schema ou contrat de l'EvidenceStore : `contracts/evidence-store.schema.json`, `src/vericlaim/models.py` ;
- [x] au moins une decision avec citations verifiables : `results/CLM-SYN-001.json` ;
- [x] score de fraude et explication des signaux : `results/CLM-SYN-003.json`, rapport section 10 ;
- [x] cas d'erreur ou de revue humaine : `results/CLM-SYN-002.json` (devis manquant), rapport section 9 ;
- [x] evaluation avec protocole et chiffres : rapport sections 7 et 8, `reports/metrics.json` ;
- [x] limites, cout, latence et risques : rapport section 12 ;
- [ ] presentation de 5 a 8 minutes : pas encore presentee ni chronometree ; plan de demo dans `docs/report/demo-script.md` ;
- [x] aucune donnee personnelle ni secret dans le depot : dossiers 100 % synthetiques, aucun secret trouve ; seules exceptions : noms et e-mails universitaires de l'equipe (demandes dans le rapport) et identite des auteurs Git.

## Format de demonstration

1. Presenter le dossier entrant.
2. Montrer les sorties des specialistes.
3. Montrer l'EvidenceStore et les identifiants de preuves.
4. Afficher la decision, les citations et le score de fraude.
5. Executer un cas degrade et expliquer le comportement attendu.

## Questions de soutenance

- Quelle partie est deterministe et quelle partie est probabiliste ?
- Comment empechez-vous l'arbitre d'utiliser une piece brute ?
- Comment detectez-vous une citation inventee ?
- Quels cas doivent obligatoirement etre transmis a un humain ?
- Qu'avez-vous mesure, et quelles erreurs restent non mesurees ?