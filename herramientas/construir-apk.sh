#!/usr/bin/env bash
# Construye la aplicación de Android del control remoto (Estante X Remoto).
# Necesita Java 17 o superior y las herramientas de línea de comandos del SDK de Android.
# Uso: ./herramientas/construir-apk.sh      -> dist/EstanteX-Remoto.apk
set -euo pipefail
cd "$(dirname "$0")/.."

SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"
SDKM="$SDK/cmdline-tools/latest/bin/sdkmanager"
if [[ ! -x "$SDKM" ]]; then
    cat <<FIN
No encontré el SDK de Android en $SDK.
1. Descarga «Command line tools only» desde https://developer.android.com/studio#command-line-tools-only
2. Descomprime y mueve la carpeta cmdline-tools a $SDK/cmdline-tools/latest
3. Vuelve a ejecutar este script (o define ANDROID_HOME con la ruta del SDK).
FIN
    exit 1
fi

echo "==> Licencias del SDK de Android (léelas y acepta las que correspondan)"
"$SDKM" --sdk_root="$SDK" --licenses
echo "==> Plataforma y herramientas de compilación"
"$SDKM" --sdk_root="$SDK" "platforms;android-34" "build-tools;34.0.0"

echo "sdk.dir=$SDK" > android/local.properties
(cd android && ./gradlew --no-daemon assembleRelease)
mkdir -p dist
cp android/app/build/outputs/apk/release/app-release.apk dist/EstanteX-Remoto.apk
echo
echo "Listo: dist/EstanteX-Remoto.apk"
echo "Cópiala al móvil y ábrela. Android pedirá permiso para instalar aplicaciones de origen desconocido."
