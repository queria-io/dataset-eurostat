"""Eurostat の SDMX API から、よく使われる統計の値・系列・分類を取得する。"""

import csv
import io
import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sdmx_client as sdmx

from shared.fetch import fetch

logger = logging.getLogger("pipelines")

USER_AGENT = "dataset-eurostat"
WORKERS = 4
API = "https://ec.europa.eu/eurostat/api/dissemination"

# 取り出す量が多いと、API は値を返さずに受付の応答だけを返す。大きい統計は系列を絞り、
# それでも多ければキーを分けて取得する。
# 消費者物価は費目の大分類と、よく使う特別集計（食料、エネルギー、コアなど）に絞る
HICP_ITEMS = "+".join(
    ["TOTAL", *(f"CP{i:02}" for i in range(1, 14)), "FOOD", "NRG", "IGD_NNRG", "SERV", "TOT_X_NRG_FOOD"]
)
# 四半期の GDP は季節調整済みの主な支出項目（GDP・消費・政府消費・投資・輸出・輸入）に絞る
GDP_ITEMS = "B1GQ+P3+P31_S14_S15+P3_S13+P51G+P5G+P6+P7"

# 欧州健康調査（EHIS）の生活習慣の統計。末尾の文字は内訳で、e は学歴、i は所得、u は都市化の度合い、
# b は出生国、c は国籍、d は障害の程度、m は体格指数
HEALTH_SURVEY = [
    f"hlth_ehis_{table}"
    for table in (
        "al1b al1c al1e al1i al1u al2e al2i al2u al3e al3i al3u "  # 飲酒
        "bm1b bm1c bm1d bm1e bm1i bm1u "  # 体格指数（BMI）
        "de1 de10 de2 de3 de4 de5 de6 de7 de8 de9 "  # 2008 年の調査（BMI・喫煙・飲酒・果物と野菜・運動）
        "fv1b fv1c fv1d fv1e fv1i fv1m fv1u fv3b fv3c fv3d fv3e fv3i fv3m fv3u fv5e fv7e fv7i fv7m "  # 果物・野菜・清涼飲料水の摂取
        "ic1e ic1u "  # 家族などの介護
        "pe1e pe1i pe1u pe2e pe2i pe2m pe2u pe3e pe3i pe3u pe6e pe9b pe9c pe9d pe9e pe9i pe9u "  # 運動
        "sk1b sk1c sk1e sk1i sk1u sk2e sk2i sk3e sk3i sk3u sk4e sk4u sk5e sk6e "  # 喫煙
        "ss1b ss1c ss1d ss1e ss1u "  # 周囲からの支え
    ).split()
]

