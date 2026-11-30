#!/bin/zsh
# Vérifie l'installation : fabrique une fausse pub (voix de synthèse sur un fond uni, aucun son joué), la monte de bout en bout
# et affiche les mesures. Résultat : $TMPDIR/purpoza-test/rendu/99 - Purpoza.mp4 et l'image frames/verif_99.png.
set -e
S=$HOME/.claude/skills/purpoza-video; PY=$S/.venv/bin/python; T=${TMPDIR:-/tmp}/purpoza-test
rm -rf $T; mkdir -p $T/derush $T/pubs
say -v "Thomas" -o $T/voix.aiff "ChatGPT Ads vient de sortir. C'est le canal publicitaire avec le plus haut taux de conversion. Une personne se renseigne sur ChatGPT, clique sur le lien, et réserve un appel. Cliquez sur le bouton sous cette vidéo." 2>/dev/null \
  || say -o $T/voix.aiff "ChatGPT Ads vient de sortir. Cliquez sur le bouton sous cette vidéo."
ffmpeg -v error -y -f lavfi -i "color=c=0x5d7385:s=1080x1920:r=30" -i $T/voix.aiff -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac $T/derush/99.mp4
cp $S/exemples/pub-99-test.py $T/pubs/99.py
$PY $S/engine/montage.py $T 99 transcribe
$PY $S/engine/lire.py $T 99
$PY $S/engine/montage.py $T 99 audio
$PY $S/engine/montage.py $T 99 render
$S/engine/verifier.sh $T 99
echo "OK si : 1080,1920,bt709,bt709 et environ -15 LUFS. Image de contrôle : $T/frames/verif_99.png"
