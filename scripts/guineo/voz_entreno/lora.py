"""LoRA mínimo para el T3 de Chatterbox (sin peft): se entrena aparte y al usarlo se suma a los pesos."""
import torch
from torch import nn

OBJETIVOS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r=16, alfa=32):
        super().__init__()
        self.base, self.escala = base, alfa / r
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))

    def forward(self, x):
        return self.base(x) + (x @ self.A.t() @ self.B.t()) * self.escala


def inyectar(tfmr, r=16, alfa=32, objetivos=OBJETIVOS):
    for nombre, mod in list(tfmr.named_modules()):
        for hijo, sub in list(mod.named_children()):
            if hijo in objetivos and isinstance(sub, nn.Linear):
                setattr(mod, hijo, LoRALinear(sub, r, alfa))


def estado(tfmr):
    return {k: v.detach().clone() for k, v in tfmr.state_dict().items() if k.endswith(".A") or k.endswith(".B")}


def aplicar(tfmr, sd, alfa=32):
    """Suma B·A·escala a cada Linear del modelo original (sin capas nuevas: la inferencia queda igual de rápida)."""
    if "_alfa" in sd:
        alfa = float(sd["_alfa"])
    mods = dict(tfmr.named_modules())
    for k in [k for k in sd if k.endswith(".A")]:
        pref = k[:-2]
        A, B = sd[k].float(), sd[pref + ".B"].float()
        lin = mods[pref.replace(".base", "")] if pref.replace(".base", "") in mods else mods[pref]
        lin = lin.base if hasattr(lin, "base") else lin
        with torch.no_grad():
            lin.weight += (B @ A) * (alfa / A.shape[0])
    return tfmr
