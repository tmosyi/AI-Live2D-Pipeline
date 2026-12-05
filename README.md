# AI Live2D Pipeline — AIエージェントによる1枚絵からのLive2D半自動制作パイプライン

全身キャラクターイラスト1枚を出発点に、AIエージェント（Muse など）が
手順を実行して、VTuber 用途に使える Live2D モデル（moc3 一式）まで
作るためのテンプレートです。

- 人間向けの説明はこの README と [手順書](docs/procedure.md) にあります。
- AIエージェントに実行させる場合は、このリポジトリごと読ませたうえで
  [AGENT.md](AGENT.md) の指示に従わせてください。

本レシピは Muse を用いて開発し、Claude および ChatGPT による
独立レビューを受けました。さまざまなAIエージェントでの利用を
想定しています。

要点は次の4点です。

- キャラクターイラスト1枚から Live2D モデルを制作する
- 特定のAIエージェントに限定しない設計
- 実行用スクリプトとワークフローを公開している
- 完全自動ではなく、品質確認と手直しを伴う半自動制作である

> **EN — AI Live2D Pipeline — From a Single Illustration to a Live2D Model**
>
> This is a template for having an AI agent (such as Muse) carry out the
> steps that turn one full-body character illustration into a Live2D model
> (a full moc3 set) usable for VTuber purposes.
>
> - Explanations for humans are in this README and the
>   [procedure guide](docs/procedure.md).
> - To have an AI agent execute it, give the agent this whole repository
>   and have it follow the instructions in [AGENT.md](AGENT.md)
>   (the agent instructions are in AGENT.md, in Japanese).
>
> Originally developed using Muse and independently reviewed by
> Claude and ChatGPT. Designed to be compatible with various AI
> agents.
>
> The four key points are:
>
> - It creates a Live2D model from a single character illustration
> - It is not tied to any specific AI agent
> - The executable scripts and workflows are published
> - It is not fully automatic: it is a semi-automatic process with
>   quality checks and manual fixes

## できること

- 背景つき・透過でないイラスト1枚から、パーツ分けされた PSD を作る
- PSD から自動リギングで Live2D モデル一式を書き出す
  - moc3 / 編集可能な cmo3 / physics3.json（物理演算）
  - モーション数本 / 表情プリセット（笑顔・悲しみ・怒り・照れ・眠い・驚き など）
- 書き出したモデルは VTube Studio 等の配信ソフトに読み込んで使える
  ほか、Unity（Cubism SDK for Unity）への組み込みにも使える

> **EN — What you can do**
>
> - Create a part-separated PSD from a single illustration that has a
>   background and no transparency
> - Export a full Live2D model set from the PSD using automatic rigging
>   - moc3 / an editable cmo3 / physics3.json (physics)
>   - Several motions / expression presets (smile, sadness, anger,
>     embarrassment, sleepiness, surprise, etc.)
> - Load the exported model into streaming software such as VTube Studio,
>   or integrate it into Unity (Cubism SDK for Unity)

## 全体の流れ

```
[1] 全身イラスト1枚（透過でなくてよい）
      │
      ▼  ComfyUI + BEN3（手元PC／クラウドGPU）
[2] 透過PNG
      │
      ▼  ComfyUI-See-through（クラウドGPU／手元PC）
[3] レイヤー別PNG ＋ 配置情報JSON
      │
      ├─ 不足パーツ（口内・舌・閉じ目まつ毛など）を別途用意して追加
      │   ※作者は不足パーツを、レイヤー単体の透過PNGとして
      │     ChatGPT に作ってもらいました
      ▼  psd-tools（Pythonスクリプト）
[4] パーツ分けPSD
      │
      ▼  PSD2Live（自動リギング）
[5] moc3 / cmo3 / 物理 / モーション / 表情
      │
      ▼  プレビューと Cubism Editor / Viewer で必ず確認し、
         問題があれば手直しする（AIエージェントと確認しつつ。
         自動生成のまま完成にはしない）
[6] 完成（VTube Studio / Unity 等へ）
```

