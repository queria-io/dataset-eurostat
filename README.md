# Eurostat 欧州統計

EU の統計局 Eurostat の統計から、よく使われる 132 統計を収録したデータセットです。人口、GDP、物価、雇用、教育、生活習慣、財政、貧困、エネルギーなどを、国別・地域別に持ちます。

| テーブル | 内容 |
| --- | --- |
| `statistics.datasets` | 収録した統計の一覧。題名・最終更新日・次元 |
| `statistics.series` | 系列の一覧。次元のコードと、英語の系列名 |
| `statistics.observations` | 系列×時期の値 |
| `statistics.codes` | 次元のコードの名前 |

## 出典と利用条件

- 出典: Eurostat（https://ec.europa.eu/eurostat）。各行の `source_url` が統計のページです
- [Eurostat の著作権の案内](https://ec.europa.eu/eurostat/help/copyright-notice)により、出典を示せば商用でも非商用でも再利用できます
- 同じ案内が商用の再利用から除いている、EU・EFTA・EU の加盟候補国以外の国のデータ（英国・米国・日本など）と、Eurostat 以外が出典のデータは収録していません
- 統計ごとに違う形をそろえ、国と系列を絞っています。値は変えていません。加工した結果に Eurostat は責任を負いません

## 使い方

ドイツ・フランス・イタリアの消費者物価の前年同月比:

```sql
SELECT time_period, geo_code, value
FROM eurostat.statistics.observations
WHERE dataset_code = 'prc_hicp_minr'
  AND series_key IN ('M.RCH_A.TOTAL.DE', 'M.RCH_A.TOTAL.FR', 'M.RCH_A.TOTAL.IT')
ORDER BY time_period, geo_code;
```

統計の中の系列を探す:

```sql
SELECT series_key, name
FROM eurostat.statistics.series
WHERE dataset_code = 'une_rt_m' AND geo_code = 'DE';
```

`iso2_code` は、国の行だけに ISO 3166-1 の 2 文字コードが入る列です。ほかのデータセットと国で結合するときに使います。`geo_code` との違いは、ギリシャが `EL` ではなく `GR` になることです。

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
