# vietbiz-assets

- リポジトリ：`mhhatakoshi-sys/vietbiz-assets`（移管したら、ここを新しい OWNER/vietbiz-assets に書き換える）
- 記事作成の手順は Claude のスキル `vietbiz-daily-articles` にある（このリポジトリには置かない）

VietBiz（vietbiz.jp）記事用の画像置き場（公開）。WordPressは raw.githubusercontent.com のURLから画像を取り込む。

- `specs/` サムネイルの指定（JSON）。pushするとGitHub Actionsが `thumbs/` に描画
- `thumbs/` アイキャッチ画像（1200×800）
- `charts/` 本文用の図表
- `photos/` 自社で権利を持つ背景写真（任意。spec の `photo_path` で指定）
- `brand/` ロゴ（`logo_vietbiz.png` を置くと優先して使用）
- `tools/make_thumbnail.py` サムネイルの型（既存サムネイル踏襲）