> **EN — Overall flow**
>
> ```
> [1] One full-body illustration (transparency not required)
>       │
>       ▼  ComfyUI + BEN3 (local PC / cloud GPU)
> [2] Transparent PNG
>       │
>       ▼  ComfyUI-See-through (cloud GPU / local PC)
> [3] Per-layer PNGs + layout information JSON
>       │
>       ├─ Prepare and add any missing parts (mouth interior, tongue,
>       │   closed-eye lashes, etc.)
>       │   * The author had the missing parts made by ChatGPT, as
>       │     standalone transparent PNGs, one per layer.
>       ▼  psd-tools (Python script)
> [4] Part-separated PSD
>       │
>       ▼  PSD2Live (automatic rigging)
> [5] moc3 / cmo3 / physics / motions / expressions
>       │
>       ▼  Always check in the preview and in Cubism Editor / Viewer,
>          and fix any problems found (checking together with the AI
>          agent; never treat the automatic output as finished as is)
> [6] Done (load into VTube Studio, Unity, etc.)
> ```

## 収録物と検証ステータス

収録物が「実際に使ったもの」かどうかを、種類ごとに正直に区別して
おきます。

| 収録物 | 内容 | 検証ステータス |
|---|---|---|
| [workflows/ben3.api.json](workflows/ben3.api.json) | BEN3 背景除去の ComfyUI ワークフロー（API形式） | **実際に使用したもの**（API形式のみ。UI形式は未収録） |
| [workflows/seethrough.api.json](workflows/seethrough.api.json) | See-through レイヤー分離の ComfyUI ワークフロー（API形式） | **実際に使用したもの**から抽出（UI形式は未収録） |
| [scripts/build_psd.py](scripts/build_psd.py) | PSD組み立てスクリプト | 実績手順から**再構築し、実データで検証したもの**（[検証結果](scripts/VERIFICATION.md)） |
| [scripts/setup_runpod.sh](scripts/setup_runpod.sh) | RunPod Pod 内の環境セットアップ | 実績スクリプトを**整形したもの**（ComfyUI のバージョン固定のみ今回追加） |
| [configs/layer_mapping.json](configs/layer_mapping.json) | レイヤー名・配置の対応表 | 実データから作成 |
| [docs/troubleshooting.md](docs/troubleshooting.md) / [docs/quality_check.md](docs/quality_check.md) | 詰まりどころ集／品質チェック一覧 | 手順書からの抜き出し・整形 |

> **EN — Included files and their verification status**
>
> We honestly distinguish, for each item, whether it is something that was
> actually used.
>
> | Item | Contents | Verification status |
> |---|---|---|
> | [workflows/ben3.api.json](workflows/ben3.api.json) | ComfyUI workflow for BEN3 background removal (API format) | **Actually used** (API format only; the UI format is not included) |
> | [workflows/seethrough.api.json](workflows/seethrough.api.json) | ComfyUI workflow for See-through layer creation (API format) | Extracted from the workflow **actually used** (the UI format is not included) |
> | [scripts/build_psd.py](scripts/build_psd.py) | PSD assembly script | **Rebuilt from the procedure actually used, and verified against real data** ([verification results](scripts/VERIFICATION.md)) |
> | [scripts/setup_runpod.sh](scripts/setup_runpod.sh) | Environment setup inside a RunPod Pod | A **cleaned-up version** of the script actually used (pinning the ComfyUI version is the only addition this time) |
> | [configs/layer_mapping.json](configs/layer_mapping.json) | Mapping table of layer names and placement | Created from real data |
> | [docs/troubleshooting.md](docs/troubleshooting.md) / [docs/quality_check.md](docs/quality_check.md) | Collection of pitfalls / quality checklist | Extracted and reformatted from the procedure guide |

## 使用ソフト一覧

