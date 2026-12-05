# 手順書 — イラスト1枚から Live2D モデルまで

AIエージェントが読んでそのまま実行できる粒度で書いた手順書です。
人間が手で再現する場合も同じ順序で進めてください。

工程は大きく7つです。

0. 準備
1. 透過PNG化（BEN3）
2. レイヤー作成（See-through）
3. レイヤーQC と手直し
4. 不足パーツの追加
5. PSD組み立て（psd-tools）
6. 自動リギングと書き出し（PSD2Live）
7. 動作確認

> **EN — Procedure Guide: From One Illustration to a Live2D Model**
>
> This guide is written at a level of detail that lets an AI agent read
> it and execute it as is. If you are reproducing it by hand, follow the
> same order.
>
> There are seven main steps.
>
> 0. Preparation
> 1. Making a transparent PNG (BEN3)
> 2. Layer creation (See-through)
> 3. Layer QC and fixes
> 4. Adding missing parts
> 5. PSD assembly (psd-tools)
> 6. Automatic rigging and export (PSD2Live)
> 7. Operation check

---

## 0. 準備

### 0-1. 入力イラスト

- 全身が収まったキャラクターイラスト1枚を用意する。透過PNGでなくて
  よい（背景つきでよい）。
- 縦長の全身絵が扱いやすい。以降の工程は透過PNGを前提に進む。

> **EN — 0. Preparation / 0-1. Input illustration**
>
> - Prepare one character illustration with the full body in frame. It
>   does not have to be a transparent PNG (a background is fine).
> - A tall, portrait-oriented full-body image is easier to work with.
>   The steps that follow assume a transparent PNG.

### 0-2. 環境

- ComfyUI ＋ ComfyUI-BEN3 を使える状態にする。実行場所は
  手元PCでもよいし、後述のクラウドGPU環境でもよい
  （BEN3 の透過PNG化はクラウドGPU上でも実行できる）。
- クラウドGPU: RunPod 等で RTX 4090（VRAM 24GB）級の環境を
  用意できること。アカウントと支払いは各自で用意する。
- Python 3 の仮想環境に psd-tools を入れておく
  （OS の Python が外部管理されている場合は必ず venv を使う）。
- PSD2Live をインストールしておく。

使用ツールの入手先（元の配布元）:

- ComfyUI: https://github.com/comfyanonymous/ComfyUI
- ComfyUI-BEN3: https://github.com/yebisu0529-ship-it/ComfyUI-BEN3
  - BEN3 モデル本体: https://huggingface.co/PramaLLC/BEN3
- ComfyUI-See-through: https://github.com/jtydhr88/ComfyUI-See-through
  - 分離モデル: https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d
- psd-tools: https://github.com/psd-tools/psd-tools （PyPI からも可）
- PSD2Live: https://github.com/tsunehimatoi/psd2live

> **EN — 0-2. Environment**
>
> - Have ComfyUI + ComfyUI-BEN3 ready to use. It can run on a local
>   PC, or in the cloud GPU environment below (the BEN3 transparent
>   PNG step can also run on a cloud GPU).
> - Cloud GPU: be able to prepare an RTX 4090 (24 GB VRAM) class
>   environment on RunPod or similar. Prepare your own account and
>   payment.
> - Install psd-tools into a Python 3 virtual environment (if your OS
>   Python is externally managed, always use a venv).
> - Install PSD2Live.
>
> Where to get the tools (the original distributors):
>
> - ComfyUI: https://github.com/comfyanonymous/ComfyUI
> - ComfyUI-BEN3: https://github.com/yebisu0529-ship-it/ComfyUI-BEN3
>   - BEN3 model: https://huggingface.co/PramaLLC/BEN3
> - ComfyUI-See-through: https://github.com/jtydhr88/ComfyUI-See-through
>   - Layer creation model: https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d
> - psd-tools: https://github.com/psd-tools/psd-tools (also available on PyPI)
> - PSD2Live: https://github.com/tsunehimatoi/psd2live

### 確認ポイント

- [ ] 入力イラストが1枚に定まっている
- [ ] 各ツールのバージョンが README の検証済み版に近い
- [ ] クラウドGPUの課金が「使った分だけ」であることを理解している
      （作業終了後の環境停止までが手順に含まれる）

> **EN — Checkpoints**
>
> - [ ] The input illustration has been decided (a single image)
> - [ ] The version of each tool is close to the verified versions in the README
> - [ ] You understand that the cloud GPU is billed pay-as-you-go
>       (stopping the environment after the work is part of the procedure)

---

## 1. 透過PNG化（BEN3）

背景除去は手元PCの ComfyUI で行う（クラウドGPU側では行わない構成が
安定する）。

1. ComfyUI で BEN3 の背景除去ワークフローを開く。
   作者が実際に使用した API形式ワークフローを
   [workflows/ben3.api.json](../workflows/ben3.api.json) に収録して
   あります（UI形式は未収録）。
2. 入力イラストを読み込み、実行する。出力は RGBA の透過PNG。
3. 以降の工程ではこの透過PNGをそのまま扱う。
   **透過PNGを白背景などに合成して戻すことはしない。**
   せっかく透過化したものを不透明に戻すと、後段の分離品質が落ちる。