# 統計コード → 取得する系列のキー（次元の並びは統計ごとに決まっている）。all は全系列、
# リストは分けて取得するキー。
# Eurostat 以外が出典の統計（ECB の為替と金利、欧州環境機関の温室効果ガスなど）は入れない。
DATASETS = {
    # 人口
    "demo_pjan": "all",
    "demo_gind": "all",
    "demo_find": "all",
    "demo_mlexpec": "all",
    "demo_r_pjanaggr3": "all",
    "demo_r_gind3": "all",
    "demo_r_d3dens": "all",
    "demo_r_find3": "all",
    "demo_r_mlifexp": "all",
    # 国民経済計算
    "nama_10_gdp": "all",
    "nama_10_pc": "all",
    "namq_10_gdp": f"Q.CP_MEUR+CLV20_MEUR+CLV_PCH_PRE+CLV_PCH_SM.SCA.{GDP_ITEMS}.",
    "nama_10r_2gdp": "all",
    "nama_10r_3gdp": "all",
    "nama_10r_2hhinc": "all",
    "nama_10r_3empers": "all",
    # 物価・住宅価格
    "prc_hicp_minr": [f"M.RCH_A.{HICP_ITEMS}.", f"M.I25.{HICP_ITEMS}."],
    "prc_hicp_ainr": "all",
    "prc_ppp_ind_1": "all",
    "prc_hpi_a": "all",
    "prc_hpi_q": "all",
    # 労働・賃金
    "une_rt_m": "all",
    "une_rt_a": "all",
    "lfsi_emp_a": "all",
    "lfst_r_lfu3rt": "all",
    "earn_mw_cur": "all",
    "earn_nt_net": "all",
    "lc_lci_lev": "all",
    # 財政
    "gov_10dd_edpt1": "all",
    "gov_10a_main": "all",
    # 目的別（COFOG）の支出は、一般政府の支出の合計を、金額・GDP 比・支出に占める割合で取得する
    "gov_10a_exp": "A.MIO_EUR+MIO_NAC+PC_GDP+PC_TOT.S13..TE.",
    # 所得・貧困・教育・保健・治安
    "ilc_li02": "all",
    "ilc_di12": "all",
    "ilc_peps01n": "all",
    "edat_lfse_03": "all",
    "edat_lfse_04": "all",
    "trng_lfse_04": "all",
    "hlth_sha11_hf": "all",
    **dict.fromkeys(HEALTH_SURVEY, "all"),
    "crim_off_cat": "all",
    # 研究開発・情報通信
    "rd_e_gerdtot": "all",
    "isoc_ci_in_h": "all",
    "isoc_ci_ifp_iu": "all",
    # 環境・エネルギー
    "env_wasmun": "all",
    "nrg_ind_ren": "all",
    "nrg_pc_202": "all",
    "nrg_pc_204": "all",
    # 観光・農業
    "tour_occ_arnat": "all",
    "tour_occ_ninat": "all",
    "apro_cpsh1": "all",
}


def write_contents(out: Path) -> None:
    """統計の題名・最終更新日の一覧（目次）を、収録する統計だけにして書く。"""
    text = fetch(f"{API}/catalogue/toc/txt?lang=en", headers={"User-Agent": USER_AGENT}).decode("utf-8-sig")
    rows = {
        row["code"]: [row["code"], row["title"].strip(), row["last update of data"]]
        for row in csv.DictReader(io.StringIO(text), delimiter="\t")
        if row["code"] in DATASETS
    }
    missing = DATASETS.keys() - rows.keys()
    if missing:
        raise RuntimeError(f"目次に無い統計: {sorted(missing)}")
    with (out / "contents.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["dataset_code", "title", "last_updated_on"], *rows.values()])


def source() -> sdmx.Source:
    return sdmx.Source(f"{API}/sdmx/2.1", user_agent=USER_AGENT, interval=1)


def download(api: sdmx.Source, flow: sdmx.Dataflow, keys: list[str], path: Path) -> None:
    """キーごとの CSV を 1 つにつなぐ。見出しの行は最初のファイルのものだけ残す。"""
    parts = [path.with_name(f"part{i}.csv") for i in range(len(keys))]
    for key, part in zip(keys, parts, strict=True):
        sdmx.download(api, flow, part, key=key)
    with path.open("wb") as out:
        for i, part in enumerate(parts):
            with part.open("rb") as f:
                header = f.readline()
                if not header.startswith(b"DATAFLOW,"):
                    raise RuntimeError(f"{flow.key}: CSV でない応答（取り出す量が多すぎる）: {keys[i]}")
                if i == 0:
                    out.write(header)
                shutil.copyfileobj(f, out)
            part.unlink()


def fetch_dataset(flow: sdmx.Dataflow, key: str | list[str], folder: Path) -> int:
    api, csv_path = source(), folder / "data.csv"
    structure = sdmx.structure(api, flow)
    download(api, flow, [key] if isinstance(key, str) else key, csv_path)
    rows = sdmx.convert(csv_path, structure, folder, flow)
    csv_path.unlink()
    if not rows:
        raise RuntimeError(f"{flow.key}: 値が 1 件も無い")
    logger.info("%s: %d 行", flow.key, rows)
    return rows


def fetch_all(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    write_contents(out)
    flows = {f.id.lower(): f for f in sdmx.dataflows(source())}
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(lambda item: fetch_dataset(flows[item[0]], item[1], out / item[0]), DATASETS.items()))
