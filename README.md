# SoloLinux Live USB

Distribución Linux Live basada en **Debian 12 (Bookworm)** diseñada para arrancar desde una memoria USB. En el primer arranque, crea automáticamente una partición **FAT32** con la etiqueta `WORKSPACE` utilizando todo el espacio libre restante de la USB, arranca un entorno gráfico ligero con X11 y ejecuta un script de Python (`main.py`) con privilegios de **`root`** y acceso completo al hardware (red, Wi-Fi, Bluetooth, audio, cámara y Tkinter).

---

## 1. Cómo flashear la ISO en la USB

1. Descarga la `.iso` desde la sección de **GitHub Releases** de tu repositorio.
2. Grábala en tu memoria USB utilizando una herramienta que soporte imágenes híbridas:
   - **Rufus (Windows):** Selecciona la ISO y, al iniciar el flasheo, elige el **Modo DD** (imagen de disco) cuando te pregunte.
   - **BalenaEtcher (Windows / Linux / macOS):** Selecciona la ISO y la USB, y pulsa *Flash!*.
   - **Linux (`dd`):**
     ```bash
     sudo dd if=sololinux-build_v0.1.0.iso of=/dev/sdX bs=4M status=progress oflag=sync
     ```
     *(Reemplaza `/dev/sdX` con el identificador de tu USB, ten cuidado de no seleccionar tu disco principal).*

---

## 2. Funcionamiento en el Primer Arranque

- Al encender el PC desde la USB, el sistema arranca Debian Live, y un servicio del sistema (`usb-fat32-init`) detecta el espacio libre restante de la memoria USB, creando y formateando automáticamente la **Partición FAT32 (`WORKSPACE`)**.
- A continuación, se inicia automáticamente el entorno gráfico (`Xorg` + `Openbox`) y lanza el script de Python con `sudo -E`.
- Si `/mnt/workspace/main.py` no existe, se copia automáticamente un panel de diagnóstico por defecto (`default_main.py`) que te muestra el estado del sistema, red, cámaras y tarjetas de audio, además de permitirte arrancar un servidor HTTP local.

---

## 3. Cómo editar `main.py` y usar `./venv`

1. **Editar el script:**
   - Extrae la USB y conéctala en cualquier PC (Windows, Linux o macOS).
   - Verás una partición visible llamada **`WORKSPACE`** (formateada en FAT32).
   - Edita directamente el archivo `main.py` (o añade tus propios scripts, assets y librerías).

2. **Crear y usar entornos virtuales (`venv` en FAT32):**
   - Como FAT32 **no soporta enlaces simbólicos (symlinks)**, si necesitas instalar dependencias con pip, debes crear el entorno virtual obligatoriamente con la bandera `--copies`:
     ```bash
     python3 -m venv --copies ./venv
     ```
   - Actívalo e instala tus librerías normalmente:
     ```bash
     source ./venv/bin/activate
     pip install requests psutil ...
     ```
   - El script `launch-workspace.sh` detectará automáticamente `./venv/bin/python3` si existe.

---

## 4. Cómo generar una nueva versión (CI/CD con GitHub Actions)

Cada vez que subas un tag que comience por `build_*`, GitHub Actions compilará la ISO automáticamente dentro de un contenedor Debian y publicará una **GitHub Release** con la `.iso` y su archivo de verificación `.sha256`.

Ejemplo para lanzar una nueva release:

```bash
git add .
git commit -m "Actualización del sistema o script"
git tag build_v0.1.0
git push origin main --tags
```

Una vez finalice la acción en la pestaña **Actions** de tu repositorio, la ISO estará lista para descargar en la sección **Releases**.
