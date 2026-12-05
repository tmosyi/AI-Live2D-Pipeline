#!/bin/bash
# RunPod Pod 内で ComfyUI + ComfyUI-See-through をセットアップするスクリプト。
#
# これは作者が実際に使ったセットアップスクリプトを整形したものです。
# 実績との変更点は次の3点です:
#   - ComfyUI の取得を master の最新ではなく、検証済みバージョン
#     v0.47.0 に固定した（COMFYUI_REF で変更可能）。
#   - set -euo pipefail を追加し、途中の失敗で SETUP_DONE まで
#     進まずに止まるようにした（成功判定の明確化）。
#   - See-through の取得失敗判定を、本文の "404" 検索から
#     curl -f（HTTPエラーで失敗扱い）に変えた。
# ComfyUI-See-through 本体は、実績どおりタグ固定なしで取得します
# （配布元に検証済みのタグ指定が無いため）。
#
# 前提: RunPod の Pod が起動済みで、その中で実行すること。
# Pod の作成自体は RunPod の画面または各自の方法で行ってください
# （このスクリプトには Pod 作成や認証情報は含まれません）。
#
# 方式について: Pod 内のネットワークでは git clone が失敗することが
# あったため、配布元の tarball を取得する方式にしています（実績どおり）。

set -euo pipefail
set -x

COMFYUI_REF="${COMFYUI_REF:-v0.47.0}"

cd /workspace || exit 1
if [ ! -d ComfyUI ]; then
  curl -sL "https://codeload.github.com/comfyanonymous/ComfyUI/tar.gz/refs/tags/${COMFYUI_REF}" -o /tmp/comfy.tgz || exit 1
  mkdir -p ComfyUI && tar xzf /tmp/comfy.tgz -C ComfyUI --strip-components=1 || exit 1
fi
cd /workspace/ComfyUI
pip install -q -r requirements.txt 2>&1 | tail -2
mkdir -p custom_nodes
cd custom_nodes
if [ ! -d ComfyUI-See-through ]; then
  if ! curl -fsL https://codeload.github.com/jtydhr88/ComfyUI-See-through/tar.gz/refs/heads/master -o /tmp/st.tgz; then
    curl -fsL https://codeload.github.com/jtydhr88/ComfyUI-See-through/tar.gz/refs/heads/main -o /tmp/st.tgz
  fi
  mkdir -p ComfyUI-See-through && tar xzf /tmp/st.tgz -C ComfyUI-See-through --strip-components=1 || exit 1
fi
cd ComfyUI-See-through
ls
pip install -q -r requirements.txt 2>&1 | tail -2
python3 -c "import cv2" 2>/dev/null || pip install -q opencv-python-headless 2>&1 | tail -1
python3 -c "import diffusers, accelerate, sklearn, cv2; print('deps ok')"
echo SETUP_DONE
