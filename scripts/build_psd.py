#!/usr/bin/env python3
"""PSD組み立てスクリプト — See-through 出力から Live2D 用パーツ分け PSD を作る

これは、作者が実際に行った PSD 組み立て手順（手順書 docs/procedure.md の
「5. PSD組み立て」）をもとに再構築したスクリプトです。当時使った
スクリプトそのものではなく、手順と成果物から再現したものです。
再現の程度は scripts/VERIFICATION.md に検証結果として記録してあります。

やること:
  1. See-through の出力フォルダから layers.json（レイヤー別PNGの配置情報）を
     読み、キャンバスサイズ（width / height）を決める。
  2. 各レイヤーを「切り抜きPNG」としてではなく、キャンバス全体に配置した
     フルキャンバスレイヤーとして格納する。
  3. 並び順は depth_median の大きい順（奥→手前）。
     psd-tools は後から append したレイヤーが上に描画されるため、
     奥のレイヤーから順に append する。
  4. 追加パーツ（閉じ目・口内・舌など）は、対応する元レイヤー（アンカー）の
     直前に挿入し、非表示で格納する。表示の切り替えはモデリング側で行う
     前提の設計（例: 口は「閉じ口／口内／舌」の3パーツ切替）。
  5. 手作業パーツ（分離できなかった部位の切り抜きなど）は manual 定義で
     追加できる。role="back" は最背面に置くレイヤー、
     role="replace" は既存レイヤーの画像差し替え
     （例: 尻尾を切り抜いた後の後ろ髪）。
  6. 出力後に composite() で合成画像を書き出し、上下逆転などの事故を
     目視検証できるようにする。

使い方:
  python build_psd.py \
      --input-dir  ./seethrough_output \
      --extras-json ./extras.json \
      --manual-json ./manual.json \
      --output     ./model.psd \
      --composite-out ./model_composite.png

入力ファイルの形式:
  layers.json : See-through の SavePSD が出す配置情報そのまま
                {"width": W, "height": H, "layers": [
                    {"name": ..., "filename": ..., "left": ..., "top": ...,
                     "right": ..., "bottom": ..., "depth_median": ...}, ...]}
  extras.json : 追加パーツ定義
                {"layers": [{"name": ..., "filename": ...,
                             "left": ..., "top": ...,
                             "right": ..., "bottom": ...}, ...]}
                アンカー（対応する元レイヤー）は名前から自動判定する:
                  - "<name>_closed" → "<name>"（閉じ目まつ毛など）
                  - "mouth_inside" / "tongue" → "mouth"
                判定できない場合は --anchor name=anchor で明示する。
  manual.json : 手作業パーツ定義（extras と同じ形式に role を足したもの）
                {"layers": [{"name": ..., "filename": ..., "left": ...,
                             "top": ..., "right": ..., "bottom": ...,
                             "role": "back"}, ...
                            {"name": ..., "filename": ..., ...,
                             "role": "replace", "target": "back hair"}]}
                role="back"   : 全レイヤーの一番奥に、表示ありで追加
                role="replace": target で指定した元レイヤーの画像を
                                このファイルで差し替える（bbox は元と同じ前提）

依存: Python 3 + psd-tools（requirements.txt 参照）
"""

import argparse
import glob
import json
import os
import sys

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

