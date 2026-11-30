#!/bin/zsh
# Installe le skill Purpoza sur un Mac : outils, skills Claude Code, agent Jarvis, modèle Whisper.
# Usage : ./install.sh [chemin/vers/purpoza-assets-prives.zip]
set -e
R=${0:A:h}
SK=$HOME/.claude/skills; AG=$HOME/.claude/agents
echo "1/5 Outils (Homebrew : ffmpeg, whisper.cpp, python)"
command -v brew >/dev/null || { echo "Installe d'abord Homebrew : https://brew.sh"; exit 1; }
for f in ffmpeg whisper.cpp; do brew list $f >/dev/null 2>&1 || brew install $f; done
PYB=$(command -v python3 || true)
$PYB -c 'import sys; assert sys.version_info >= (3, 10)' 2>/dev/null || { brew install python; PYB=$(brew --prefix python)/bin/python3; }
command -v avconvert >/dev/null || echo "   (avconvert absent : il vient avec macOS, utile seulement pour les rushes HDR)"

echo "2/5 Skills et agent dans ~/.claude"
mkdir -p $SK $AG
rsync -a --exclude .venv --exclude __pycache__ "$R/skills/purpoza-video/" $SK/purpoza-video/
rsync -a "$R/skills/derush/" $SK/derush/
cp "$R/agents/jarvis.md" $AG/jarvis.md
chmod +x $SK/purpoza-video/engine/verifier.sh

echo "3/5 Python du skill (numpy, pillow)"
[ -x $SK/purpoza-video/.venv/bin/python ] || $PYB -m venv $SK/purpoza-video/.venv
$SK/purpoza-video/.venv/bin/pip -q install --upgrade numpy pillow

echo "4/5 Modèle de transcription Whisper large-v3-turbo (1,6 Go, une seule fois)"
mkdir -p $HOME/.cache/whisper
M=$HOME/.cache/whisper/ggml-large-v3-turbo.bin
[ -s $M ] || curl -L --fail -o $M https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin

echo "5/5 Sons et musique (privés)"
if [ -n "$1" ]; then unzip -o -q "$1" -d $SK/purpoza-video/assets; fi
n=$(ls $SK/purpoza-video/assets/sfx 2>/dev/null | grep -c . || true); m=$(ls $SK/purpoza-video/assets/musique 2>/dev/null | grep -c . || true)
echo "   $n bruitages (7 attendus), $m musique(s)"
[ "$n" -ge 7 ] && [ "$m" -ge 1 ] || echo "   Il manque des sons : relance avec le zip privé (voir skills/purpoza-video/assets/README.md)."
echo "Fini. Test sans risque : ./tester.sh   — puis, dans Claude Code : « monte la pub 01 Purpoza »."
