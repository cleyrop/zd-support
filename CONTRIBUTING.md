# Contribuer

## Où vit le code

zd-support est développé sur la forge de Cleyrop. Sa copie publique, en lecture
seule, est `https://code.cleyrop.tech/zd-support` :

```sh
git clone https://code.cleyrop.tech/zd-support.git
```

Le dépôt GitHub `cleyrop/zd-support` reçoit chaque branche et chaque tag de la
forge et porte les releases. Ne rien pousser directement sur GitHub : le miroir ne
force jamais, une branche modifiée sur GitHub divergerait et ne serait plus mise à jour.

## Contributions externes

Ouvrir une issue ou une pull request sur GitHub, ou envoyer un patch
(`git format-patch`) à `opensource@cleyrop.com`. Un mainteneur reprend la
modification sur la forge, où elle passe la CI et la file de merge ; la pull
request GitHub est ensuite fermée avec un lien vers le commit intégré.

## Modifier le code

Utiliser des commits atomiques au format Conventional Commits (`feat`, `fix`,
`docs`, `test`, `ci`, `chore`), avec un scope si utile. Une modification doit
inclure ses tests pertinents et sa documentation.

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo deny --locked check advisories licenses sources
python3 -m unittest discover -s scripts -p 'test_*.py' -v
go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 -shellcheck=
```

Les tests HTTP utilisent exclusivement des serveurs locaux et des identifiants fictifs.
Ne jamais ajouter une session Zendesk, un certificat privé ou une clé au dépôt.

## Publier

1. Mettre à jour `Cargo.toml`, `Cargo.lock`, `CHANGELOG.md` et `RELEASE_NOTES.md`.
2. Faire intégrer les changements sur `main` par la file de merge de la forge.
3. Taguer le commit intégré sur la forge, avec Touch ID :
   `forge tag create vX.Y.Z --at <commit> -m 'release: vX.Y.Z'`
   (version stable uniquement, sans suffixe `-rc`).
   La forge signe le tag et le pousse sur GitHub par son miroir.
4. Suivre le workflow Release sur GitHub, déclenché par l’arrivée du tag. Une
   exécution manuelle est possible uniquement en sélectionnant ce tag, pas `main`.

La release vérifie que le commit est dans `main`, réexécute la CI, compile les
quatre plateformes, signe et notarise les binaires macOS, calcule SHA256SUMS,
atteste les fichiers finaux et publie une release GitHub après chargement des actifs.
Les actions sont épinglées sur des SHA. Les jobs sans publication ont un token
en lecture seule. Le job de signature utilise un trousseau temporaire supprimé
dans un bloc de nettoyage, puis le runner GitHub est détruit.

Les cinq secrets `APPLE_*` sont fournis par l’organisation. L’environnement
`release` n’autorise que les tags `v*`. Les signatures Apple identifient le
titulaire du certificat fourni ; la provenance GitHub identifie le dépôt et le workflow.
Un binaire CLI autonome dans un ZIP ne reçoit pas de ticket staplé : sa
notarisation est enregistrée auprès d’Apple et peut nécessiter une connexion réseau.

Une release déjà publiée ne doit jamais être modifiée ni son tag déplacé.
En cas d’échec avant publication, examiner l’exécution et l’éventuel brouillon
avant toute nouvelle tentative. Le workflow refuse de remplacer une release existante.
