<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
    <img alt="zd-support" src="assets/logo/logo-light.svg" width="320">
  </picture>
</p>

# zd-support

CLI Rust pour l’API Requests de Zendesk. Portail par défaut :
`https://support.outscale.com`.

Code source : [code.cleyrop.tech/zd-support](https://code.cleyrop.tech/zd-support),
sous licence MIT. Contributions : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Installation

Les [releases GitHub](https://github.com/cleyrop/zd-support/releases) contiennent
les binaires macOS Apple Silicon/Intel et Linux ARM64/x86_64. Les binaires macOS
sont signés Developer ID et notarisés ; chaque archive est attestée par GitHub.
Linux est compilé sur Ubuntu 24.04 (glibc 2.39) ; utiliser une distribution compatible.
Windows n’est pas distribué ni validé pour cette première release.

Exemple pour macOS Apple Silicon, avec GitHub CLI installé :

```sh
gh release download v0.4.0 --repo cleyrop/zd-support \
  --pattern 'zd-support-v0.4.0-aarch64-apple-darwin.zip' --pattern SHA256SUMS
gh attestation verify zd-support-v0.4.0-aarch64-apple-darwin.zip --repo cleyrop/zd-support
unzip zd-support-v0.4.0-aarch64-apple-darwin.zip
mkdir -p "$HOME/.local/bin"
install -m 755 zd-support-v0.4.0-aarch64-apple-darwin/zd-support "$HOME/.local/bin/zd-support"
```

Ajouter `~/.local/bin` au `PATH` si nécessaire. Pour Intel, remplacer `aarch64`
par `x86_64`. Pour Linux, choisir l’archive `*-unknown-linux-gnu.tar.gz` puis
utiliser `tar -xzf ARCHIVE`. Les archives incluent les licences des dépendances
et les sources correspondantes des dépendances MPL.

Pour compiler depuis les sources : Rust 1.100.0, épinglé dans `rust-toolchain.toml`.
Un navigateur est nécessaire uniquement pour le mode OAuth facultatif.

```sh
cargo install --locked --path .
zd-support --help
```

Sur la machine de développement, le SDK macOS 27.2 sélectionné par défaut est
incompatible avec le linker installé. Le build est validé avec :

```sh
SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk \
  cargo install --locked --path .
```

## Version et mise à jour

```sh
zd-support version
zd-support version --json
zd-support self-update --check
zd-support self-update
zd-support self-update --check --json
```

`version` fonctionne hors ligne, sans ouvrir la session support. `--version` reste disponible.
`self-update` choisit la dernière release stable et immuable du dépôt officiel,
pour la plateforme du binaire exécuté. Il ne rétrograde jamais et n’installe pas de préversion.
La vérification seule (`--check`) ne télécharge aucune archive et ne remplace aucun fichier.

La mise à jour est autonome : aucun `gh`, `curl`, `tar` ou `unzip` n’est requis.
Elle vérifie les empreintes SHA-256 des métadonnées GitHub et du fichier `SHA256SUMS`,
puis celle de l’archive téléchargée. Tous les téléchargements passent par HTTPS,
avec redirections limitées aux hôtes de releases GitHub. Sur macOS, la signature
Apple doit aussi correspondre au Developer ID Cleyrop. Les attestations Sigstore
restent disponibles pour une vérification manuelle avec `gh attestation verify` ;
`self-update` ne les vérifie pas et fait confiance aux métadonnées GitHub via HTTPS.

Seul l’exécutable attendu est extrait ; les chemins de l’archive ne sont jamais
utilisés comme destinations. Sa version et son exécution sont vérifiées avant un
remplacement atomique. En cas d’échec avant ce remplacement, l’ancien binaire
reste intact. Les sessions Zendesk ne sont ni lues ni modifiées. L’installation
doit être accessible en écriture ; aucun `sudo` n’est lancé automatiquement.
Pour Homebrew, Nix ou Snap, utiliser le gestionnaire de paquets.
Les appels GitHub sont anonymes et soumis à sa limite de requêtes.

La version 0.3.6 ne possède pas `self-update` : installer 0.4.0 une première fois
avec les instructions ci-dessus, puis utiliser cette commande pour les versions suivantes.

## Mesures de taille

Mesures locales du 2 novembre 2026, même cible `aarch64-apple-darwin`, Rust 1.90.0
et SDK macOS 26.5. Exécutables locaux avant signature Developer ID : les tailles
peuvent différer des archives publiées et des autres plateformes. Mo = 1 000 000 octets.

| Variante | Exécutable | Gain sur 0.3.6 |
| --- | ---: | ---: |
| 0.3.6, réglages initiaux | 4,421 Mo | — |
| `opt-level=s`, LTO complet, 1 unité de génération | 2,744 Mo | 37,93 % |
| `opt-level=z`, LTO complet, 1 unité de génération | 2,337 Mo | 47,15 % |
| Même profil, module terminal redondant retiré | 2,320 Mo | 47,52 % |
| Prototype HTTP `ureq`, profil z | 2,053 Mo | 53,57 % |
| **0.4.0 retenue, avec version et self-update** | **2,470 Mo** | **44,13 %** |

Le prototype `ureq` passe les 21 tests existants mais n’est pas retenu : sa sélection
des proxies d’environnement et ses règles `NO_PROXY` diffèrent de reqwest, notamment
pour les sous-réseaux CIDR. Conserver reqwest préserve ce comportement et le transport
HTTPS existant. Aucun changement de TLS, d’Unicode, de commandes ou de gestion des
paniques n’est utilisé pour gagner de la place.

La configuration de `comfy-table` retire 7 paquets de compilation ciblés
(Crossterm et ses dépendances devenues inutiles). La CLI réglait déjà explicitement
la largeur avec `terminal_size`, et conserve ses couleurs et ses cadres.
Le graphe ciblé passe de 151 à 144 paquets avant les nouvelles commandes ; avec
les dépendances de décompression et de comparaison de versions de `self-update`,
il atteint **156** sur macOS ARM64. Le nombre total augmente donc de 5 malgré
la réduction du binaire. Les décompresseurs ne sont activés que pour les formats nécessaires.

Les mesures brutes et le patch du prototype sont dans `benchmarks/` du dépôt.
Reproduire les profils sur le tag `v0.3.6` en faisant varier
`CARGO_PROFILE_RELEASE_OPT_LEVEL=s` ou `z`, avec
`CARGO_PROFILE_RELEASE_LTO=fat CARGO_PROFILE_RELEASE_CODEGEN_UNITS=1 cargo build --release --locked`.
Le commit `a68f638` contient le profil retenu et la suppression du module terminal.
Le prototype s’applique à `v0.3.6` avec `benchmarks/ureq-prototype.patch`, puis
`cargo build --release` avec les mêmes variables du profil z.
Mesurer les exécutables conservés avec :

```sh
python3 scripts/measure_size.py baseline=/chemin/ancien candidat=/chemin/nouveau
```

Le JSON donne les octets, SHA-256 et la taille gzip déterministe du binaire seul
(2 035 202 → 1 415 473 octets entre la référence et 0.4.0, soit −30,45 %).
Le comptage des paquets inclut dépendances normales et de compilation, hors tests,
après filtrage de plateforme par `cargo metadata --filter-platform aarch64-apple-darwin`.

### Où restent les 2,47 Mo ?

L’inspection des sections Mach-O du binaire retenu donne :

| Contenu | Octets | Part |
| --- | ---: | ---: |
| Code machine | 1 450 500 | 58,72 % |
| Constantes embarquées | 624 272 | 25,27 % |
| Tables d’exceptions et de déroulage de pile | 270 684 | 10,96 % |
| Chaînes de caractères | 36 886 | 1,49 % |
| Autres métadonnées, alignement et signature locale | 87 674 | 3,55 % |

Une compilation de diagnostic avec symboles conservés permet à `cargo-bloat 0.12.1`
d’attribuer approximativement le code : bibliothèque standard Rust 377 ko,
TLS/cryptographie (Rustls, Ring, WebPKI) 331 ko, HTTP et moteur d’exécution
(Reqwest, Hyper, Hyper-util, HTTP, Tokio, Bytes) 249 ko, Clap 102 ko,
code de zd-support 95 ko, ZIP 57 ko. Ces valeurs ne comprennent pas les données
constantes et ne sont pas des coûts indépendants : LTO partage et intègre des fonctions.
La section de code de ce build de diagnostic diffère de 852 octets de celle du build distribué.
Les symboles ne sont pas conservés dans les releases.

Les constantes comprennent notamment les données Unicode, les certificats racines,
les tables cryptographiques et les descriptions de structures ; leur attribution
exacte par bibliothèque n’est pas fournie par cargo-bloat. Les 156 paquets du graphe
incluent aussi les outils de compilation et macros, qui ne sont pas tous embarqués.
Le détail mesuré est dans `benchmarks/code-size.json`.

## Connexion avec ton compte support

```sh
zd-support login
```

La CLI demande ton adresse e-mail du portail support, puis ton mot de passe
Zendesk avec une saisie masquée. Aucun navigateur, identifiant de client OAuth
ou sous-domaine Zendesk n’est nécessaire. Tu peux aussi préciser l’e-mail :

```sh
zd-support login --email 'toi@entreprise.fr'
zd-support whoami
zd-support list --json
```

Le portail par défaut est `https://support.outscale.com`. Il faut utiliser les
identifiants du **compte support Zendesk**, pas les clés API du compte cloud.
La CLI utilise HTTP Basic sur HTTPS. Elle vérifie l’identité et l’accès en lecture
à Requests avant d’enregistrer les identifiants ; aucun ticket n’est créé.
Un échec conserve les identifiants précédemment enregistrés.

**Condition côté OUTSCALE :** l’accès API par mot de passe doit être autorisé pour
les utilisateurs finaux. Un 401 peut indiquer des identifiants refusés ou cette
option désactivée ; un 403 peut aussi indiquer un e-mail non vérifié ou des droits
insuffisants. La CLI ne peut pas déterminer la cause exacte à partir de ce seul
code. Un compte connecté uniquement par SSO n’a pas forcément de mot de passe
Zendesk utilisable par cette méthode.

Pour une automatisation, un gestionnaire de secrets peut fournir le mot de passe
sur stdin avec `login --email ... --password-stdin`. Le mot de passe n’est jamais
accepté comme argument de commande. La saisie interactive reste le mode par défaut.

## OAuth facultatif

L’ancien mode reste disponible avec une commande distincte :

```sh
zd-support login-oauth --client-id IDENTIFIANT_FOURNI \
  --zendesk-subdomain SOUS_DOMAINE_FOURNI
```

Ce mode nécessite un client OAuth **public** fourni par OUTSCALE, PKCE S256,
les scopes `read write` et l’URL de retour autorisée exactement
`http://127.0.0.1:8765/callback`. Il ouvre le navigateur par défaut et renouvelle
les jetons. Il n’est pas requis pour `zd-support login`.

Variables communes : `ZD_SUPPORT_URL`, `ZD_SUPPORT_STATE_DIR`, `ZD_SUPPORT_EMAIL`.
Variables OAuth : `ZD_SUPPORT_CLIENT_ID`, `ZD_SUPPORT_SUBDOMAIN`,
`ZD_SUPPORT_REDIRECT_URI`, `ZD_SUPPORT_SCOPE`.

## Commandes

```sh
zd-support list                         # tableau, sans les tickets closed
zd-support list --include-closed        # tous les statuts
zd-support list --status closed         # uniquement les tickets closed
zd-support list --status open --all --json
zd-support show 12345                   # fiche du ticket avec statut coloré
zd-support show 12345 --json
zd-support comments 12345               # conversation avec auteurs et couleurs
zd-support comments 12345 --json
zd-support comments 12345 --color never # sans couleurs
zd-support comments 12345 --color always | less -R

# Ces commandes envoient immédiatement le message.
zd-support create --subject '[eu-west-2] Incident réseau' --body-file incident.txt
zd-support reply 12345 --body 'Voici les résultats du diagnostic.'
printf '%s\n' 'Diagnostic complémentaire…' | zd-support reply 12345 --body-file -

zd-support solve 12345
zd-support watch 12345 --interval 60 --json
zd-support logout
```

`--body` et `--body-file` sont exclusifs ; les messages vides sont refusés.
La CLI refuse les messages de plus de 64 000 octets UTF-8 avant tout envoi,
pour éviter la troncature silencieuse documentée par Zendesk au-delà de 64 kB.
Cette limite compte les octets : un caractère accentué peut en utiliser plusieurs.
Scinder les diagnostics longs en plusieurs réponses.
`solve` vérifie `can_be_solved_by_me`. `logout` efface les identifiants locaux sans les
révoquer côté Zendesk ni déconnecter le navigateur.

`show` affiche une fiche encadrée : numéro, statut coloré, sujet, dates UTC,
priorité et type lorsqu’ils sont disponibles, puis description initiale avec
mise en évidence du code. Les priorités `high` et `urgent` apparaissent en rouge.
Un rappel de la commande `comments` permet de retrouver tous les échanges.

`comments` affiche chaque message dans un cadre, avec le nom de son auteur,
la date en UTC et son numéro dans la conversation. Tes messages sont en cyan
(`VOUS`), ceux des agents Zendesk en vert (`SUPPORT`) et ceux des autres
participants en magenta. Le dernier message est signalé. Le texte s’adapte à
la largeur du terminal, le code est en jaune et les métadonnées sont atténuées.
Les noms et rôles viennent de l’API ; un auteur inconnu conserve son identifiant.
Les échanges restent dans l’ordre chronologique, du plus ancien au plus récent.

Pour `show` et `comments`, les couleurs sont automatiques dans un terminal et désactivées dans un pipe,
un fichier, avec `TERM=dumb` ou une variable `NO_COLOR` non vide.
`--color always` et `--color never` permettent de forcer ce choix.
`--json` reste sans codes couleur et conserve les messages originaux.

Pour les tickets OUTSCALE, inclure région, compte cloud, horodatage UTC,
ressources concernées et diagnostic. Les pièces jointes ne sont pas implémentées.

## Utilisation par un agent

- `--json` produit du JSON sur stdout et conserve les diagnostics sur stderr.
  `watch --json` émet du NDJSON au démarrage, puis à chaque changement de ticket.
  Utiliser `comments` pour lire la conversation publique.
- `list` masque les tickets `closed` par défaut, y compris en JSON ; `solved`
  reste inclus. Le filtre est appliqué par l’API avant la pagination.
  `--include-closed` affiche tous les statuts et `--status closed` uniquement
  les tickets fermés. Ces deux options sont exclusives.
- L’affichage texte de `list` utilise un tableau adapté à la largeur du terminal
  avec retour à la ligne des sujets longs. `--json` conserve le format JSON.
- La liste est triée par date de mise à jour décroissante, directement par l’API
  avant pagination : les tickets modifiés le plus récemment apparaissent en premier.
- `list` retourne les 50 premiers résultats filtrés et `next_page` ; `--all`
  suit toutes les pages sans modifier le filtre. `comments` récupère toutes les pages.
- Codes de sortie : `0` succès, `1` erreur d’exécution, `2` erreur de syntaxe.
- En mode OAuth, les jetons expirants sont renouvelés avant les appels API, puis sauvegardés
  atomiquement. Un GET recevant 401 peut être renouvelé et rejoué une fois.
  Les écritures ne sont jamais rejouées automatiquement.
- En cas d’erreur réseau lors d’une écriture, vérifier le ticket avant de
  renvoyer : le serveur peut avoir accepté le message malgré l’erreur locale.
  Même précaution pour une erreur serveur HTTP 5xx ou une réponse inattendue.
  Un HTTP 2xx sans identifiant de ticket valide n’est pas considéré comme un succès.
- Une sortie interrompue volontairement par un lecteur tel que `head` termine
  proprement la CLI. Si l’affichage échoue autrement après une écriture acceptée,
  le diagnostic précise de ne pas renvoyer le message.
- En mode OAuth, un refresh token expiré ou refusé nécessite `login-oauth`.
  Un HTTP 403 peut signaler des droits/scopes insuffisants ou un e-mail non vérifié.
  Un 429 indique le `Retry-After` reçu.
- Un verrou empêche la rotation concurrente des jetons. `watch` libère ce verrou
  entre les sondages afin que les autres commandes puissent agir ; si une autre
  commande le détient, `watch` réessaie une seconde plus tard.
- Après un premier sondage réussi, `watch` survit aux erreurs temporaires (réseau,
  coupure en cours de lecture, HTTP 429 et 5xx, y compris lors du renouvellement
  OAuth) : il les signale sur stderr et réessaie avec un délai doublé à chaque échec,
  au moins le `Retry-After` reçu, au plus 15 minutes. Il s’arrête sur une erreur que
  réessayer ne corrigerait pas (401, 403, réponse inattendue), et sur toute erreur
  du premier sondage, afin qu’un portail ou un ticket erroné échoue immédiatement.
- Les redirections HTTP et les liens de pagination vers une autre origine sont
  refusés ; seuls Requests et Users/Me sont utilisés pour les appels métier.

## Stockage

Le mot de passe (ou les jetons en mode OAuth) est stocké **en clair localement**, dans un fichier
`0600` et un répertoire `0700` sous Unix. Ces secrets ne sont jamais affichés.
Sous Unix, les fichiers de session/verrou trop permissifs et les liens symboliques
sur ces fichiers ou sur le répertoire du portail sont refusés. Les liens éventuels
sur les répertoires parents restent autorisés. Le stockage n’utilise pas encore le
trousseau système : réserver ce mode à un compte système de confiance. Les ACL
Windows et les configurations Unix avec ACL supplémentaires ne sont pas validées.

Sur macOS :
`~/Library/Application Support/zd-support/support.outscale.com_443/session.json`.
Sous Linux : répertoire de données XDG de `zd-support`.

`--state-dir /chemin/prive` permet de choisir un autre répertoire ; les sessions
sont séparées par hôte et port. Les anciennes sessions OAuth restent lisibles. Les anciennes sessions par cookies
de `outscale-support` ne sont pas migrées : relancer `zd-support login`.

## Développement et validation

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo deny --locked check advisories sources
cargo package --locked --offline --allow-dirty
```

Les tests utilisent un faux serveur local. Ils couvrent HTTP Basic, la vérification
de Requests avant sauvegarde, la conservation de la session en cas de refus,
les permissions du fichier, OAuth PKCE, la rotation des jetons et la pagination.
Ils couvrent aussi les payloads des commandes `create`, `reply`, `solve`,
le refus de résolution sans permission, les réponses API incohérentes,
les erreurs HTTP non JSON, les messages trop longs et les fichiers liés/trop permissifs.
Aucun ticket réel n’est créé par les tests. La connexion par mot de passe et
la lecture des conversations ont également été vérifiées sur OUTSCALE.

Les workflows GitHub exécutent les tests sur les quatre plateformes distribuées.
La procédure de publication est décrite dans [CONTRIBUTING.md](CONTRIBUTING.md).

## Références

- [Zendesk : authentification des utilisateurs finaux](https://developer.zendesk.com/api-reference/introduction/security-and-auth/#end-user-authentication)

- [Zendesk : OAuth et configuration du client](https://support.zendesk.com/hc/en-us/articles/4408845965210-Using-OAuth-authentication-with-your-application)
- [Zendesk : PKCE](https://developer.zendesk.com/documentation/authentication/oauth-pkce/)
- [Zendesk : refresh tokens](https://developer.zendesk.com/documentation/authentication/refresh-token/)
- [Zendesk : Requests API](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket-requests/)
- [Zendesk : limites de taille des commentaires](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket_comments/#body-size-limits)
