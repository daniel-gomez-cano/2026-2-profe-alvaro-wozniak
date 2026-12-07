"""Variables del clasificador, calculadas igual que en PI2/Banano-iot/Modelado/Bananin.ipynb (crear_features).
En el dataset cada captura tiene 3 zonas del banano (top, mid, bot); en vivo, cada toma de la sesión hace de
zona (el operario gira el banano mientras se mide). Por eso las variables «_std» son la variación entre zonas o tomas."""
import math
from statistics import mean, stdev

FEATURES = ["r_prom", "g_prom", "ngrdi_prom", "H_prom", "S_prom", "r_std", "g_std", "ngrdi_std", "H_std", "S_std", "log_mq_rs"]


def de_zonas(zonas: list[dict], mq_rs: float | None) -> dict:
    """zonas: [{R, G, B, H, S}] (H y S como los calcula el firmware). Devuelve las 11 variables del modelo."""
    vals = {"r": [], "g": [], "ngrdi": [], "H": [], "S": []}
    for z in zonas:
        tot = z["R"] + z["G"] + z["B"]
        if tot <= 0 or z["G"] + z["R"] <= 0:
            continue
        vals["r"].append(z["R"] / tot)
        vals["g"].append(z["G"] / tot)
        vals["ngrdi"].append((z["G"] - z["R"]) / (z["G"] + z["R"]))
        vals["H"].append(z["H"] - 360 if z["H"] > 180 else z["H"])   # matiz circular, como en el cuaderno
        vals["S"].append(z["S"])
    out = {}
    for k, v in vals.items():
        out[f"{k}_prom"] = mean(v) if v else None
        out[f"{k}_std"] = stdev(v) if len(v) > 1 else None
    out["log_mq_rs"] = math.log(mq_rs) if mq_rs and mq_rs > 0 else None
    return out
