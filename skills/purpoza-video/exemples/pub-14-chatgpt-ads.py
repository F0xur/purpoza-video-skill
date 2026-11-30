# Pub 14 — ChatGPT Ads (validée par Ben le 30 nov. 2026, modèle des autres)
FIX.update({"GOO": "GEO", "tous": "toutes"})
PAIRS += [(("les", "SEO"), ("le", "SEO")), (("ce", "qui", "se", "positionne"), ("ceux", "qui", "se", "positionnent")),
          (("300", "000"), ("300 000",))]

# ---- 1. accroche
stack(0.0, 4.6, [[("ChatGPT Ads", "lime", 0.05, None)], [("vient de sortir", "dark", 0.8, None)]], size=84, lh=120)
# ---- 2. qui en profite
stack(6.5, 11.3, [[("Entreprises B2B", "dark", 6.8, None)], [("Offres à plus de 1 000 €", "white", 8.4, None)],
                  [("prennent de l'avance", "lime", 10.7, None)]])
# ---- 3. le plus haut taux de conversion
stack(15.9, 19.8, [[("Le canal publicitaire", "dark", 16.3, None)], [("le plus haut taux de conversion", "lime", 18.1, None)]])
# ---- 4. supérieur au bouche à oreille
stack(24.8, 28.5, [[("Taux de conversion", "dark", 24.9, None)],
                   [("ChatGPT", "lime", 25.9, None), (">", "dark", 26.4, None), ("Bouche à oreille", "white", 27.3, None)]])
# ---- 5. le parcours
stack(34.2, 39.2, [[("Se renseigne sur ChatGPT", "white", 34.6, 35.3)], [("Clique sur le lien", "white", 36.1, 36.7)],
                   [("Réserve un appel", "lime", 38.2, 38.6)]])
# ---- 6. GEO / SEO
stack(40.2, 45.0, [[("Le GEO et le SEO", "dark", 40.3, None)], [("prennent beaucoup de temps", "white", 41.2, None)],
                   [("très compliqué", "white", 42.6, None)]])
# ---- 7. comme Google Ads
stack(45.3, 50.5, [[("Comme Google Ads", "dark", 45.7, None)], [("vous positionner sur", "white", 48.4, None)],
                   [("des intentions de recherche", "lime", 49.2, None)]])
# ---- 8. exemple de recherche
search(50.8, 61.3, "meilleure entreprise pour trouver une assurance sur Paris", 51.3, 55.2, 59.4)
# ---- 9. confiance -> clic -> conversion
stack(61.6, 66.8, [[("Fait confiance à ChatGPT", "white", 62.4, 63.0)], [("Clique sur votre annonce", "white", 63.8, 64.4)],
                   [("Convertit très facilement", "lime", 65.4, 66.0)]])
# ---- 10. concurrents
stack(67.0, 70.8, [[("Très peu de vos concurrents", "dark", 67.2, None)], [("le font", "lime", 68.3, None)]], size=56, lh=96)
# ---- 11. la VSL
video_card(72.0, 78.2, "Vidéo VSL", "Stratégie publicitaire sur ChatGPT")
# ---- 12. le bouton
button(79.2, 86.9, "Prendre rendez-vous", 80.8, "avec moi ou une personne de l'équipe")
# ---- 13. à condition que
stack(87.3, 100.8, [[("300 000 € de CA par an", "white", 88.3, 89.7)], [("Offre à plus de 1 000 €", "white", 91.0, 92.0)],
                    [("Vendue en rendez-vous", "white", 93.0, 93.4)], [("Investir dans votre publicité", "lime", 95.5, 96.3)]],
      size=50, lh=84)
