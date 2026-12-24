-- 系列に出てくるコードは codes で名前が引ける
select dataset_code, dimension, code
from {{ ref('codes') }}
where name is null
