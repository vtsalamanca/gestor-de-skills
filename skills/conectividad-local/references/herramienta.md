# Herramienta LAB-CONNECT 0.1.0

Código genérico: tools/lab_connect.py (Python 3 estándar). Instalar como copia revisada en un directorio de proyecto local; mantener un archivo privado de configuración fuera del repositorio. Reutiliza el flujo de LocalSend probado; no instala clientes, crea servicios ni ejecuta archivos recibidos.

Comandos: `python3 lab_connect.py --config config.json status` (disponibilidad local), `doctor` (estado y sondeo de pares configurados), `select --peer alias --purpose file` (recomendación conservadora), `probe --peer alias`, `send --peer alias --file ruta --confirm-send`, `verify --file ruta --sha256 huella`. Para texto, guardar un archivo explícito o usar `send --peer alias --text texto --confirm-send`. La selección no concede autorización. El envío no reintenta automáticamente. No se escanea la red.

Configuración privada JSON: schema 1, alias propio, cert_file y key_file absolutos (identidad existente y autorizada), peers: objeto con alias como clave, ip, port y fingerprint SHA-256; opcional taildrop_target por dispositivo autorizado. El ejemplo distribuible no contiene ninguna identidad real. El programa no crea ni lee claves fuera de la ruta autorizada configurada, ni imprime material privado. Mantener permisos restrictivos y no copiar la configuración a LUP ni GitHub.

Comprobar `doctor` antes de enviar. Para recepción, utilizar la aplicación nativa y su historial o el archivo exacto; `verify` comprueba bytes locales, no demuestra que otro dispositivo los recibió. Conservar recibos y huellas en el expediente privado. Taildrop, CDC y ejecución remota se documentan como rutas complementarias; adaptadores de ejecución y automatización integral están pendientes. No usar la herramienta para sortear denegaciones.
