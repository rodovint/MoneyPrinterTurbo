#!/bin/bash
# 15/12: crear par de llaves para transcribir clips de terceros cifrados (el clip nunca queda legible en el repo)
set -e
mkdir -p cinecode/out/llave
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out /tmp/priv.pem
openssl pkey -in /tmp/priv.pem -pubout -out cinecode/out/llave/pub.pem
openssl enc -aes-256-cbc -pbkdf2 -salt -in /tmp/priv.pem -out cinecode/out/llave/priv.enc -pass env:HF_TOKEN
echo listo
