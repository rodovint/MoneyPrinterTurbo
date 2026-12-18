"""Paso 2: entrena un LoRA sobre el T3 de Chatterbox Multilingual con las frases de Mui (CPU del runner de GitHub).
Aprende su forma de pronunciar, su ritmo y su acento; el timbre lo sigue dando la referencia de voz_clon.py.

Uso: python entrenar.py DATOS SALIDA FIN_EPOCH [pasos_max] [lora_previo.pt]
FIN_EPOCH: hora (segundos epoch) en que hay que dejar de entrenar y guardar."""
import math, os, random, sys, time
import torch, torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lora
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from chatterbox.models.t3.modules.cond_enc import T3Cond

# 18/12, ronda 2: la ronda 1 (r16 en atención y MLP, lr 1e-4) hablaba más rápido y se entendía peor;
# se puede cambiar por variables de entorno sin tocar el código.
R = int(os.environ.get("VOZ_R", 16)); ALFA = 2 * R; LR = float(os.environ.get("VOZ_LR", 1e-4)); ACUM = 4
OBJ = tuple(os.environ.get("VOZ_OBJETIVOS", ",".join(lora.OBJETIVOS)).split(","))
GUARDAR = {int(x) for x in os.environ.get("VOZ_GUARDAR", "").split(",") if x}


def perdida(t3, f, prompt, voz_media):
    hp = t3.hp
    voz = torch.cat([torch.tensor([hp.start_speech_token]), f["voz_tok"][:hp.max_speech_tokens - 2],
                     torch.tensor([hp.stop_speech_token])])[None]
    txt = f["texto_tok"][None]
    cond = T3Cond(speaker_emb=voz_media[None], cond_prompt_speech_tokens=prompt[None],
                  emotion_adv=0.5 * torch.ones(1, 1, 1))
    emb, lc = t3.prepare_input_embeds(t3_cond=cond, text_tokens=txt, speech_tokens=voz)
    h = t3.tfmr(inputs_embeds=emb, use_cache=False).last_hidden_state
    ini = lc + txt.size(1)
    logits = t3.speech_head(h[0, ini:ini + voz.size(1) - 1])  # cada posición predice el token siguiente
    return F.cross_entropy(logits, voz[0, 1:])


def main(datos, salida, fin, pasos_max=None, previo=None):
    torch.set_num_threads(os.cpu_count())
    random.seed(0); torch.manual_seed(0)
    d = torch.load(f"{datos}/frases.pt", weights_only=False)
    frases, voz_media = d["frases"], d["voz_media"]
    random.shuffle(frases)
    n_val = max(2, len(frases) // 30)
    val, tren = frases[:n_val], frases[n_val:]
    largas = [f for f in tren if len(f["voz_tok"]) >= 150] or tren  # frases de 6 s o más sirven de "referencia"
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    t3 = m.t3
    for p in t3.parameters():
        p.requires_grad_(False)
    lora.inyectar(t3.tfmr, R, ALFA, OBJ)
    if previo and os.path.exists(previo):
        t3.tfmr.load_state_dict(torch.load(previo), strict=False)
        print("sigue desde", previo, flush=True)
    params = [p for n, p in t3.tfmr.named_parameters() if n.endswith(".A") or n.endswith(".B")]
    for p in params:
        p.requires_grad_(True)
    print(f"LoRA: {sum(p.numel() for p in params) / 1e6:.1f} M parámetros; {len(tren)} frases de entreno, {len(val)} de control", flush=True)
    opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.0)
    prompts_val = [random.choice(largas)["voz_tok"][:150] for _ in val]

    def validar():
        t3.eval()
        with torch.no_grad():
            v = sum(perdida(t3, f, p, voz_media).item() for f, p in zip(val, prompts_val)) / len(val)
        t3.train()
        return v

    t0 = time.time()
    mejor = validar()
    print(f"pérdida de control al inicio: {mejor:.4f} ({time.time() - t0:.0f} s)", flush=True)
    torch.save({**lora.estado(t3.tfmr), "_voz_media": voz_media, "_alfa": torch.tensor(float(ALFA))}, salida)
    paso, epoca, hist = 0, 0, []
    t3.train()
    while True:
        random.shuffle(tren)
        for i, f in enumerate(tren):
            otra = random.choice(largas)
            prompt = otra["voz_tok"][:150]
            l = perdida(t3, f, prompt, voz_media) / ACUM
            l.backward()
            hist.append(l.item() * ACUM)
            if (i + 1) % ACUM == 0:
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                for g in opt.param_groups:
                    g["lr"] = LR * min(1.0, (paso + 1) / 20)
                opt.step(); opt.zero_grad(); paso += 1
                if paso % 10 == 0:
                    print(f"paso {paso} (época {epoca}): pérdida {sum(hist[-40:]) / len(hist[-40:]):.4f}, "
                          f"{(time.time() - t0) / paso:.1f} s/paso", flush=True)
                if paso in GUARDAR:
                    torch.save({**lora.estado(t3.tfmr), "_voz_media": voz_media, "_alfa": torch.tensor(float(ALFA))},
                               salida.replace(".pt", f"-p{paso}.pt"))
                if paso % 75 == 0:
                    v = validar()
                    print(f"  control: {v:.4f} (mejor {mejor:.4f})", flush=True)
                    if v < mejor:
                        mejor = v; torch.save({**lora.estado(t3.tfmr), "_voz_media": voz_media, "_alfa": torch.tensor(float(ALFA))}, salida)
                apurado = time.time() + 120 + (time.time() - t0) / paso * 1.2 > fin
                if (pasos_max and paso >= pasos_max) or apurado:
                    v = validar()
                    print(f"fin: paso {paso}, control {v:.4f} (mejor {mejor:.4f}), {(time.time() - t0) / 60:.0f} min", flush=True)
                    if v < mejor:
                        torch.save({**lora.estado(t3.tfmr), "_voz_media": voz_media, "_alfa": torch.tensor(float(ALFA))}, salida)
                    return
        epoca += 1


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], float(a[2]), int(a[3]) if len(a) > 3 and a[3] != "0" else None, a[4] if len(a) > 4 else None)
