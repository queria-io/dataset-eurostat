{# Eurostat の目次のうち、収録する統計の行 #}

select * from read_csv('data/contents.csv', header = true, all_varchar = true)