> **EN — 1. Making a transparent PNG (BEN3)**
>
> Background removal is done in ComfyUI on the local PC (a setup that
> does not do it on the cloud GPU side is more stable).
>
> 1. Open the BEN3 background-removal workflow in ComfyUI. The API-format
>    workflow the author actually used is included in
>    [workflows/ben3.api.json](../workflows/ben3.api.json)
>    (the UI format is not included).
> 2. Load the input illustration and run it. The output is an RGBA
>    transparent PNG.
> 3. From here on, handle this transparent PNG as is. **Do not composite
>    the transparent PNG back onto a white background or similar.**
>    Making something you went to the trouble of making transparent
>    opaque again lowers the quality of the layer creation later on.

### 確認ポイント（必須）

- [ ] 出力を**暗い背景に合成して目視**する（透過の確認は暗背景でないと
      白い残りが見えない）
- [ ] 髪の隙間などに白い背景の残り（ポケット）がない
- [ ] 細い装飾・耳先・髪先などの欠けがない
- [ ] 問題がある場合は、別の背景除去手法（rembg 等）をフォール
      バックとして試す

> **EN — Checkpoints (required)**
>
> - [ ] Composite the output onto a **dark background and inspect it
>       visually** (leftover white is invisible unless you check
>       transparency against a dark background)
> - [ ] There are no leftover pockets of white background in gaps in the
>       hair or similar places
> - [ ] Nothing is missing from thin ornaments, ear tips, hair tips, etc.
> - [ ] If there is a problem, try another background-removal method
>       (such as rembg) as a fallback

---

## 2. レイヤー作成（See-through）

※実行環境はクラウドGPUが作者の実績ですが、十分なGPUを持つ
手元PCで実行できる人は、手元PCでも構いません。その場合は
2-1 の Pod 起動は不要で、手元環境に ComfyUI と
ComfyUI-See-through をセットアップしてください。

### 2-1. クラウドGPU環境の起動

- RunPod で RTX 4090 24GB / Secure Cloud の Pod を起動する。
  目安: PyTorch 2.8 系の公式イメージ、コンテナディスク 50GB 程度。
  Pod の作成は RunPod の画面または各自の方法で行うこと
  （本リポジトリに Pod 作成の自動化は含まれません）。
- Pod 内に ComfyUI と ComfyUI-See-through をセットアップする。
  （Pod 内で git clone が失敗する環境では、配布元の tarball を
  取得する方式に切り替える。整形済みのセットアップスクリプトが
  [scripts/setup_runpod.sh](../scripts/setup_runpod.sh) にあります。）
- モデル `layerdifforg/seethroughv0.0.2_layerdiff3d` を取得する。

> **EN — 2. Layer creation (See-through) / 2-1. Starting the cloud GPU environment**
>
> *The author's verified route uses a cloud GPU, but if you have a
> local PC with a sufficient GPU, you can run this step locally
> instead. In that case, skip starting a Pod in 2-1 and set up
> ComfyUI and ComfyUI-See-through in your local environment.*
>
> - Start a Pod on RunPod with an RTX 4090 24 GB / Secure Cloud.
>   As a guide: an official PyTorch 2.8-series image, and a container
>   disk of about 50 GB. Create the Pod from the RunPod console or by
>   your own method (this repository does not include automation for
>   creating a Pod).
> - Set up ComfyUI and ComfyUI-See-through inside the Pod. (In
>   environments where git clone fails inside the Pod, switch to
>   downloading the distributors' tarballs. A cleaned-up setup script is
>   in [scripts/setup_runpod.sh](../scripts/setup_runpod.sh).)
> - Download the model `layerdifforg/seethroughv0.0.2_layerdiff3d`.

### 2-2. ワークフローとパラメータ

構成: LoadImage → See-through のモデル読み込み（LayerDiff ＋
Marigold 深度）→ GenerateLayers → PostProcess → SavePSD。
作者が実際に使用した API形式ワークフローを
[workflows/seethrough.api.json](../workflows/seethrough.api.json) に
収録してあります（UI形式は未収録）。

| パラメータ | 目安 |
|---|---|
| seed | 42（固定すると再現性が取れる） |
| resolution | 1280 |
| steps | 30 |
| quant | none |
| group_offload | False |
| tblr_split（PostProcess） | 有効（True） |
| use_lama（PostProcess） | 有効（True） |

- 入力は **手順1の透過PNGそのまま** を推奨します。白背景への
  合成はしないでください。
  なお作者の初回実行では、BEN3の透過PNGを白背景に合成した画像で
  分離を行いました。その後の追加実行（後ろ髪の再分離など）は
  すべて透過のままで行っており、作者としては透過データをそのまま
  使うほうが良いと考えています。
- 全身絵1枚で20層前後（髪・顔・目・眉・まつ毛・耳・服・手・足など）
  に分離されるのが目安。実行は数分程度。

