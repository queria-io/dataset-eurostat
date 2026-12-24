{# shared/sdmx.py が書いた取得したままの形。統計ごとに 1 ファイル #}

select * from read_parquet('data/*/observations.parquet')
