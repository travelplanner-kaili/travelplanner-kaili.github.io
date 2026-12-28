"""離線街道圖的原始資料：從 Overture Maps（開放圖資，含 OpenStreetMap）抓一個範圍。
用法：python3 fetch_overture.py base/water rome,lucca,venice   →  /tmp/overture/<城市>-water.pkl
要抓的五種：base/land_use base/land base/water transportation/segment buildings/building（可同時跑）。需要 pyarrow。抓完跑 make_offline.py。"""
import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc, os, sys, pickle
RELEASE = "2026-12-16.0"
BOX = dict(rome=(12.445, 41.870, 12.512, 41.921), lucca=(10.486, 43.831, 10.522, 43.853), venice=(12.300, 45.420, 12.374, 45.462))
if __name__ == "__main__":
    kw = dict(anonymous=True, region="us-west-2", connect_timeout=30, request_timeout=120)
    px = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if px: kw["proxy_options"] = px
    s3 = fs.S3FileSystem(**kw)
    th, ty = sys.argv[1].split("/"); os.makedirs("/tmp/overture", exist_ok=True)
    d = ds.dataset(f"overturemaps-us-west-2/release/{RELEASE}/theme={th}/type={ty}/", filesystem=s3, format="parquet")
    cols = [c for c in ["names", "class", "subtype", "geometry"] if c in d.schema.names]
    for c in sys.argv[2].split(","):
        b = BOX[c]
        f = (pc.field("bbox", "xmin") < b[2]) & (pc.field("bbox", "xmax") > b[0]) & (pc.field("bbox", "ymin") < b[3]) & (pc.field("bbox", "ymax") > b[1])
        rows = [dict(n=(r.get("names") or {}).get("primary"), c=r.get("class"), s=r.get("subtype"), g=r["geometry"]) for r in d.to_table(columns=cols, filter=f).to_pylist()]
        pickle.dump(rows, open(f"/tmp/overture/{c}-{ty}.pkl", "wb")); print(c, ty, len(rows))