> **EN — 2-2. Workflow and parameters**
>
> Structure: LoadImage → loading the See-through models (LayerDiff +
> Marigold depth) → GenerateLayers → PostProcess → SavePSD.
> The API-format workflow the author actually used is included in
> [workflows/seethrough.api.json](../workflows/seethrough.api.json)
> (the UI format is not included).
>
> | Parameter | Guide value |
> |---|---|
> | seed | 42 (fixing it gives reproducibility) |
> | resolution | 1280 |
> | steps | 30 |
> | quant | none |
> | group_offload | False |
> | tblr_split (PostProcess) | Enabled (True) |
> | use_lama (PostProcess) | Enabled (True) |
>
> - For the input, we recommend **the transparent PNG from step 1, as
>   is**. Please do not composite it onto a white background.
>   Note: in the author's first run, the layer creation was performed
>   using an image made by compositing the BEN3 transparent PNG onto a
>   white background. Every additional run after that (such as
>   re-running the back hair) was done with the transparency kept as is,
>   and the author believes it is better to use the transparent data
>   as is.
> - As a guide, one full-body image generates around 20 layers
>   (hair, face, eyes, eyebrows, lashes, ears, clothes, hands, feet,
>   etc.). A run takes a few minutes.

### 2-3. 成果物の取得

- SavePSD ノードは PSD ファイルそのものではなく、
  **レイヤー別PNG ＋ 配置情報（layers.json）** をダウンロードする
  方式になっている。両方を必ず取得する。
- layers.json には各レイヤーの bbox（配置位置）と depth_median
  （奥行きの中央値。大きいほど奥）が記録されている。
  手順5の並び順の決定に使う。

> **EN — 2-3. Retrieving the outputs**
>
> - The SavePSD node does not download a PSD file itself; it downloads
>   **per-layer PNGs + layout information (layers.json)**. Be sure to
>   retrieve both.
> - layers.json records each layer's bbox (placement position) and
>   depth_median (the median depth; larger means further back). This is
>   used to decide the stacking order in step 5.

### 2-4. 環境の停止（必須）

- **作業が終わったら Pod は必ず Terminate（完全停止）する。**
  止め忘れはそのまま課金になる。停止したことと、課金が止まった
  ことを確認してからこの工程を終える。

> **EN — 2-4. Stopping the environment (required)**
>
> - **When the work is done, always Terminate the Pod (stop it
>   completely).** Forgetting to stop it means billing continues.
>   Finish this step only after confirming that it has stopped and that
>   billing has stopped.

### 確認ポイント

- [ ] レイヤーPNG一式と layers.json の両方を取得した
- [ ] Pod を Terminate し、課金停止を確認した

> **EN — Checkpoints**
>
> - [ ] You have retrieved both the full set of layer PNGs and layers.json
> - [ ] You Terminated the Pod and confirmed that billing has stopped

---

## 3. レイヤーQC と手直し

### 3-1. 再合成チェック

- layers.json の配置どおりに全レイヤーを重ね、元のイラストと
  ほぼ一致するか確認する。一致しない場合は奥行き順の解釈を
  見直す。

> **EN — 3. Layer QC and fixes / 3-1. Re-compositing check**
>
> - Stack all the layers according to the placement in layers.json and
>   check that the result roughly matches the original illustration. If
>   it does not match, revisit how you interpret the depth order.

### 3-2. パーツ単体のチェック

- **合成が合っていても、パーツ単体が汚れていることがある。**
  各レイヤーを単独表示して、他のパーツの混入・欠け・輪郭の
  おかしさがないか点検する。後の工程で使うパーツほど入念に。
- レイヤーは1枚ずつ独立に再生成されるため、隣り合うパーツ同士で
  サイズや中心位置がずれることがある（作者の実例では、まつ毛
  レイヤーが白目レイヤーより約1.3倍幅広く生成された）。組み立て
  前に、隣り合うパーツの幅・高さ・中心位置を数値で突き合わせる
  こと。

> **EN — 3-2. Checking each part on its own**
>
> - **Even if the composite matches, an individual part may be messy.**
>   Display each layer on its own and inspect it for contamination from
>   other parts, missing pieces, and odd outlines. The more a part will
>   be used in later steps, the more carefully you should check it.
> - Because each layer is regenerated independently, neighbouring
>   parts can drift apart in size or centre position (in the author's
>   case, the eyelash layer was generated about 1.3x wider than the
>   eye-white layer). Before assembly, compare the width, height, and
>   centre position of neighbouring parts numerically.

### 3-3. 分離できなかったパーツの扱い

- 背面に隠れるパーツ（尻尾など）は、独立レイヤーにならず
  後ろ髪などに含まれたままになる場合がある（詳細は
  「正直な制限事項」参照）。
- その場合は画像編集ソフトで手動で切り抜く。切り抜きのコツ:
  - 切り口は直線でなく、毛束に沿った波形の有機的なラインにする
    （直線で切ると、揺れたときに切断面がまっすぐに見えてしまう）
  - 境目を挟む細い帯では、両側のピースに同じ画素を持たせて
    アルファを相補的にクロスフェードさせると、静止時の合成が
    元と一致し、動いたときも切断線が見えにくい
  - 切り取られる側（例: 後ろ髪）の完全さを優先し、欠けを作らない
  - 分離したパーツは、付け根が他のパーツの裏に隠れる配置にし、
    付け根が見えない範囲に可動範囲を制限する前提で設計する

