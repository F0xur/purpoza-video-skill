# Avant de livrer une pub

- [ ] Rush HDR converti en SDR avant le dérush (sinon couleurs délavées).
- [ ] Dérush : une coupe à chaque phrase, aucune reprise, aucun mot coupé (contrôle par morceaux du skill `derush`).
- [ ] `plan/NN.json` relu ; fautes des sous-titres corrigées avec `FIX` / `PAIRS`.
- [ ] Images de contrôle (`frames`) regardées à chaque écran : orthographe, aucun débordement, rien sur le visage,
      un seul vert par écran, jamais de vert sur blanc, aplats dans le ciel, sous-titre lisible.
- [ ] Aucun chiffre qui ne soit ni dit par Noah ni dans la liste des preuves validées.
- [ ] Son recalculé après la dernière modif de `pubs/NN.py`.
- [ ] `verifier.sh` : 1080×1920, bt709/bt709, durée = dérush + 2,4 s, environ −15 LUFS.
- [ ] `frames/verif_NN.png` regardée : début, milieu, fin du discours, outro avec le cygne centré.
- [ ] Aucun son ni vidéo lus pendant tout le travail.
- [ ] Seulement ensuite : `montage.py <projet> NN livrer` → `~/Downloads/Purpoza ad NN - 9x16.mp4`.
- [ ] Message à Ben : le nom du fichier, la durée, 2-3 choix faits, les points à valider (chiffres, accroche).
