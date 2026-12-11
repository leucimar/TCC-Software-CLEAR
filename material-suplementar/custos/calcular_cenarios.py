"""Reproduz as estimativas C2 usando a captura das tarifas de 20/11/2026."""
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = Decimal


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"), parse_float=D)


def amount(value):
    return str(D(value).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def meter(rows, name, unit):
    matches = [m for m in rows if m["meterName"] == name]
    assert len(matches) == 1 and matches[0]["unitOfMeasure"] == unit
    assert matches[0]["currencyCode"] == "BRL" and matches[0]["tierMinimumUnits"] == 0
    return D(matches[0]["retailPrice"])


files = load("azure_files_brl.json")["Items"]
hot = load("azure_files_hot_brl.json")["Items"]
cool = load("azure_files_cool_brl.json")["Items"]
sync = load("azure_file_sync_brl.json")["Items"]
fx_row = max(load("bcb_ptax.json")["value"], key=lambda row: row["dataHoraCotacao"])
fx = fx_row["cotacaoVenda"]
assert fx == D("5.8889") and fx_row["dataHoraCotacao"].startswith("2026-11-19")
storage = meter(files, "LRS Data Stored", "1 GB/Month")
write = meter(files, "LRS Write Operations", "10K")
listing = meter(files, "List Operations", "10K")
read = meter(files, "Read Operations", "10K")
other = meter(files, "Protocol Operations", "10K")
hot_storage = meter(hot, "Hot LRS Data Stored", "1 GB/Month")
hot_metadata = meter(hot, "LRS Metadata", "1 GB/Month")
hot_write = meter(hot, "Hot LRS Write Operations", "10K")
hot_listing = meter(hot, "Hot LRS List Operations", "10K")
hot_read = meter(hot, "Hot Read Operations", "10K")
hot_other = meter(hot, "Hot Other Operations", "10K")
metadata_ratio = D("0.01")
cool_storage = meter(cool, "Cool LRS Data Stored", "1 GB/Month")
cool_metadata = meter(cool, "LRS Metadata", "1 GB/Month")
cool_write = meter(cool, "Cool LRS Write Operations", "10K")
cool_listing = meter(cool, "Cool LRS List Operations", "10K")
cool_read = meter(cool, "Cool Read Operations", "10K")
cool_other = meter(cool, "Cool Other Operations", "10K")
cool_retrieval = meter(cool, "Cool Data Retrieval", "1 GB")
first_server = meter(sync, "Standard Server - Free", "1/Month")
next_server = meter(sync, "Standard Server", "1/Month")
sp_seat = D("25.80")
sp_extra = D("0.20") * fx
egress_rate = D("0.181") * fx
seats = 25
quota = 1024 + 10 * seats
scenarios = [
    ("S1", 100, 100_000, 200_000, 100_000, 30, 30),
    ("S2", 1536, 300_000, 600_000, 300_000, 150, 150),
    ("S3", 3072, 1_000_000, 2_000_000, 1_000_000, 400, 400),
]


def cool_components(gib, writes, reads, protocols, retrieved):
    return (gib * cool_storage, gib * metadata_ratio * cool_metadata,
            (writes * cool_write + reads * cool_read + protocols * cool_other) / 10_000,
            retrieved * cool_retrieval)


result = []
for name, gib, writes, reads, protocols, outbound, retrieved in scenarios:
    az_storage = storage * gib
    az_operations = (writes * write + reads * read + protocols * other) / 10_000
    az_egress = max(0, outbound - 100) * egress_rate
    hot_data = gib * hot_storage
    hot_meta = gib * metadata_ratio * hot_metadata
    hot_ops = (writes * hot_write + reads * hot_read + protocols * hot_other) / 10_000
    hot_total = hot_data + hot_meta + hot_ops + az_egress
    cool_data, cool_meta, cool_ops, cool_fetch = cool_components(gib, writes, reads, protocols, retrieved)
    sp_exceed = max(0, gib - quota)
    sp_additional = sp_exceed * sp_extra
    result.append(dict(cenario=name, dados_gib=gib, usuarios=seats, escritas=writes,
        leituras=reads, outras=protocols, listagens_filerest=0, saida_internet_gb=outbound,
        azure_armazenamento_brl=amount(az_storage), azure_operacoes_brl=amount(az_operations),
        azure_saida_brl=amount(az_egress), azure_total_brl=amount(az_storage+az_operations+az_egress),
        hot_dados_brl=amount(hot_data), hot_metadados_brl=amount(hot_meta),
        hot_operacoes_brl=amount(hot_ops), hot_saida_brl=amount(az_egress),
        hot_total_brl=amount(hot_total),
        cool_recuperacao_gib=retrieved, cool_dados_brl=amount(cool_data),
        cool_metadados_brl=amount(cool_meta), cool_operacoes_brl=amount(cool_ops),
        cool_recuperacao_brl=amount(cool_fetch), cool_saida_brl=amount(az_egress),
        cool_total_brl=amount(cool_data+cool_meta+cool_ops+cool_fetch+az_egress),
        cool_equilibrio_vs_hot_recuperacao_gib=amount(
            (hot_total-az_egress-cool_data-cool_meta-cool_ops)/cool_retrieval),
        economia_hot_vs_transaction_optimized_brl=amount(az_storage+az_operations+az_egress-hot_total),
        sp_excedente_gib=sp_exceed, sp_excedente_usd=amount(sp_exceed * D("0.20")),
        sp_incremental_brl=amount(sp_additional),
        sp_licencas_brl=amount(seats * sp_seat), sp_total_brl=amount(seats * sp_seat + sp_additional)))

_, gib, writes, reads, protocols, outbound, retrieved = scenarios[1]
az_s2 = storage*gib+(writes*write+reads*read+protocols*other)/10_000+max(0,outbound-100)*egress_rate
snapshots = gib * D("0.05") * storage
scans = 5000 * 30 * listing / 10_000
hot_s2 = gib*(hot_storage+metadata_ratio*hot_metadata)+(writes*hot_write+reads*hot_read+protocols*hot_other)/10_000+max(0,outbound-100)*egress_rate
hot_snapshots = gib * D("0.05") * hot_storage
hot_scans = 5000 * 30 * hot_listing / 10_000
cool_s2 = sum(cool_components(gib, writes, reads, protocols, retrieved)) + max(0, outbound-100)*egress_rate
cool_snapshots = gib * D("0.05") * cool_storage
cool_scans = 5000 * 30 * cool_listing / 10_000
hybrid = dict(diretorios=5000, dias=30, listagens_extra=150_000, snapshot_gib="76.8",
    snapshot_brl=amount(snapshots), listagens_brl=amount(scans),
    um_servidor_brl=amount(az_s2+snapshots+scans+first_server),
    dois_servidores_brl=amount(az_s2+snapshots+scans+first_server+next_server),
    hot_snapshot_brl=amount(hot_snapshots), hot_listagens_brl=amount(hot_scans),
    hot_um_servidor_brl=amount(hot_s2+hot_snapshots+hot_scans+first_server),
    hot_dois_servidores_brl=amount(hot_s2+hot_snapshots+hot_scans+first_server+next_server),
    cool_snapshot_brl=amount(cool_snapshots), cool_listagens_brl=amount(cool_scans),
    cool_um_servidor_brl=amount(cool_s2+cool_snapshots+cool_scans+first_server),
    cool_dois_servidores_brl=amount(cool_s2+cool_snapshots+cool_scans+first_server+next_server))
output = dict(data_consulta="2026-11-20", regiao_azure="brazilsouth",
    ptax=fx_row["dataHoraCotacao"], fx_brl_usd=str(fx), sp_quota_gib=quota,
    sp_licenca_brl=str(sp_seat), sp_gib_excedente_brl=str(sp_extra),
    azure_gb_saida_brl=str(egress_rate), hot_fracao_metadados=str(metadata_ratio),
    cenarios=result, hibrido_s2=hybrid)
(ROOT / "estimativas_c2.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
print(json.dumps(output, indent=2))
