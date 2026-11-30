# Pub 99 — test du skill (voix de synthèse)
FIX.update({"AD": "Ads", "ADS": "Ads", "Chagpt": "ChatGPT"})
PAIRS += [(("Cha", "GPT"), ("ChatGPT",))]

stack(0.0, 2.1, [[("ChatGPT Ads", "lime", 0.05, None)], [("vient de sortir", "dark", 1.2, None)]], size=84, lh=120)
stack(2.2, 5.8, [[("Le canal publicitaire", "dark", 2.3, None)], [("le plus haut taux de conversion", "lime", 4.5, None)]])
stack(5.9, 10.7, [[("Se renseigne sur ChatGPT", "white", 6.0, 6.9)], [("Clique sur le lien", "white", 8.0, 8.6)],
                  [("Réserve un appel", "lime", 9.2, 9.6)]])
button(10.8, 15.0, "Prendre rendez-vous", 12.6, "avec un expert Purpoza")