# 名前だけでは判定できない追加パーツのアンカー対応（既定値）
DEFAULT_ANCHORS = {
    "mouth_inside": "mouth",
    "tongue": "mouth",
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_layers_json(input_dir, explicit):
    if explicit:
        return explicit
    for cand in [os.path.join(input_dir, "layers.json")]:
        if os.path.exists(cand):
            return cand
    hits = sorted(glob.glob(os.path.join(input_dir, "*layers.json")))
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise FileNotFoundError("layers.json が入力フォルダに見つかりません")
    raise ValueError("layers.json 候補が複数あります。--layers-json で指定してください")


def full_canvas(input_dir, entry, width, height):
    """切り抜きPNGを bbox 位置に置いたフルキャンバス RGBA 画像を返す。"""
    path = os.path.join(input_dir, entry["filename"])
    img = Image.open(path).convert("RGBA")
    if img.size == (width, height):
        return img
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(img, (int(entry["left"]), int(entry["top"])))
    return canvas


def anchor_of(name, overrides):
    if name in overrides:
        return overrides[name]
    if name.endswith("_closed"):
        return name[: -len("_closed")]
    return DEFAULT_ANCHORS.get(name)


def main(argv=None):
    ap = argparse.ArgumentParser(description="See-through 出力から PSD を組み立てる")
    ap.add_argument("--input-dir", required=True, help="See-through 出力フォルダ")
    ap.add_argument("--layers-json", default=None, help="配置情報JSON（省略時は入力フォルダから自動検出）")
    ap.add_argument("--extras-json", default=None, help="追加パーツ定義JSON（任意）")
    ap.add_argument("--manual-json", default=None, help="手作業パーツ定義JSON（任意）")
    ap.add_argument("--anchor", action="append", default=[],
                    metavar="NAME=ANCHOR", help="追加パーツのアンカー対応を明示（複数可）")
    ap.add_argument("--output", required=True, help="出力 PSD のパス")
    ap.add_argument("--composite-out", default=None, help="検証用合成画像の出力パス（任意）")
    args = ap.parse_args(argv)

    overrides = {}
    for pair in args.anchor:
        k, _, v = pair.partition("=")
        if not v:
            ap.error(f"--anchor の形式が不正です: {pair}")
        overrides[k] = v

    layers_path = find_layers_json(args.input_dir, args.layers_json)
    data = load_json(layers_path)
    width, height = int(data["width"]), int(data["height"])
    base_layers = list(data["layers"])

    # 手作業パーツ: replace は元レイヤーの画像ファイル差し替えとして反映
    back_layers = []
    if args.manual_json:
        for m in load_json(args.manual_json).get("layers", []):
            role = m.get("role")
            if role == "replace":
                target = m.get("target")
                for i, b in enumerate(base_layers):
                    if b["name"] == target:
                        nb = dict(b)
                        nb["filename"] = m["filename"]
                        base_layers[i] = nb
                        break
                else:
                    raise ValueError(f"replace の target が見つかりません: {target}")
            elif role == "back":
                back_layers.append(m)
            else:
                raise ValueError(f"manual の role が不正です: {role!r} (name={m.get('name')})")

    # 追加パーツをアンカーごとにまとめる
    extras_by_anchor = {}
    if args.extras_json:
        for e in load_json(args.extras_json).get("layers", []):
            anchor = anchor_of(e["name"], overrides)
            if anchor is None:
                raise ValueError(
                    f"追加パーツ {e['name']} のアンカーが判定できません。"
                    " --anchor で指定してください")
            extras_by_anchor.setdefault(anchor, []).append(e)

    # アンカー名が実在のレイヤーを指しているか検証する。
    # 指していない追加パーツは黙って欠落させず、エラーで止める。
    base_names = {b["name"] for b in base_layers}
    missing = sorted(a for a in extras_by_anchor if a not in base_names)
    if missing:
        raise ValueError(
            "追加パーツのアンカーがレイヤーに存在しません: "
            + ", ".join(missing)
            + "（--anchor の指定と layers.json のレイヤー名を確認してください）")

    # append 順（奥→手前）を作る:
    #   手作業の最背面レイヤー → depth_median 降順の元レイヤー。
    #   追加パーツはアンカーの直前（奥側）に、アンカー共有時は
    #   定義ファイルの逆順で挿入する（検証済み成果物の並びに合わせた仕様。
    #   詳細は scripts/VERIFICATION.md）。
    ordered = [(m["name"], m, True) for m in back_layers]
    # depth_median 降順。同値の場合は layers.json の逆順にする
    # （完成PSDの並びがそうなっていたための仕様。VERIFICATION.md 参照）。
    base_sorted = [b for _, b in sorted(
        enumerate(base_layers),
        key=lambda p: (-float(p[1]["depth_median"]), -p[0]))]
    for b in base_sorted:
        for e in reversed(extras_by_anchor.get(b["name"], [])):
            ordered.append((e["name"], e, False))
        ordered.append((b["name"], b, True))

    psd = PSDImage.new("RGBA", (width, height))
    for name, entry, visible in ordered:
        img = full_canvas(args.input_dir, entry, width, height)
        layer = PixelLayer.frompil(img, psd, name)
        layer.visible = visible
        psd.append(layer)

    psd.save(args.output)
    print(f"saved: {args.output} ({len(ordered)} layers, {width}x{height})")

    if args.composite_out:
        check = PSDImage.open(args.output)
        comp = check.composite()
        if comp is not None:
            comp.convert("RGBA").save(args.composite_out)
            print(f"composite: {args.composite_out} "
                  "（前面が正しく出ているか目視で確認してください）")
        else:
            print("composite: 合成結果が得られませんでした", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