> **EN — 3-3. Handling parts that could not be separated**
>
> - Parts hidden behind others (such as a tail) may not become an
>   independent layer, and may remain included in the back hair or
>   similar (see "Honest limitations" for details).
> - In that case, cut the part out manually in image editing software.
>   Tips for cutting out:
>   - Make the cut line an organic, wavy line that follows the hair
>     strands, not a straight line (with a straight cut, the cut face
>     shows as a straight edge when the part sways)
>   - In a thin band straddling the boundary, give both pieces the same
>     pixels and cross-fade their alpha complementarily; then the
>     composite at rest matches the original, and the cut line stays
>     hard to see when the part moves
>   - Prioritise the completeness of the side being cut away from
>     (e.g. the back hair), and do not create missing pieces in it
>   - Design the separated part so that its base is hidden behind other
>     parts, on the assumption that its range of motion will be limited
>     to where the base cannot be seen

### 確認ポイント

- [ ] 再合成が元絵とほぼ一致する
- [ ] 全パーツを単独表示で点検した
- [ ] 分離できなかったパーツの扱い（手動切り抜き等）が決まっている

> **EN — Checkpoints**
>
> - [ ] The re-composite roughly matches the original illustration
> - [ ] Every part has been inspected on its own
> - [ ] How to handle parts that could not be separated (manual cut-out,
>       etc.) has been decided

---

## 4. 不足パーツの追加

See-through の出力は「元絵に描かれていた状態」だけなので、Live2D で
動かすために必要な差分パーツを別途用意する。
作者の実績では、口内・舌・閉じ目まつ毛は、それぞれレイヤー単体の
透過PNGとして個別に生成して用意しました（画像生成AIで作成）。

> **EN — 4. Adding missing parts**
>
> See-through's output only contains "the state drawn in the original
> illustration", so prepare the additional parts needed to move the
> model in Live2D separately.
> In the author's actual run, the mouth interior, the tongue, and the
> closed-eye lashes were each generated individually as standalone
> transparent PNGs, one per layer (created with an image-generation AI).

### 4-1. 口まわり

- 口は3パーツ構成を推奨する: **閉じ口（元の線）／口内／舌**。
  状態の切り替えで使い、重ねて表示しない設計にする。
- 口内と舌は、元の口の位置に合わせて、互いに同じ bbox で用意する
  （作者の実績の配置）。

> **EN — 4-1. Around the mouth**
>
> - We recommend a three-part structure for the mouth: **the closed
>   mouth (the original line) / the mouth interior / the tongue**.
>   Design it so the parts are switched by state, not displayed stacked
>   on top of each other.
> - Prepare the mouth interior and the tongue aligned to the position
>   of the original mouth, with the same bbox as each other (this is
>   the placement the author actually used).

### 4-2. 閉じ目

- 閉じ目のまつ毛は元絵に無いため、透過PNGの素材を別途用意する
  （作者は画像生成AIで作成しました）。
- 配置は、**開き目のまつ毛レイヤーと同じ bbox にそのまま置く**のが
  作者の実績です。PSD では対応する元レイヤーの直下（奥側）に
  非表示で重ね、
  目を閉じる時は開き目側のパーツを隠してこちらを表示します。
- 片目用に作った素材は、反転してもう片目に使い回せる。
- **注意（作者の実例）**: 閉じ目をまつ毛の「形状」（モーフ）として
  自動リギングに取り込む方式では、目を完全に開いた状態でも、
  閉じ目の線が瞳の真ん中を横切る形で薄く残ってしまう場合がある。
  閉じた時の見た目だけを確認しても、この漏れには気づけない。
  確実なのは、閉じ目を別パーツとして、開閉パラメータで表示・
  不透明度を切り替える方式である。動作確認（手順7）では
  「綺麗に閉じるか」だけでなく、**完全に開いた状態を拡大して、
  閉じ目の線が残っていないか**を必ず確認すること。