| ソフト | 用途 | 入手先 | 料金 |
|---|---|---|---|
| ComfyUI（v0.47.0 で検証） | 画像処理の実行基盤 | [GitHub（comfyanonymous/ComfyUI）](https://github.com/comfyanonymous/ComfyUI) | 無料（OSS） |
| ComfyUI-BEN3 | 背景除去（透過PNG化） | [GitHub（yebisu0529-ship-it/ComfyUI-BEN3）](https://github.com/yebisu0529-ship-it/ComfyUI-BEN3) | 無料（OSS） |
| BEN3 モデル本体 | 背景除去モデル | [Hugging Face（PramaLLC/BEN3）](https://huggingface.co/PramaLLC/BEN3) | 無料 |
| ComfyUI-See-through | レイヤー作成 | [GitHub（jtydhr88/ComfyUI-See-through）](https://github.com/jtydhr88/ComfyUI-See-through) | 無料（OSS） |
| See-through 深度モデル（marigold） | レイヤー作成時の深度推定（ワークフローが自動で取得） | [Hugging Face（layerdifforg/seethroughv0.0.1_marigold）](https://huggingface.co/layerdifforg/seethroughv0.0.1_marigold) | 無料 |
| See-through 用モデル | 分離モデル本体 | [Hugging Face（layerdifforg/seethroughv0.0.2_layerdiff3d）](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) | 無料 |
| RunPod | クラウドGPU（RTX 4090 24GB 想定） | [runpod.io](https://www.runpod.io/) | 従量課金（下記） |
| Python + psd-tools（1.27.0 で検証） | PSD のスクリプト組み立て | [GitHub（psd-tools/psd-tools）](https://github.com/psd-tools/psd-tools) / PyPI | 無料（OSS） |
| PSD2Live（v3.9.0 で検証） | PSD → Live2D 自動リギング・書き出し | [GitHub（tsunehimatoi/psd2live、GPL-3.0）](https://github.com/tsunehimatoi/psd2live) | 無料（OSS） |
| Live2D Cubism Editor（5.3 で検証） | 書き出しモデルの確認・微調整（任意） | Live2D 公式サイト | FREE 版あり / PRO は有料 |
| 画像編集ソフト | 分離できなかったパーツの手動切り抜き（必要な場合のみ。作者は Photoshop を使用） | 各社 | 有料（代替ソフトでも可） |
| VTube Studio | VTuber 用途でのモデル再生 | Steam 等 | 基本無料 |
| Unity（6.3 LTS で検証） | 自作アプリへのモデル組み込み（任意） | [unity.com](https://unity.com/) | 無料プランあり |

クラウドGPUの費用目安: レイヤー作成1回の実費は、数十円〜百円程度
（RTX 4090 で1回あたり数分の実行＋準備時間の課金）。アカウントと
支払い手段は各自で用意してください。

> **EN — Software used**
>
> | Software | Purpose | Source | Cost |
> |---|---|---|---|
> | ComfyUI (verified with v0.47.0) | Execution platform for image processing | [GitHub (comfyanonymous/ComfyUI)](https://github.com/comfyanonymous/ComfyUI) | Free (OSS) |
> | ComfyUI-BEN3 | Background removal (making a transparent PNG) | [GitHub (yebisu0529-ship-it/ComfyUI-BEN3)](https://github.com/yebisu0529-ship-it/ComfyUI-BEN3) | Free (OSS) |
> | BEN3 model | Background removal model | [Hugging Face (PramaLLC/BEN3)](https://huggingface.co/PramaLLC/BEN3) | Free |
> | ComfyUI-See-through | Layer creation | [GitHub (jtydhr88/ComfyUI-See-through)](https://github.com/jtydhr88/ComfyUI-See-through) | Free (OSS) |
> | See-through depth model (marigold) | Depth estimation for layer creation (downloaded automatically by the workflow) | [Hugging Face (layerdifforg/seethroughv0.0.1_marigold)](https://huggingface.co/layerdifforg/seethroughv0.0.1_marigold) | Free |
> | See-through model | Layer creation model | [Hugging Face (layerdifforg/seethroughv0.0.2_layerdiff3d)](https://huggingface.co/layerdifforg/seethroughv0.0.2_layerdiff3d) | Free |
> | RunPod | Cloud GPU (an RTX 4090 with 24 GB is assumed) | [runpod.io](https://www.runpod.io/) | Pay-as-you-go (see below) |
> | Python + psd-tools (verified with 1.27.0) | Scripted PSD assembly | [GitHub (psd-tools/psd-tools)](https://github.com/psd-tools/psd-tools) / PyPI | Free (OSS) |
> | PSD2Live (verified with v3.9.0) | PSD → Live2D automatic rigging and export | [GitHub (tsunehimatoi/psd2live, GPL-3.0)](https://github.com/tsunehimatoi/psd2live) | Free (OSS) |
> | Live2D Cubism Editor (verified with 5.3) | Checking and fine-tuning the exported model (optional) | Official Live2D website | Free version available / PRO is paid |
> | Image editing software | Manually cutting out parts that could not be separated (only when needed; the author used Photoshop) | Various vendors | Paid (alternative software is fine) |
> | VTube Studio | Playing the model for VTuber use | Steam, etc. | Basically free |
> | Unity (verified with 6.3 LTS) | Integrating the model into your own app (optional) | [unity.com](https://unity.com/) | Free plan available |
>
> Estimated cloud GPU cost: one layer-creation run actually cost on the
> order of tens to a hundred yen (a few minutes of execution per run on an
> RTX 4090, plus billing for preparation time). Please prepare your own
> account and payment method.

## Unity について

作者は自作ランチャー（常駐アプリ）の開発に Unity を使用しましたが、
それはこのパイプラインとは別の話です。**VTuber 用途では Unity は
不要です。** 書き出した moc3 一式を VTube Studio 等に読み込めば
そのまま使えます。Unity に組み込む場合は、Cubism SDK for Unity を
入れたプロジェクトに moc3 一式を配置すれば、インポーターが
プレハブを自動生成します（作者はこの方法で Unity に読み込みました）。

> **EN — About Unity**
>
> The author used Unity to develop a home-made launcher (a resident app),
> but that is separate from this pipeline. **Unity is not required for
> VTuber use.** You can load the exported moc3 set into VTube Studio or
> similar software and use it as is. If you do integrate it into Unity,
> place the moc3 set into a project that has the Cubism SDK for Unity
> installed, and the importer will generate a prefab automatically
> (this is how the author loaded it into Unity).

## 作成者の使用機材

作者が実際に使った機材は次のとおりです（必須スペックではなく、
動作実績のある構成の一例として記載します）。

- 手元PC: Mac mini（Apple M2 Pro、メモリ 16GB、SSD 512GB）
  — BEN3 での透過PNG化、PSD2Live の実行、Cubism Editor / Viewer
  での確認、Unity への組み込みに使用
- クラウドGPU: RunPod（RTX 4090、VRAM 24GB）
  — ComfyUI-See-through のレイヤー作成に使用
- 画像編集: Adobe Photoshop
  — See-through で分離できなかった尻尾の手動切り抜きに使用

> **EN — Equipment the author used**
>
> The following is the equipment the author actually used (this is not a
> required specification, just an example of a configuration known to
> work).
>
> - Local PC: Mac mini (Apple M2 Pro, 16 GB memory, 512 GB SSD)
>   — Used for making the transparent PNG with BEN3, running PSD2Live,
>   checking in Cubism Editor / Viewer, and integrating into Unity
> - Cloud GPU: RunPod (RTX 4090, 24 GB VRAM)
>   — Used for layer creation with ComfyUI-See-through
> - Image editing: Adobe Photoshop
>   — Used to manually cut out the tail, which See-through could not
>   separate

## 前提条件

- 全身が収まったキャラクターイラスト1枚（背景があってもよい）
- ComfyUI が動作するPC（手元PC、またはクラウドGPUでもよい。
  透過PNG化に使用）
- クラウドGPU のアカウント（レイヤー作成に使用。透過PNG化も
  ここで実行できる。VRAM 24GB 級を想定）
- Python 3 実行環境（PSD組み立てスクリプト用）
- PSD2Live が動作する PC（Windows / macOS）
- AIエージェントは Muse でなくても構いません（著者は Muse で
  作成しました）。AGENT.md を読めるエージェントであれば、
  同じ手順を実行できます。なお、著者が Muse で行った際は、
  Mac の Muse アプリにコンピュータ操作を含むフルアクセスを
  許可した状態で実行しました。他のAIエージェントで何が必要かは
  エージェントごとに異なるため、各自の仕様を確認してください
- 著者は Mac 上でエージェントにフル権限を渡し、画面操作まで
  自動化した部分があります。Windows では、アプリ版がなく
  ブラウザ拡張機能のみしか提供されていないため
  （2026年12月現在）、画面操作は一部手動になる場合があります

> **EN — Prerequisites**
>
> - One character illustration with the full body in frame (a background
>   is fine)
> - A PC that can run ComfyUI (a local PC, or a cloud GPU is also fine;
>   used for making the transparent PNG)
> - A cloud GPU account (used for layer creation; the transparent PNG
>   step can also run here. A 24 GB VRAM class GPU is assumed)
> - A Python 3 environment (for the PSD assembly script)
> - A PC that can run PSD2Live (Windows / macOS)
> - The AI agent does not have to be Muse (the author created this
>   with Muse). Any agent that can read AGENT.md can follow the
>   same procedure. When the author did this with Muse, it ran with
>   full access, including computer control, granted to the Muse
>   app on a Mac. What another AI agent requires differs from agent
>   to agent, so check its own specifications
> - The author gave the agent full permissions on a Mac and
>   automated even the on-screen operations in places. On Windows,
>   there is no app version and only a browser extension is
>   provided (as of December 2026), so on-screen operations may
>   partly need to be done manually

## 制限事項（先に読んでください）

この方法は完全自動ではありません。代表的な制限は次のとおりです。
詳細は [手順書の「正直な制限事項」](docs/procedure.md#正直な制限事項) を
参照してください。

- 背面に隠れるパーツ（尻尾など）は See-through で分離できない場合が
  あり、その部分は画像編集ソフトで手動で切り抜く必要がある
- 閉じ目まつ毛など元絵にない表情パーツは、別途素材を用意する必要がある
- See-through の出力レイヤーは再生成された絵であり、元の画素そのもの
  ではない
- 自動リギングでは、耳・髪飾り・目など顔の周辺パーツの頭の角度への
  追従が弱い場合があり、気になる場合は Cubism Editor で手作業の
  調整が必要になる
- 服の構造によっては、重なりの下に隠れている部分（肩など）の絵が
  レイヤーに存在しない場合がある。補完描画とPSD差し替えが必要に
  なるため、パーツの重なりが少ないシンプルな構造の服が向いている

> **EN — Limitations (please read first)**
>
> This method is not fully automatic. The main limitations are as
> follows. For details, see the "Honest limitations" section of the
> [procedure guide](docs/procedure.md#正直な制限事項).
>
> - Parts hidden behind others (such as a tail) may not be separable by
>   See-through, and such parts need to be cut out manually in image
>   editing software
> - Expression parts that are not in the original illustration, such as
>   closed-eye lashes, need to be prepared separately
> - The layers See-through outputs are re-generated artwork, not the
>   original pixels themselves
> - With automatic rigging, peripheral parts of the face such as the
>   ears, hair ornaments, and eyes may follow the head angles only
>   weakly, and may need manual adjustment in Cubism Editor

## ライセンスについて

- 本リポジトリの文書とスクリプトは MIT ライセンスです
  （[LICENSE](LICENSE)）。このライセンスが適用されるのは
  本リポジトリの文書とスクリプトのみであり、使用ツール・モデルの
  ライセンスは各配布元に従ってください。
- 書き出した Live2D モデルの利用は、Live2D Cubism SDK の
  ライセンス条項の範囲内で行ってください。
- 元イラストの権利は各自で確認してください（自分が権利を持つ絵、
  または利用が許可された絵を使うこと）。

> **EN — License**
>
> - The documents and scripts in this repository are under the MIT
>   License ([LICENSE](LICENSE)). This license applies only to the
>   documents and scripts in this repository; for the tools and models
>   used, please follow the license of each distributor.
> - Use of an exported Live2D model must stay within the license terms
>   of the Live2D Cubism SDK.
> - Please check the rights to the original illustration yourself (use
>   artwork whose rights you hold, or artwork you are permitted to use).
