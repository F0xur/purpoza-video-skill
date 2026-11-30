#!/bin/zsh
# Sur le Mac de Ben : met les sons et la musique (non publiables) dans un zip privé à transférer sur l'autre ordinateur.
set -e
A=${0:A:h}/skills/purpoza-video/assets
[ -d "$HOME/.claude/skills/purpoza-video/assets/sfx" ] && [ -n "$(ls $HOME/.claude/skills/purpoza-video/assets/sfx)" ] && A=$HOME/.claude/skills/purpoza-video/assets
OUT=$HOME/Downloads/purpoza-assets-prives.zip
rm -f "$OUT"
(cd "$A" && zip -q -r "$OUT" sfx musique -x "*.DS_Store")
echo "Zip privé prêt : $OUT ($(unzip -l "$OUT" | tail -1 | awk '{print $2}') fichiers). Ne pas le mettre sur GitHub."