> **EN — 4-2. Closed eyes**
>
> - The closed-eye lashes are not in the original illustration, so
>   prepare them separately as transparent PNG material (the author
>   created them with an image-generation AI).
> - The placement the author actually used is to **place them in
>   exactly the same bbox as the open-eye eyelash layer**. In the PSD,
>   stack them, hidden, directly below (behind) the corresponding
>   original layer; when the eyes close, hide the open-eye parts and show these
>   instead.
> - Material made for one eye can be flipped and reused for the other
>   eye.
> - **Caution (from the author's case)**: if the closed eyes are taken
>   into the automatic rigging as a shape morph of the eyelashes, the
>   closed-eye line can remain faintly visible, crossing the middle of
>   the pupil, even when the eyes are fully open. Checking only how the
>   closed state looks will not reveal this leak. The reliable approach
>   is to keep the closed eyes as separate parts and switch their
>   visibility / opacity with the open-close parameter. In the
>   operation check (step 7), in addition to whether the eyes close
>   cleanly, always **zoom in on the fully open state and check that
>   no closed-eye line remains**.

### 4-3. 配置情報の記録

- 追加パーツは「どの矩形に置くか」の配置情報（bbox）とセットで
  管理する。手順5の組み立てでそのまま使う。

> **EN — 4-3. Recording the placement information**
>
> - Manage each added part together with its placement information
>   (the bbox: which rectangle it goes in). This is used as is in the
>   assembly in step 5.

### 確認ポイント

- [ ] 口内・舌が元の口の位置に合っている
- [ ] 閉じ目素材が透過PNGで、開き目のまつ毛と同じ bbox に置かれている
- [ ] 追加パーツすべての配置情報が記録されている

> **EN — Checkpoints**
>
> - [ ] The mouth interior and tongue align with the position of the
>       original mouth
> - [ ] The closed-eye material is a transparent PNG, placed in the
>       same bbox as the open-eye lashes
> - [ ] The placement information for all added parts has been recorded

---

## 5. PSD組み立て（psd-tools）

分離レイヤーと追加パーツを、Live2D 用のパーツ分け PSD に組み立てる。
手作業ではなく Python スクリプトで行う。
本リポジトリでは、実績手順から再構築したスクリプト
[scripts/build_psd.py](../scripts/build_psd.py) を収録しています
（再現の程度は [scripts/VERIFICATION.md](../scripts/VERIFICATION.md) に
検証結果を記録）。レイヤー名の対応表は
[configs/layer_mapping.json](../configs/layer_mapping.json) です。

1. 仮想環境で psd-tools を使う。
2. 各レイヤーは、切り抜きPNGのままではなく
   **分離時のキャンバス全体（例: 1280×1280）に配置した
   フルキャンバスレイヤー** として格納する。
   （切り抜き＋オフセットの形式は、読み込むソフト側で位置ずれの
   事故が起きやすい。）
3. 並び順は layers.json の depth_median が大きいもの＝奥。
   **psd-tools は後から append したレイヤーが上に描画される**
   ため、奥のレイヤーから順に append する。
4. 追加パーツ（閉じ目左右・口内・舌）は、対応する元レイヤーの
   **直下（奥側）に、非表示で** 重ねる（build_psd.py の仕様。
   非表示のため見た目には影響しないが、スクリプトと手順書で
   位置をそろえておくこと）。
5. 書き出したら、必ず psd-tools の composite() で合成し、
   前面が正しく出るか（上下が逆になっていないか）を検証してから
   次工程に渡す。

> **EN — 5. PSD assembly (psd-tools)**
>
> Assemble the separated layers and the added parts into a
> part-separated PSD for Live2D. Do this with a Python script, not by
> hand.
> This repository includes
> [scripts/build_psd.py](../scripts/build_psd.py), a script rebuilt
> from the procedure actually used (the degree of reproduction is
> recorded, with verification results, in
> [scripts/VERIFICATION.md](../scripts/VERIFICATION.md)). The mapping
> table of layer names is
> [configs/layer_mapping.json](../configs/layer_mapping.json).
>
> 1. Use psd-tools in a virtual environment.
> 2. Store each layer not as a cropped PNG, but as a **full-canvas
>    layer placed on the whole canvas from the layer creation (e.g.
>    1280×1280)**. (The cropped-plus-offset format easily causes
>    misalignment accidents in the software that reads the file.)
> 3. The stacking order is: the larger the depth_median in layers.json,
>    the further back. **In psd-tools, a layer appended later is drawn
>    on top**, so append the layers starting from the back.
> 4. Stack the added parts (the left and right closed eyes, the mouth
>    interior, the tongue) **directly below (behind) the corresponding
>    original layer, hidden** (this is build_psd.py's specification;
>    they are hidden so it does not affect the appearance, but keep
>    the script and this guide in agreement).
> 5. After writing the file out, always composite it with psd-tools'
>    composite() and verify that the front comes out correctly (that
>    the stacking is not reversed) before passing it to the next step.

### 詰まりどころ

- append の順序を逆にすると、背面の絵が前面に来た PSD ができる。
  composite() 検証を省略しないこと。
- 環境によっては素の pip インストールが制限される（PEP 668）。
  仮想環境（venv）の中で入れる。

> **EN — Pitfalls**
>
> - If you reverse the append order, you get a PSD in which the back
>   artwork comes to the front. Do not skip the composite()
>   verification.
> - In some environments, a plain pip install is restricted (PEP 668).
>   Install inside a virtual environment (venv).

### 確認ポイント

- [ ] composite() の合成結果が元絵と一致する
- [ ] 追加パーツが非表示で正しい位置に重なっている
- [ ] レイヤー名で各パーツが判別できる

> **EN — Checkpoints**
>
> - [ ] The composite() result matches the original illustration
> - [ ] The added parts are stacked, hidden, in the correct positions
> - [ ] Each part can be identified by its layer name

---

## 6. 自動リギングと書き出し（PSD2Live）

1. PSD2Live を起動し、手順5の PSD をインポートする。
2. ウィザードを既定の流れで進める:
   - 分割: 候補が自動選択されるので、そのまま進める
   - バインド: 自動で完了する
   - プリセット: 推奨スタイル／詳細度「標準」が既定
   - 顔のスタイル: プリセット既定のまま完了する
3. プロジェクトを保存する（.psd2live）。
4. 「Live2Dモデルを書き出し」を実行する。書き出し内容の目安:
   - moc3 / 編集可能な cmo3 / can3
   - model3.json / cdi3.json / physics3.json
   - モーション数本
   - 表情プリセット（smile・sad・angry・shy・sleepy・surprised 等）
   - テクスチャアトラス

> **EN — 6. Automatic rigging and export (PSD2Live)**
>
> 1. Start PSD2Live and import the PSD from step 5.
> 2. Proceed through the wizard with its default flow:
>    - Division: candidates are selected automatically, so proceed as is
>    - Binding: completes automatically
>    - Preset: the recommended style / detail level "standard" is the default
>    - Face style: finish with the preset default as is
> 3. Save the project (.psd2live).
> 4. Run "Export Live2D model". As a guide, the export contains:
>    - moc3 / an editable cmo3 / can3
>    - model3.json / cdi3.json / physics3.json
>    - Several motions
>    - Expression presets (smile, sad, angry, shy, sleepy, surprised, etc.)
>    - A texture atlas

### 詰まりどころ

- 同名レイヤー（左右ペアなど）があると警告が出るが、内部IDで
  区別されるため実害はないことが多い。
- 目のバインド時に、まつ毛レイヤーが左右に分割される場合がある。
  手順7でまつ毛の動きを必ず確認する。
- PSD2Live が書き出した cmo3 を Cubism Editor で開くと
  「フリー版で作成されました」という表示が出ることがある。
  これはファイルに付いた印を Editor が表示しているだけで、
  個人利用で問題になるものではなく、実行時（VTube Studio 等）の
  表示に出ることもない。

> **EN — Pitfalls**
>
> - If there are layers with the same name (such as left/right pairs), a
>   warning appears, but they are distinguished by internal IDs, so in
>   most cases there is no actual harm.
> - When the eyes are bound, an eyelash layer may be split into left and
>   right. Be sure to check the eyelash movement in step 7.
> - When you open a cmo3 exported by PSD2Live in Cubism Editor, a
>   message saying it was created with the free version may appear.
>   This is only the Editor displaying a mark attached to the file; it
>   is not a problem for personal use, and it does not appear at runtime
>   (in VTube Studio, etc.).

### 確認ポイント

- [ ] 書き出しファイル一式（moc3 と各種 json）が揃っている
- [ ] プロジェクトファイルも保存してある（再編集できる状態）

> **EN — Checkpoints**
>
> - [ ] The full set of exported files (the moc3 and the various json
>       files) is present
> - [ ] The project file has also been saved (in a state where it can
>       be edited again)

---

## 7. 動作確認

**この工程は省略できません。** 自動生成されたモデルには、
閉じ目・閉じ口の線漏れ（§7-1）、顔の周辺パーツの角度追従の
弱さ（「正直な制限事項」参照）、ID長による再書き出し失敗
（詰まりどころ集参照）など、手直しが必要な問題が残っている
場合があります。問題が見つかったら Cubism Editor で手直しし、
再確認が済むまで「完成」として扱わないでください。確認と
手直しは、AIエージェントと画面を見ながら一緒に進める進め方も
有効です。

1. PSD2Live のプレビューで確認する:
   - 物理演算が有効になっている（髪・スカート等の物理グループ）
   - 目の開閉パラメータで、半閉じ→全閉じが綺麗に閉じる
   - 口の開閉、顔の角度 X/Y で破綻や隙間が出ない
2. Cubism Editor で cmo3 を開き、構造とパラメータを確認する。
   Cubism Viewer で model3.json を開けば、ランタイムに近い
   見た目でも確認できる。
3. VTuber 用途なら、VTube Studio に model3.json を読み込ませて
   最終確認する。

> **EN — 7. Operation check**
>
> **This step cannot be skipped.** An automatically generated model
> may still have problems that need manual fixes, such as the
> closed-eye / closed-mouth line leak (§7-1), weak angle following
> of the peripheral face parts (see "Honest limitations"), and
> re-export failure due to ID length (see the troubleshooting
> guide). If you find a problem, fix it in Cubism Editor, and do
> not treat the model as finished until you have checked it again.
> Working through the check and the fixes together with the AI
> agent, looking at the screen together, is also an effective way
> to proceed.
>
> 1. Check in PSD2Live's preview:
>    - Physics is enabled (physics groups for the hair, skirt, etc.)
>    - With the eye open/close parameter, the eyes close cleanly from
>      half-closed to fully closed
>    - The mouth opening/closing and the face angles X/Y show no
>      breakage or gaps
> 2. Open the cmo3 in Cubism Editor and check the structure and
>    parameters. Opening the model3.json in Cubism Viewer lets you also
>    check an appearance close to runtime.
> 3. For VTuber use, load the model3.json into VTube Studio for the
>    final check.

### 確認ポイント

- [ ] 目・口・顔角度を通して動かして破綻がない
- [ ] 完全に開いた状態を拡大し、閉じ目の線が残っていない
- [ ] 物理で髪などが自然に揺れる
- [ ] 表情プリセットが切り替わる

> **EN — Checkpoints**
>
> - [ ] Moving the eyes, mouth, and face angles throughout shows no
>       breakage
> - [ ] Zooming in on the fully open state shows no closed-eye line
>       remaining
> - [ ] The hair and other parts sway naturally with physics
> - [ ] The expression presets switch correctly

### 7-1. 修正手順：閉じた状態専用の絵が、開いた状態に残る場合

閉じ目まつ毛や閉じ口の線など「閉じた状態専用の絵」が、PSD2Live の
形状モーフ取り込みによって、開いた状態でも薄く残ってしまう場合が
あります（作者の実例では目と口の両方で発生し、この手順で解消
しました）。対象メッシュの不透明度を、開閉パラメータの
「閉じた状態のキーだけ100%・それ以外は0%」に付け替えることで
直ります。Cubism Editor のマルチキー編集を2回に分けて実行します。

**① すべてのキーの不透明度を0%にする**

1. 対象メッシュ（閉じ目／閉じ口のメッシュ）を選択し、
   マルチキー編集を開く
2. 左上の「全選択/解除」ですべてを選択する
3. 「不透明度」にチェックを入れる
4. 「上書き」を選択し、0% を入力して適用する

**② 閉じた状態のキーだけ100%に戻す**

1. 再度マルチキー編集を開き、「全選択/解除」ですべてを選択する
2. 対象パラメータ（目の開閉／口 開閉）のチェックボックスを
   解除する
3. そのパラメータの一番左の緑色の点（閉じた状態のキー）だけを
   クリックして選択する
4. それ以外のパラメータはすべて選択したままにする
5. 不透明度を「上書き・100%」にして適用する

- 緑色のキーポイントは、直接クリックすることで個別に選択・
  解除できます（公式マニュアルでも案内されている方法です）。
- 目の場合は「目の開閉＝閉じた状態のキーだけ100%」、口の場合は
  「口 開閉＝一番左のキーだけ100%」が対応します。
- 適用後は、完全に開いた状態を拡大して、線が残っていないか
  必ず再確認してください。

> **EN — 7-1. Fix: artwork meant only for the closed state remains
> visible in the open state**
>
> Artwork that exists only for the closed state, such as closed-eye
> lashes or the closed-mouth line, can remain faintly visible in the
> open state when PSD2Live imports it as a shape morph (in the
> author's case this happened for both the eyes and the mouth, and
> this procedure fixed it). The fix is to re-key the target mesh's
> opacity so that only the closed-state key of the open/close
> parameter is 100% and all other keys are 0%. Run the multi-key
> edit in Cubism Editor in two passes.
>
> **Pass 1: set the opacity of every key to 0%**
>
> 1. Select the target mesh (the closed-eye / closed-mouth mesh) and
>    open the multi-key edit
> 2. Use "Select all / Deselect" at the top left to select everything
> 3. Check "Opacity"
> 4. Choose "Overwrite", enter 0%, and apply
>
> **Pass 2: restore only the closed-state key to 100%**
>
> 1. Open the multi-key edit again and select everything with
>    "Select all / Deselect"
> 2. Uncheck the target parameter (Eye Open/Close / Mouth Open/Close)
> 3. Click only the leftmost green point of that parameter (the
>    closed-state key) to select it
> 4. Leave every other parameter selected
> 5. Set the opacity to "Overwrite, 100%" and apply
>
> - Green key points can be selected and deselected individually by
>   clicking them directly (this is also documented in the official
>   manual).
> - For the eyes, this means "only the closed-state key of Eye
>   Open/Close at 100%"; for the mouth, "only the leftmost key of
>   Mouth Open/Close at 100%".
> - After applying, always zoom in on the fully open state and check
>   again that no line remains.

---

## Unity について

作者は自作ランチャー（常駐アプリ）の開発に Unity を使用しましたが、
**VTuber 用途では Unity は不要です。** 手順6で書き出した moc3 一式を
VTube Studio 等に読み込めば、そのまま配信に使えます。

> **EN — About Unity**
>
> The author used Unity to develop a home-made launcher (a resident
> app), but **Unity is not required for VTuber use.** You can load the
> moc3 set exported in step 6 into VTube Studio or similar software and
> use it for streaming as is.

---

## 正直な制限事項

この方法の限界を、隠さず書いておきます。

> **EN — Honest limitations**
>
> We write the limits of this method here, without hiding them.

### 背面パーツは分離できない場合がある

尻尾のように他のパーツの背面に隠れる部位は、See-through が
別部位として認識せず、後ろ髪などに含まれたままになる場合が
あります。作者のケースでは、後ろ髪レイヤー単体を再入力しても、
境目に印を描いて再入力しても分離できませんでした（複数回検証）。
**その部分は Photoshop で手動で切り抜きました。完全自動では
ありません。** キャラクターによっては、同様の手作業がどこかの
パーツで必要になる前提で計画してください。

> **EN — Back parts may not be separable**
>
> A part hidden behind other parts, such as a tail, may not be
> recognised by See-through as a separate part, and may remain included
> in the back hair or similar. In the author's case, even re-inputting
> the back hair layer on its own, and re-inputting it with a mark drawn
> at the boundary, could not separate it (verified multiple times).
> **That part was cut out manually in Photoshop. This is not fully
> automatic.** Depending on the character, plan on the assumption that
> similar manual work will be needed for some part.

### 閉じ目まつ毛は元絵に無い

元絵が開き目しか描いていない以上、閉じ目の素材はどこかから
用意するしかありません。作者のケースでは、画像生成AIで作った
まつ毛の透過PNGを採用しました。自分で描いた曲線で代用する
方法もありますが、仕上がりは素材の質に依存します。

> **EN — The closed-eye lashes are not in the original illustration**
>
> As long as the original illustration only draws open eyes, the
> closed-eye material has to be sourced from somewhere. In the author's
> case, a transparent PNG of lashes made by an image-generation AI was
> adopted. Substituting a curve you draw yourself is another option,
> but the result depends on the quality of the material.

### レイヤーは「再生成された絵」である

See-through の出力レイヤーは、AIが描き直した絵であり、元の
イラストの画素そのものではありません。再合成すると元絵に
ほぼ一致しますが、細部は厳密には異なります。本番で解像度や
正確さが要る場合は、resolution を上げた再実行（例: 2048）を
検討してください。

> **EN — The layers are "re-generated artwork"**
>
> The layers See-through outputs are artwork redrawn by the AI, not the
> pixels of the original illustration themselves. Re-compositing them
> roughly matches the original, but the details are not strictly
> identical. If your production use needs resolution or exactness,
> consider re-running with a higher resolution (e.g. 2048).

### 服の構造によっては「隠れている部分」が描かれていない

自動分離は、重なりの下に隠れている部分を補って描くことが
苦手です。作者の実例では、オフショルダーで袖から胸元まで
フリルが一続きになった構造の服で、肩の絵そのものが服の
レイヤーに存在しませんでした（テクスチャが肩で切れて、その先は
透明）。正面では前髪に隠れて見えませんが、顔に角度を付けると
前髪が動き、肩が無くて後ろ髪が透けて見える空間が現れます。

Cubism 側でメッシュを伸ばしても、輪郭線のある肩は作れません。
根本的な対処は、PSD 側で不足部分を補完描画してレイヤーを
差し替え、メッシュを広げる作業になります。

**教訓：このパイプラインには、パーツの重なりが少なく、隠れる
部分の補完が少なくて済む、シンプルな構造の服のほうが
向いています。** 元絵を選べる場合は、服の構造も判断材料に
してください。

> **EN — Depending on the clothing structure, "hidden parts" may not be drawn at all**
>
> Automatic separation is poor at inventing the parts hidden under
> overlaps. In the author's case, with an off-shoulder outfit whose
> frill runs continuously from the sleeves to the chest, the
> shoulders themselves were missing from the clothing layer (the
> texture ended at the shoulder and was transparent beyond it).
> From the front this is hidden by the bangs, but when the head
> turns, the bangs move and a gap appears where the back hair shows
> through where the shoulder should be.
>
> Stretching the mesh on the Cubism side cannot create a shoulder
> with an outline. The fundamental fix is to draw in the missing
> part on the PSD side, replace the layer, and widen the mesh.
>
> **Lesson: this pipeline suits clothing with a simple structure —
> few overlapping parts and little hidden area to complete.** If you
> can choose the source illustration, take the clothing structure
> into account as well.

### クラウドGPUは従量課金である

レイヤー作成にはクラウドGPUの課金が発生します（1回あたり
数十円〜百円程度が目安）。無料で再現できる手順ではありません。
また、止め忘れると課金が続くため、手順2-4の環境停止は
必須工程です。

> **EN — The cloud GPU is pay-as-you-go**
>
> Layer creation incurs cloud GPU charges (as a guide, on the order of
> tens to a hundred yen per run). This procedure cannot be reproduced
> for free. Also, forgetting to stop the environment means billing
> continues, so stopping the environment in step 2-4 is a required
> step.

### 自動リギングの品質について

PSD2Live の自動生成は、待機モーション・まばたき・口の開閉・
物理演算まで含めて実用レベルに届きますが、プロのモデラーが
手作業で詰めた品質とは別物です。用途（配信・常駐表示など）に
足りるかどうかは、手順7の確認で判断してください。

具体例として、耳・髪飾り・目など顔の周辺パーツは、頭の角度
（X・Y・Z）への追従が弱く、頭を向けた時に取り残されて浮いて
見えたり、髪の輪郭からはみ出したりする場合があります
（作者の実例でも発生しました）。気になる場合は、Cubism Editor で
対象パーツのデフォーマに、頭の角度に合わせたキーフォームを
足して位置を合わせる手作業が必要です。正面の静止画だけでは
気づけないので、動作確認では顔の角度を両端まで振って確認して
ください。

作者の実例では、顔の角度Xを端（±45相当）まで振ると耳が髪の
輪郭からはみ出し、耳の遮蔽用デフォーマに端のキーフォームを
足して内側へ寄せる補正が必要でした。髪飾りと目も同様に、
端の角度での追従が弱点になりやすい部位です。

> **EN — About the quality of the automatic rigging**
>
> PSD2Live's automatic generation reaches a practical level, including
> idle motions, blinking, mouth opening/closing, and physics, but it is
> a different thing from the quality a professional modeller achieves
> by hand-tuning. Judge whether it is sufficient for your purpose
> (streaming, resident display, etc.) by the check in step 7.
>
> As a concrete example, peripheral parts of the face such as the
> ears, hair ornaments, and eyes can follow the head angles (X/Y/Z)
> only weakly, so when the head turns they may be left behind, look
> as if they are floating, or stick out beyond the hair outline
> (this happened in the author's case as well). If it bothers you,
> you will need to add key forms matched to the head angles to the
> target parts' deformers in Cubism Editor and align their
> positions by hand. This is not noticeable in a front-facing still
> image, so in the operation check, swing the face angles to both
> extremes and check.
