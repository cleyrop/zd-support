# Sécurité

Signaler une vulnérabilité à `security@cleyrop.com`, ou par le signalement privé
GitHub (onglet Security de `cleyrop/zd-support`), jamais dans une issue publique.
Décrire le problème, les étapes pour le reproduire et la version concernée.
Ne joindre ni mot de passe, ni jeton, ni contenu de ticket, ni fichier `session.json`.

La version publiée la plus récente est prise en charge. Les correctifs sont
distribués dans une nouvelle version ; les anciens actifs ne sont pas remplacés.

## Limites

- Les identifiants Zendesk sont conservés en clair localement, protégés par
  les permissions Unix. Aucun trousseau système n’est utilisé pour cette session.
- Un processus du même compte utilisateur peut lire ces identifiants.
- Les fichiers locaux, sauvegardes et sorties JSON doivent être traités comme
  des données potentiellement confidentielles.
- Les écritures ne sont jamais réessayées automatiquement : après une réponse
  incertaine, vérifier la conversation avant de renvoyer le message.
- Seuls macOS et Linux sont distribués et testés. Les ACL additionnelles et les
  environnements multiutilisateurs nécessitent une revue spécifique.

Avant installation, vérifier les archives avec `gh attestation verify ARCHIVE
--repo cleyrop/zd-support` et contrôler les sommes publiées dans SHA256SUMS.
