## es_MX-ald-medium

# Model card for ald (medium)

* Language: es_MX (Spanish, Mexico)
* Speakers: 1
* Quality: medium
* Samplerate: 22,050Hz

## Dataset

* URL: https://huggingface.co/datasets/rmcpantoja/Ald_Mexican_Spanish_speech_dataset
* License: http://unlicense.org

## Training

Finetuned from the rdh base model (medium quality; nl_BE, one Flemish speaker, CC0), with MRD and SDP.

Default inference settings are noise_scale 0.5 and noise_w 0.333.

Requires Piper 1.5 or higher.

## es_MX-claude-high

# Model card for claude (high)

* Language: es_MX (Spanish, Mexico)
* Speakers: 1
* Quality: high
* Samplerate: 22,050Hz

## Dataset

* URL: https://huggingface.co/spaces/HirCoir/Piper-TTS-Spanish
* License: apache-2.0

## Training

See URL above

## es_ES-davefx-medium

# Model card for davefx (medium)

* Language: es_ES (Spanish, Spain)
* Speakers: 1
* Quality: medium
* Samplerate: 22,050Hz

## Dataset

* URL: https://github.com/OHF-Voice/voice-datasets
* License: CC0

## Training

Finetuned from the rdh base model (medium quality; nl_BE, one Flemish speaker, CC0), with MRD and SDP.

Default inference settings are noise_scale 0.5 and noise_w 0.333.

Requires Piper 1.5 or higher.

## es_AR-daniela-high

# Model card for daniela (high)

* Language: es_AR (Spanish, Argentina)
* Speakers: 1
* Quality: high
* Samplerate: 22,050Hz

## Dataset

* URL: https://www.openslr.org/61/
* License: Attribution-ShareAlike 4.0 International

## Training

Trained by: https://huggingface.co/larcanio/piper-voices
Finetuned from U.S. English lessac voice (high quality).
