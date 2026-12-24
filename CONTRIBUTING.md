# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

## ビルド

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
scripts/build.sh   # fdl checkout → python main.py → fdl commit
```

Eurostat の SDMX API から 131 統計を 4 並列で取得します。20 分ほどかかります。

Apply は毎週月曜 4 時 23 分（日本時間）に動くよう設定しています。

## 統計を足す

`pipelines/eurostat.py` の `DATASETS` に統計コードを足します。API は取り出す量が多いと値を返さないので、そのときは系列のキーを絞るか、分けて取得します。Eurostat 以外が出典の統計は足しません。

収録する国は `dbt_project.yml` の `reusable_countries` で決めます。EU の加盟国・加盟候補国が変わったら直します。
